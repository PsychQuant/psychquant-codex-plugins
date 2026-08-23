import argparse
import json
import re
import sys
from pathlib import Path

import yaml


REQUIRED_SOURCE_FIELDS = {
    "name",
    "sourceRepo",
    "sourcePath",
    "sourceRef",
    "sourceVersion",
    "visibility",
    "license",
    "syncMode",
}
COMMIT_SHA = re.compile(r"[0-9a-f]{40}\Z")
OFFICIAL_MARKETPLACE_CATEGORIES = {
    "Business & Operations",
    "Communication",
    "Creativity",
    "Data & Analytics",
    "Developer Tools",
    "Education & Research",
    "Engineering",
    "Finance",
    "Other",
    "Productivity",
    "Security",
    "Travel",
}
COMPONENT_FIELDS = {"name", "skills", "commands", "agents", "hooks", "mcpServers"}
COMPONENT_TOP_LEVEL_FIELDS = {"schemaVersion", "plugins"}
ALLOWED_SKILL_FRONTMATTER_FIELDS = {
    "name",
    "description",
    "license",
    "allowed-tools",
    "metadata",
}
HOOK_TARGET_PREFIXES = {"skill", "preflight", "reference", "documented"}
ORDINARY_WORD_TOKENS = {"educator", "errata", "peer-review", "proofread"}


class DuplicateJsonKeyError(ValueError):
    pass


def reject_duplicate_json_keys(pairs: list[tuple[str, object]]) -> dict:
    payload: dict = {}
    for key, value in pairs:
        if key in payload:
            raise DuplicateJsonKeyError(key)
        payload[key] = value
    return payload


def load_json_object(path: Path, label: str, errors: list[str]) -> dict | None:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as error:
        errors.append(f"unable to read {label}: {error}")
        return None

    try:
        payload = json.loads(text, object_pairs_hook=reject_duplicate_json_keys)
    except DuplicateJsonKeyError as error:
        errors.append(f"duplicate JSON key in {label}: {error}")
        return None
    except json.JSONDecodeError as error:
        errors.append(
            f"invalid JSON in {label}: line {error.lineno} column {error.colno}: "
            f"{error.msg}"
        )
        return None

    if not isinstance(payload, dict):
        errors.append(f"{label} must contain a JSON object")
        return None
    return payload


def plugin_entries(payload: dict, label: str, errors: list[str]) -> list | None:
    entries = payload.get("plugins")
    if not isinstance(entries, list):
        errors.append(f"{label} field plugins must be a list")
        return None
    return entries


def manifest_for_entry(root: Path, entry: dict) -> Path:
    return root / entry["source"]["path"] / ".codex-plugin" / "plugin.json"


def validate_marketplace(root: Path, payload: dict, denylist: set[str]) -> list[str]:
    errors: list[str] = []
    names: set[str] = set()
    entries = plugin_entries(payload, ".agents/plugins/marketplace.json", errors)
    if entries is None:
        return errors

    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"invalid marketplace entry at index {index}")
            continue
        name = entry.get("name")
        if not isinstance(name, str):
            errors.append(f"marketplace entry {index} field name must be a string")
            continue
        if name in names:
            errors.append(f"duplicate marketplace name: {name}")
        names.add(name)
        if name in denylist:
            errors.append(f"denylisted public plugin: {name}")

        source = entry.get("source")
        if not isinstance(source, dict):
            errors.append(f"marketplace entry {name} field source must be an object")
            continue
        source_type = source.get("source")
        if not isinstance(source_type, str):
            errors.append(
                f"marketplace entry {name} field source.source must be a string"
            )
            continue
        if source_type != "local":
            errors.append(f"marketplace source is not local: {name}")
            continue
        path = source.get("path")
        if not isinstance(path, str):
            errors.append(f"marketplace entry {name} field source.path must be a string")
            continue
        if not path.startswith("./plugins/"):
            errors.append(f"invalid marketplace path for {name}")
            continue

        manifest_path = manifest_for_entry(root, entry)
        manifest: dict | None = None
        if not manifest_path.is_file():
            errors.append(f"missing manifest for {name}")
        else:
            manifest_label = manifest_path.relative_to(root).as_posix()
            manifest = load_json_object(manifest_path, manifest_label, errors)
            if manifest is not None and manifest.get("name") != name:
                errors.append(f"manifest name mismatch for {name}")

        policy = entry.get("policy")
        if not isinstance(policy, dict) or policy.get("installation") != "AVAILABLE":
            errors.append(f"invalid installation policy for {name}")
        if not isinstance(policy, dict) or policy.get("authentication") != "ON_INSTALL":
            errors.append(f"invalid authentication policy for {name}")
        category = entry.get("category")
        if not isinstance(category, str):
            errors.append(f"marketplace entry {name} field category must be a string")
        elif category not in OFFICIAL_MARKETPLACE_CATEGORIES:
            errors.append(f"invalid category for {name}: {category}")
        elif manifest is not None:
            interface = manifest.get("interface")
            manifest_category = interface.get("category") if isinstance(interface, dict) else None
            if manifest_category != category:
                errors.append(
                    f"category mismatch for {name}: marketplace={category} "
                    f"manifest={manifest_category}"
                )

    return errors


def validate_sources(root: Path, payload: dict) -> list[str]:
    errors: list[str] = []
    names: set[str] = set()
    entries = plugin_entries(payload, "sources/plugins.json", errors)
    if entries is None:
        return errors

    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"invalid source entry at index {index}")
            continue
        missing = REQUIRED_SOURCE_FIELDS - entry.keys()
        if missing:
            errors.append(f"source entry missing fields: {', '.join(sorted(missing))}")
            continue

        name = entry["name"]
        if not isinstance(name, str):
            errors.append(f"source entry {index} field name must be a string")
            continue
        if name in names:
            errors.append(f"duplicate source name: {name}")
        names.add(name)

        source_ref = entry["sourceRef"]
        if not isinstance(source_ref, str):
            errors.append(f"source entry {name} field sourceRef must be a string")
        elif not COMMIT_SHA.fullmatch(source_ref):
            errors.append(f"invalid source commit SHA for {name}")
        if entry["visibility"] != "public":
            errors.append(f"source is not public: {name}")
        if entry["syncMode"] != "overlay":
            errors.append(f"invalid sync mode for {name}")

        manifest_path = root / "plugins" / name / ".codex-plugin" / "plugin.json"
        if not manifest_path.is_file():
            errors.append(f"missing manifest for {name}")
            continue
        manifest_label = manifest_path.relative_to(root).as_posix()
        manifest = load_json_object(manifest_path, manifest_label, errors)
        if manifest is None:
            continue
        if manifest.get("name") != name:
            errors.append(f"manifest name mismatch for {name}")
        if manifest.get("version") != entry["sourceVersion"]:
            errors.append(
                f"version mismatch for {name}: source={entry['sourceVersion']} "
                f"manifest={manifest.get('version')}"
            )

    return errors


def validate_component_map(
    root: Path, payload: dict, source_payload: dict | None = None
) -> list[str]:
    errors: list[str] = []
    if set(payload) != COMPONENT_TOP_LEVEL_FIELDS:
        errors.append(
            "sources/components.json fields must be exactly: plugins, schemaVersion"
        )
    schema_version = payload.get("schemaVersion")
    if type(schema_version) is not int or schema_version != 1:
        errors.append("sources/components.json schemaVersion must equal 1")
    if source_payload is None:
        source_payload = load_json_object(
            root / "sources/plugins.json", "sources/plugins.json", errors
        )
        if source_payload is None:
            return errors
    source_entries = source_payload.get("plugins")
    if not isinstance(source_entries, list):
        return errors
    source_names = {
        entry["name"]
        for entry in source_entries
        if isinstance(entry, dict) and isinstance(entry.get("name"), str)
    }
    component_names: set[str] = set()
    entries = plugin_entries(payload, "sources/components.json", errors)
    if entries is None:
        return errors

    for index, entry in enumerate(entries):
        if not isinstance(entry, dict):
            errors.append(f"invalid component entry at index {index}")
            continue
        name = entry.get("name")
        if not isinstance(name, str):
            errors.append(f"component entry {index} field name must be a string")
            continue
        if not name.strip():
            errors.append(f"component entry {index} field name must be non-empty")
            continue
        if name in component_names:
            errors.append(f"duplicate component mapping: {name}")
        component_names.add(name)
        missing_fields = COMPONENT_FIELDS - entry.keys()
        extra_fields = entry.keys() - COMPONENT_FIELDS
        if missing_fields:
            errors.append(
                f"{name} component mapping missing fields: "
                f"{', '.join(sorted(missing_fields))}"
            )
        if extra_fields:
            errors.append(
                f"{name} component mapping has unsupported fields: "
                f"{', '.join(sorted(extra_fields))}"
            )
        validate_component_entry(root, name, entry, errors)

    for name in sorted(source_names - component_names):
        errors.append(f"missing component mapping: {name}")
    for name in sorted(component_names - source_names):
        errors.append(f"component mapping without source: {name}")
    return errors


def validate_string_list(
    name: str, field: str, value: object, errors: list[str]
) -> list[str] | None:
    if not isinstance(value, list):
        errors.append(f"{name} field {field} must be a list")
        return None
    strings: list[str] = []
    seen: set[str] = set()
    for item in value:
        if not isinstance(item, str):
            errors.append(f"{name} field {field} values must be strings")
            continue
        if not item.strip():
            errors.append(f"{name} field {field} values must be non-empty strings")
            continue
        if item in seen:
            errors.append(f"{name} duplicate {field} value: {item}")
        seen.add(item)
        strings.append(item)
    return strings


def validate_string_map(
    name: str, field: str, value: object, errors: list[str]
) -> dict[str, str] | None:
    if not isinstance(value, dict):
        errors.append(f"{name} field {field} must be an object")
        return None
    mapping: dict[str, str] = {}
    for key, target in value.items():
        valid_key = isinstance(key, str)
        valid_target = isinstance(target, str)
        if not valid_key:
            errors.append(f"{name} field {field} keys must be strings")
        elif not key.strip():
            errors.append(f"{name} field {field} keys must be non-empty strings")
            valid_key = False
        if not valid_target:
            errors.append(f"{name} field {field} values must be strings")
        elif not target.strip():
            errors.append(f"{name} field {field} values must be non-empty strings")
            valid_target = False
        if not valid_key or not valid_target:
            continue
        mapping[key] = target
    return mapping


def direct_skill_names(plugin_root: Path, errors: list[str], plugin_name: str) -> set[str]:
    names: set[str] = set()
    for skill_file in sorted(plugin_root.glob("skills/*/SKILL.md")):
        try:
            text = skill_file.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            errors.append(f"unable to read {plugin_name} skill: {error}")
            continue
        match = re.match(r"\A---\s*\n(.*?)\n---\s*(?:\n|\Z)", text, re.DOTALL)
        if match is None:
            errors.append(f"{plugin_name} malformed skill frontmatter: {skill_file.parent.name}")
            continue
        try:
            frontmatter = yaml.safe_load(match.group(1))
        except yaml.YAMLError as error:
            errors.append(
                f"{plugin_name} malformed skill frontmatter YAML: "
                f"{skill_file.parent.name}: "
                f"{getattr(error, 'problem', None) or error.__class__.__name__}"
            )
            continue
        if not isinstance(frontmatter, dict):
            errors.append(
                f"{plugin_name} skill frontmatter must be an object: "
                f"{skill_file.parent.name}"
            )
            continue
        unsupported = set(frontmatter) - ALLOWED_SKILL_FRONTMATTER_FIELDS
        if unsupported:
            errors.append(
                f"{plugin_name} skill frontmatter has unsupported fields: "
                f"{skill_file.parent.name}: {', '.join(sorted(map(str, unsupported)))}"
            )
        skill_name_value = frontmatter.get("name")
        if not isinstance(skill_name_value, str):
            errors.append(
                f"{plugin_name} skill frontmatter name must be a string: "
                f"{skill_file.parent.name}"
            )
            continue
        skill_name = skill_name_value.strip()
        if not skill_name:
            errors.append(
                f"{plugin_name} skill name must be non-empty: {skill_file.parent.name}"
            )
            continue
        description = frontmatter.get("description")
        if not isinstance(description, str):
            errors.append(
                f"{plugin_name} skill frontmatter description must be a string: "
                f"{skill_file.parent.name}"
            )
        elif not description.strip():
            errors.append(
                f"{plugin_name} skill description must be non-empty: {skill_name}"
            )
        if not text[match.end() :].strip():
            errors.append(f"{plugin_name} skill body must be non-empty: {skill_name}")
        if skill_name in names:
            errors.append(f"{plugin_name} duplicate skill name: {skill_name}")
        names.add(skill_name)
        if skill_name != skill_file.parent.name:
            errors.append(
                f"{plugin_name} skill path/name mismatch: "
                f"{skill_file.parent.name} != {skill_name}"
            )
    return names


def safe_relative_path(plugin_root: Path, relative: str) -> Path | None:
    candidate = Path(relative)
    if candidate.is_absolute() or ".." in candidate.parts:
        return None
    resolved_root = plugin_root.resolve()
    resolved = (plugin_root / candidate).resolve()
    try:
        resolved.relative_to(resolved_root)
    except ValueError:
        return None
    return resolved


def markdown_anchor_exists(path: Path, anchor: str) -> bool:
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeError):
        return False
    for heading in re.findall(r"(?m)^#{1,6}\s+(.+?)\s*$", text):
        plain = re.sub(r"[`*_~]", "", heading).strip().lower()
        slug = re.sub(r"[^\w\- ]", "", plain, flags=re.UNICODE)
        slug = re.sub(r"[\s-]+", "-", slug).strip("-")
        if slug == anchor.lower():
            return True
    return False


def validate_skill_target(
    plugin_name: str,
    kind: str,
    target: str,
    skills: set[str],
    errors: list[str],
) -> None:
    if not target.startswith("skill:"):
        errors.append(f"{plugin_name} {kind} has unsupported target: {target}")
        return
    skill_name = target.split(":", 1)[1]
    if skill_name not in skills:
        errors.append(f"{plugin_name} missing {kind} skill target: {skill_name}")


def validate_component_entry(
    root: Path, name: str, entry: dict, errors: list[str]
) -> None:
    plugin_root = root / "plugins" / name
    actual_skills = direct_skill_names(plugin_root, errors, name)
    listed_skills = validate_string_list(name, "skills", entry.get("skills"), errors)
    if listed_skills is not None:
        for skill_name in listed_skills:
            if skill_name not in actual_skills:
                errors.append(f"{name} missing listed skill: {skill_name}")

    commands = validate_string_map(name, "commands", entry.get("commands"), errors)
    if commands is not None:
        for target in commands.values():
            validate_skill_target(name, "command", target, actual_skills, errors)

    agents = validate_string_map(name, "agents", entry.get("agents"), errors)
    if agents is not None:
        for target in agents.values():
            validate_skill_target(name, "agent", target, actual_skills, errors)

    hooks = validate_string_map(name, "hooks", entry.get("hooks"), errors)
    if hooks is not None:
        for hook_name, target in hooks.items():
            if ":" not in target:
                errors.append(f"{name} hook {hook_name} has unsupported target: {target}")
                continue
            prefix, value = target.split(":", 1)
            if prefix not in HOOK_TARGET_PREFIXES or not value:
                errors.append(f"{name} hook {hook_name} has unsupported target: {target}")
            elif prefix in {"skill", "preflight"}:
                if value not in actual_skills:
                    errors.append(f"{name} missing hook skill target: {value}")
            elif prefix == "reference":
                path = safe_relative_path(plugin_root, value)
                if path is None or not path.is_file():
                    errors.append(f"{name} missing hook reference target: {value}")
            else:
                document, separator, anchor = value.partition("#")
                path = safe_relative_path(plugin_root, document)
                if (
                    document != "README.md"
                    or path is None
                    or not path.is_file()
                    or not separator
                    or not anchor
                    or not markdown_anchor_exists(path, anchor)
                ):
                    errors.append(f"{name} missing documented hook target: {value}")

    mcp_servers = validate_string_list(
        name, "mcpServers", entry.get("mcpServers"), errors
    )
    if mcp_servers is not None:
        mcp_path = plugin_root / ".mcp.json"
        mcp_payload: dict | None = None
        if mcp_path.is_file():
            mcp_payload = load_json_object(
                mcp_path, f"plugins/{name}/.mcp.json", errors
            )
        servers = mcp_payload.get("mcpServers") if mcp_payload is not None else {}
        if not isinstance(servers, dict):
            errors.append(f"{name} .mcp.json field mcpServers must be an object")
            servers = {}
        for server in mcp_servers:
            if server not in servers:
                errors.append(f"{name} missing MCP server target: {server}")


def denylisted_identifier_in_line(line: str, token: str) -> bool:
    escaped = re.escape(token)
    namespace_patterns = (
        rf"(?:marketplace|plugin|repository|repo)\s*[:=]\s*{escaped}(?:\b|:)",
        rf"(?:^|[\s'\"`]){escaped}:[A-Za-z0-9_.-]+",
        rf"[A-Za-z0-9_.-]+:{escaped}(?:\b|:)",
    )
    if token.lower() in ORDINARY_WORD_TOKENS:
        return re.search(namespace_patterns[0], line, re.IGNORECASE) is not None
    path_and_repo_patterns = (
        rf"(?:^|[/\\]){escaped}(?:[/\\]|$)",
        rf"[A-Za-z0-9_.-]+/{escaped}(?:\b|/)",
    )
    return any(
        re.search(pattern, line, re.IGNORECASE)
        for pattern in namespace_patterns + path_and_repo_patterns
    )


def validate_public_content(root: Path, denylist: set[str]) -> list[str]:
    errors: list[str] = []
    if not denylist:
        return errors
    plugins_root = root / "plugins"
    for path in sorted(plugins_root.rglob("*")):
        if not path.is_file():
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeError):
            continue
        for line_number, line in enumerate(text.splitlines(), 1):
            for token in sorted(denylist):
                if denylisted_identifier_in_line(line, token):
                    relative = path.relative_to(root).as_posix()
                    errors.append(
                        f"denylisted public content: {relative}:{line_number}: {token}"
                    )
    return errors


def audit_repository(root: Path, denylist: set[str] | None = None) -> list[str]:
    errors: list[str] = []
    denylist = denylist or set()
    marketplace = load_json_object(
        root / ".agents/plugins/marketplace.json",
        ".agents/plugins/marketplace.json",
        errors,
    )
    sources = load_json_object(root / "sources/plugins.json", "sources/plugins.json", errors)
    components = load_json_object(
        root / "sources/components.json", "sources/components.json", errors
    )
    if marketplace is not None:
        errors.extend(validate_marketplace(root, marketplace, denylist))
    if sources is not None:
        errors.extend(validate_sources(root, sources))
    if components is not None and sources is not None:
        errors.extend(validate_component_map(root, components, sources))
    errors.extend(validate_public_content(root, denylist))
    return sorted(errors)


def read_denylist(path: Path) -> set[str]:
    return {line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a public Codex plugin marketplace")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--denylist", type=Path)
    args = parser.parse_args()

    try:
        denylist = read_denylist(args.denylist) if args.denylist else set()
    except (OSError, UnicodeError) as error:
        print(f"unable to read denylist {args.denylist}: {error}", file=sys.stderr)
        return 1
    errors = audit_repository(args.root, denylist)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

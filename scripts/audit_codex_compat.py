import argparse
import json
import re
import sys
from pathlib import Path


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
        if name in component_names:
            errors.append(f"duplicate component mapping: {name}")
        component_names.add(name)

    for name in sorted(source_names - component_names):
        errors.append(f"missing component mapping: {name}")
    for name in sorted(component_names - source_names):
        errors.append(f"component mapping without source: {name}")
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

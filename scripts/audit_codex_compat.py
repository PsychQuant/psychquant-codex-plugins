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


def load_json(path: Path) -> object:
    return json.loads(path.read_text(encoding="utf-8"))


def manifest_for_entry(root: Path, entry: dict) -> Path:
    return root / entry["source"]["path"] / ".codex-plugin" / "plugin.json"


def validate_marketplace(root: Path, payload: dict, denylist: set[str]) -> list[str]:
    errors: list[str] = []
    names: set[str] = set()

    for index, entry in enumerate(payload.get("plugins", [])):
        if not isinstance(entry, dict):
            errors.append(f"invalid marketplace entry at index {index}")
            continue
        name = entry.get("name")
        if not isinstance(name, str):
            errors.append("marketplace entry missing name")
            continue
        if name in names:
            errors.append(f"duplicate marketplace name: {name}")
        names.add(name)
        if name in denylist:
            errors.append(f"denylisted public plugin: {name}")

        source = entry.get("source")
        if not isinstance(source, dict) or source.get("source") != "local":
            errors.append(f"marketplace source is not local: {name}")
            continue
        path = source.get("path")
        if not isinstance(path, str) or not path.startswith("./plugins/"):
            errors.append(f"invalid marketplace path for {name}")
            continue

        manifest_path = manifest_for_entry(root, entry)
        if not manifest_path.is_file():
            errors.append(f"missing manifest for {name}")
        else:
            manifest = load_json(manifest_path)
            if manifest.get("name") != name:
                errors.append(f"manifest name mismatch for {name}")

        policy = entry.get("policy")
        if not isinstance(policy, dict) or policy.get("installation") != "AVAILABLE":
            errors.append(f"invalid installation policy for {name}")
        if not isinstance(policy, dict) or policy.get("authentication") != "ON_INSTALL":
            errors.append(f"invalid authentication policy for {name}")
        category = entry.get("category")
        if category not in OFFICIAL_MARKETPLACE_CATEGORIES:
            errors.append(f"invalid category for {name}: {category}")
        elif manifest_path.is_file():
            manifest = load_json(manifest_path)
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

    for index, entry in enumerate(payload.get("plugins", [])):
        if not isinstance(entry, dict):
            errors.append(f"invalid source entry at index {index}")
            continue
        missing = REQUIRED_SOURCE_FIELDS - entry.keys()
        if missing:
            errors.append(f"source entry missing fields: {', '.join(sorted(missing))}")
            continue

        name = entry["name"]
        if name in names:
            errors.append(f"duplicate source name: {name}")
        names.add(name)

        if not COMMIT_SHA.fullmatch(entry["sourceRef"]):
            errors.append(f"invalid source commit SHA for {name}")
        if entry["visibility"] != "public":
            errors.append(f"source is not public: {name}")
        if entry["syncMode"] != "overlay":
            errors.append(f"invalid sync mode for {name}")

        manifest_path = root / "plugins" / name / ".codex-plugin" / "plugin.json"
        if not manifest_path.is_file():
            errors.append(f"missing manifest for {name}")
            continue
        manifest = load_json(manifest_path)
        if manifest.get("name") != name:
            errors.append(f"manifest name mismatch for {name}")
        if manifest.get("version") != entry["sourceVersion"]:
            errors.append(
                f"version mismatch for {name}: source={entry['sourceVersion']} "
                f"manifest={manifest.get('version')}"
            )

    return errors


def validate_component_map(root: Path, payload: dict) -> list[str]:
    errors: list[str] = []
    source_payload = load_json(root / "sources/plugins.json")
    source_names = {
        entry["name"]
        for entry in source_payload.get("plugins", [])
        if isinstance(entry, dict) and "name" in entry
    }
    component_names: set[str] = set()

    for index, entry in enumerate(payload.get("plugins", [])):
        if not isinstance(entry, dict):
            errors.append(f"invalid component entry at index {index}")
            continue
        name = entry.get("name")
        if not isinstance(name, str):
            errors.append("component entry missing name")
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
    marketplace = load_json(root / ".agents/plugins/marketplace.json")
    sources = load_json(root / "sources/plugins.json")
    components = load_json(root / "sources/components.json")
    errors.extend(validate_marketplace(root, marketplace, denylist))
    errors.extend(validate_sources(root, sources))
    errors.extend(validate_component_map(root, components))
    return sorted(errors)


def read_denylist(path: Path) -> set[str]:
    return {line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()}


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit a public Codex plugin marketplace")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--denylist", type=Path)
    args = parser.parse_args()

    denylist = read_denylist(args.denylist) if args.denylist else set()
    errors = audit_repository(args.root, denylist)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

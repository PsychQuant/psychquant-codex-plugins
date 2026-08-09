import json
import tempfile
import unittest
from pathlib import Path

from scripts.audit_codex_compat import audit_repository


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def write_fixture_repository(
    root: Path,
    names: list[str],
    source_version: str,
    manifest_version: str,
) -> None:
    unique_names = list(dict.fromkeys(names))
    for name in unique_names:
        write_json(
            root / "plugins" / name / ".codex-plugin/plugin.json",
            {"name": name, "version": manifest_version},
        )
    marketplace_entries = [
        {
            "name": name,
            "source": {"source": "local", "path": f"./plugins/{name}"},
            "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
            "category": "Development",
        }
        for name in names
    ]
    source_entries = [
        {
            "name": name,
            "sourceRepo": "Public/example",
            "sourcePath": f"plugins/{name}",
            "sourceRef": "a" * 40,
            "sourceVersion": source_version,
            "visibility": "public",
            "license": "MIT",
            "syncMode": "overlay",
        }
        for name in unique_names
    ]
    component_entries = [
        {"name": name, "skills": [], "commands": {}, "agents": {}, "hooks": {}, "mcpServers": []}
        for name in unique_names
    ]
    write_json(root / ".agents/plugins/marketplace.json", {"plugins": marketplace_entries})
    write_json(root / "sources/plugins.json", {"schemaVersion": 1, "codexOnlyNames": [], "plugins": source_entries})
    write_json(root / "sources/components.json", {"schemaVersion": 1, "plugins": component_entries})


class PublicAuditTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp.cleanup()

    def make_fixture(
        self,
        marketplace_names: list[str] | None = None,
        source_version: str = "1.0.0",
        manifest_version: str = "1.0.0",
    ) -> Path:
        root = Path(self.temp.name)
        names = marketplace_names or ["alpha"]
        write_fixture_repository(root, names, source_version, manifest_version)
        return root

    def test_rejects_duplicate_marketplace_name(self):
        root = self.make_fixture(marketplace_names=["alpha", "alpha"])
        self.assertIn("duplicate marketplace name: alpha", audit_repository(root))

    def test_rejects_source_manifest_version_mismatch(self):
        root = self.make_fixture(source_version="1.0.0", manifest_version="1.1.0")
        self.assertIn("version mismatch for alpha: source=1.0.0 manifest=1.1.0", audit_repository(root))

    def test_rejects_external_denylist_match(self):
        root = self.make_fixture(marketplace_names=["private-alpha"])
        self.assertIn("denylisted public plugin: private-alpha", audit_repository(root, {"private-alpha"}))

    def test_accepts_public_fixture(self):
        root = self.make_fixture()
        self.assertEqual([], audit_repository(root))

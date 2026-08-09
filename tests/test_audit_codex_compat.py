import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.audit_codex_compat import audit_repository


EXPECTED_PUBLIC_SOURCE_NAMES = {
    "agent-cacher",
    "akashic-mcp",
    "anything-downloader",
    "archive-first",
    "batch-ocr",
    "bestasr",
    "bestocr",
    "che-apple-dev",
    "che-apple-mail-mcp",
    "che-apple-notes-mcp",
    "che-archive-lines",
    "che-axiom-systems",
    "che-biblatex-mcp",
    "che-bot-toolkit",
    "che-creative-suite",
    "che-dropbox-ignore",
    "che-duckdb-mcp",
    "che-ical-mcp",
    "che-keychain",
    "che-latex-mcp",
    "che-pdf-mcp",
    "che-pixel-mcp",
    "che-pptx-mcp",
    "che-svg-mcp",
    "che-telegram-mcp",
    "che-things-mcp",
    "che-word-mcp",
    "che-xcode-mcp",
    "che-zotero-mcp",
    "checklist-visibility",
    "claude-hot-limit",
    "claude-switch",
    "codex-pro",
    "doc-guardian",
    "docflow",
    "gifthub",
    "harness-devtools",
    "idd-route",
    "issue-driven-dev",
    "lean-prover",
    "live-submission-guidelines",
    "livedocs",
    "macdoc",
    "math-tools",
    "mic-frequency-response",
    "pai-lenses",
    "parallel-ai-agents",
    "perspective-writer",
    "plaud-mcp-connector",
    "postgresql-guide",
    "propositions",
    "r-docs-guide",
    "r-shiny-debugger",
    "rush",
    "safari-browser",
    "skill-best-practices",
    "tool-finder",
    "truth-conditions",
}
EXPECTED_CODEX_ONLY_NAMES = {
    "ai-docs-guide",
    "claude-config-guide",
    "cli-tools",
    "codex-batch",
    "mcp-tools",
    "plugin-tools",
}
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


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

    def test_rejects_non_object_entries_with_kind_and_index(self):
        root = self.make_fixture()
        write_json(root / ".agents/plugins/marketplace.json", {"plugins": [None]})
        write_json(root / "sources/plugins.json", {"schemaVersion": 1, "plugins": [None]})
        write_json(root / "sources/components.json", {"schemaVersion": 1, "plugins": [None]})

        self.assertEqual(
            [
                "invalid component entry at index 0",
                "invalid marketplace entry at index 0",
                "invalid source entry at index 0",
            ],
            audit_repository(root),
        )

    def test_cli_reports_each_denylisted_plugin_on_stderr(self):
        root = self.make_fixture(marketplace_names=["alpha", "beta"])
        denylist = root / "denylist.txt"
        denylist.write_text("beta\n\nalpha\n", encoding="utf-8")

        result = subprocess.run(
            [
                sys.executable,
                "scripts/audit_codex_compat.py",
                "--root",
                str(root),
                "--denylist",
                str(denylist),
            ],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(1, result.returncode)
        self.assertEqual("", result.stdout)
        self.assertEqual(
            [
                "denylisted public plugin: alpha",
                "denylisted public plugin: beta",
            ],
            result.stderr.splitlines(),
        )

    def test_cli_accepts_public_fixture_with_root_option(self):
        root = self.make_fixture()

        result = subprocess.run(
            [sys.executable, "scripts/audit_codex_compat.py", "--root", str(root)],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(0, result.returncode)
        self.assertEqual("", result.stdout)
        self.assertEqual("", result.stderr)

    def test_accepts_public_fixture(self):
        root = self.make_fixture()
        self.assertEqual([], audit_repository(root))

    def test_public_source_ledger_has_exact_names(self):
        ledger = json.loads((REPOSITORY_ROOT / "sources/plugins.json").read_text(encoding="utf-8"))

        self.assertEqual(
            EXPECTED_PUBLIC_SOURCE_NAMES,
            {entry["name"] for entry in ledger["plugins"]},
        )
        self.assertEqual(EXPECTED_CODEX_ONLY_NAMES, set(ledger["codexOnlyNames"]))

    def test_public_component_ledger_covers_each_source_with_typed_mappings(self):
        ledger = json.loads((REPOSITORY_ROOT / "sources/components.json").read_text(encoding="utf-8"))

        self.assertEqual(
            EXPECTED_PUBLIC_SOURCE_NAMES,
            {entry["name"] for entry in ledger["plugins"]},
        )
        for entry in ledger["plugins"]:
            self.assertEqual(
                {"name", "skills", "commands", "agents", "hooks", "mcpServers"},
                set(entry),
            )
            self.assertIsInstance(entry["skills"], list)
            self.assertIsInstance(entry["commands"], dict)
            self.assertIsInstance(entry["agents"], dict)
            self.assertIsInstance(entry["hooks"], dict)
            self.assertIsInstance(entry["mcpServers"], list)

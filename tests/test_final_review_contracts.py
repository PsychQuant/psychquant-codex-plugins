import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.audit_codex_compat import audit_repository


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CLAUDE_RUNTIME_TOKENS = (
    "$ARGUMENTS",
    "TaskCreate",
    "TaskUpdate",
    "AskUserQuestion",
    "run_in_background",
    "mcp__plugin_",
    "mcp__rush__",
    "EnterPlanMode",
    "ExitPlanMode",
)
EXPECTED_RUNTIME_METADATA = {
    "bestasr": ("0.16.0", "PsychQuant/bestASR", "bestasr-mcp"),
    "bestocr": ("0.10.0", "PsychQuant/bestOCR", "bestocr-mcp"),
    "che-apple-mail-mcp": ("2.26.0", "PsychQuant/che-apple-mail-mcp", "CheAppleMailMCP"),
    "che-apple-notes-mcp": ("0.2.1", "PsychQuant/che-apple-notes-mcp", "CheAppleNotesMCP"),
    "che-biblatex-mcp": ("0.4.0", "kiki830621/che-biblatex-mcp", "CheBiblatexMCP"),
    "che-duckdb-mcp": ("2.3.0", "PsychQuant/che-duckdb-mcp", "CheDuckDBMCP"),
    "che-ical-mcp": ("1.15.0", "PsychQuant/che-ical-mcp", "CheICalMCP"),
    "che-keychain": ("0.2.0", "PsychQuant/che-keychain", "CheKeychain"),
    "che-pdf-mcp": ("0.2.0", "PsychQuant/che-pdf-mcp", "ChePDFMCP"),
    "che-pixel-mcp": ("0.1.1", "PsychQuant/che-pixel-mcp", "ChePixelMCP"),
    "che-pptx-mcp": ("0.1.0", "PsychQuant/che-pptx-mcp", "ChePPTXMCP"),
    "che-svg-mcp": ("0.1.1", "PsychQuant/che-svg-mcp", "CheSvgMCP"),
    "che-things-mcp": ("1.6.2", "PsychQuant/che-things-mcp", "CheThingsMCP"),
    "che-word-mcp": ("3.22.0", "PsychQuant/che-word-mcp", "CheWordMCP"),
    "che-xcode-mcp": ("1.0.1", "PsychQuant/che-xcode-mcp", "CheXcodeMCP"),
    "che-zotero-mcp": ("1.0.2", "PsychQuant/che-zotero-mcp", "CheZoteroMCP"),
    "idd-route": ("0.3.0", "PsychQuant/idd-route-swift", "idd-route"),
    "livedocs": ("0.9.0", "PsychQuant/livedocs", "CheLiveDocsMCP"),
    "macdoc": ("0.5.0", "PsychQuant/macdoc", "macdoc"),
    "rush": ("1.0.0", "PsychQuant/rush", "Rush"),
}


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def manifest_loaded_skills(root: Path) -> list[Path]:
    marketplace = load_json(root / ".agents/plugins/marketplace.json")
    skills: list[Path] = []
    for entry in marketplace["plugins"]:
        plugin_root = root / entry["source"]["path"]
        manifest = load_json(plugin_root / ".codex-plugin/plugin.json")
        if "skills" in manifest:
            skills.extend(sorted(plugin_root.glob("skills/*/SKILL.md")))
    return skills


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def write_audit_fixture(root: Path) -> None:
    write_json(
        root / ".agents/plugins/marketplace.json",
        {
            "plugins": [
                {
                    "name": "alpha",
                    "source": {"source": "local", "path": "./plugins/alpha"},
                    "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                    "category": "Developer Tools",
                }
            ]
        },
    )
    write_json(
        root / "plugins/alpha/.codex-plugin/plugin.json",
        {"name": "alpha", "version": "1.0.0", "interface": {"category": "Developer Tools"}},
    )
    write_json(
        root / "sources/plugins.json",
        {
            "schemaVersion": 1,
            "codexOnlyNames": [],
            "plugins": [
                {
                    "name": "alpha",
                    "sourceRepo": "Public/example",
                    "sourcePath": "plugins/alpha",
                    "sourceRef": "a" * 40,
                    "sourceVersion": "1.0.0",
                    "visibility": "public",
                    "license": "MIT",
                    "syncMode": "overlay",
                }
            ],
        },
    )
    write_json(
        root / "sources/components.json",
        {
            "schemaVersion": 1,
            "plugins": [
                {
                    "name": "alpha",
                    "skills": [],
                    "commands": {},
                    "agents": {},
                    "hooks": {},
                    "mcpServers": [],
                }
            ],
        },
    )


class FinalArtifactContractTest(unittest.TestCase):
    def test_all_manifest_loaded_skills_use_codex_runtime_semantics(self):
        skills = manifest_loaded_skills(REPOSITORY_ROOT)
        self.assertEqual(238, len(skills))

        violations = []
        for skill in skills:
            text = skill.read_text(encoding="utf-8")
            for token in CLAUDE_RUNTIME_TOKENS:
                if token in text:
                    violations.append(f"{skill.relative_to(REPOSITORY_ROOT)}: {token}")
        self.assertEqual([], violations)

    def test_source_command_and_agent_snapshots_are_not_auto_discovered(self):
        discovered_commands = sorted(REPOSITORY_ROOT.glob("plugins/*/commands/*.md"))
        discovered_agents = sorted(REPOSITORY_ROOT.glob("plugins/*/agents/*.md"))
        snapshot_commands = sorted(
            REPOSITORY_ROOT.glob("plugins/*/source-components/commands/*.md")
        )
        snapshot_agents = sorted(
            REPOSITORY_ROOT.glob("plugins/*/source-components/agents/*.md")
        )

        self.assertEqual([], discovered_commands)
        self.assertEqual([], discovered_agents)
        self.assertEqual(42, len(snapshot_commands))
        self.assertEqual(2, len(snapshot_agents))

    def test_runtime_metadata_has_exact_public_binary_pins(self):
        for plugin_name, expected in EXPECTED_RUNTIME_METADATA.items():
            with self.subTest(plugin=plugin_name):
                metadata_path = REPOSITORY_ROOT / "plugins" / plugin_name / "runtime.json"
                self.assertTrue(metadata_path.is_file(), metadata_path)
                metadata = load_json(metadata_path)
                self.assertEqual(
                    {"binaryVersion", "repository", "asset"},
                    set(metadata),
                )
                self.assertEqual(expected, (
                    metadata["binaryVersion"],
                    metadata["repository"],
                    metadata["asset"],
                ))

        runtime_files = [
            path
            for path in (REPOSITORY_ROOT / "plugins").glob("*/bin/*")
            if path.is_file()
        ]
        runtime_files.extend(
            (
                REPOSITORY_ROOT / "plugins/che-apple-mail-mcp/hooks/session-start.sh",
                REPOSITORY_ROOT / "plugins/macdoc/hooks/session-start.sh",
            )
        )
        offenders = [
            path.relative_to(REPOSITORY_ROOT).as_posix()
            for path in runtime_files
            if ".claude-plugin/plugin.json"
            in path.read_text(encoding="utf-8", errors="replace")
        ]
        self.assertEqual([], offenders)

        readers = []
        reader_plugins = set()
        for path in runtime_files:
            text = path.read_text(encoding="utf-8", errors="replace")
            if "RUNTIME_JSON=" not in text:
                continue
            readers.append(path)
            reader_plugins.add(path.parents[1].name)
            self.assertIn("runtime.json", text, path)
            self.assertIn("binaryVersion", text, path)
        self.assertEqual(21, len(readers))
        self.assertEqual(set(EXPECTED_RUNTIME_METADATA), reader_plugins)

    def test_akashic_wrapper_executes_only_user_supplied_executable(self):
        wrapper = REPOSITORY_ROOT / "plugins/akashic-mcp/bin/akashic-mcp-wrapper.sh"
        with tempfile.TemporaryDirectory(prefix="akashic-contract-") as temporary:
            executable = Path(temporary) / "synthetic-runtime"
            executable.write_text(
                "#!/bin/sh\nprintf 'synthetic:%s\\n' \"$*\"\n",
                encoding="utf-8",
            )
            executable.chmod(0o700)
            environment = os.environ.copy()
            environment["AKASHIC_MCP_EXECUTABLE"] = str(executable)
            result = subprocess.run(
                [str(wrapper), "alpha", "beta"],
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )

        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("synthetic:alpha beta\n", result.stdout)

        text = "\n".join(
            path.read_text(encoding="utf-8", errors="replace")
            for path in (REPOSITORY_ROOT / "plugins/akashic-mcp").rglob("*")
            if path.is_file()
        )
        for forbidden in ("gh release", "gh auth", "REPO=", "github.com/"):
            self.assertNotIn(forbidden, text)

    def test_public_payload_has_no_real_home_paths(self):
        real_home = re.compile(r"/Users/(?!example/)[a-z][a-z0-9._-]{1,31}/")
        violations = []
        for path in (REPOSITORY_ROOT / "plugins").rglob("*"):
            if not path.is_file() or "tests" in path.parts or path.suffix == ".pdf":
                continue
            text = path.read_text(encoding="utf-8", errors="replace")
            if real_home.search(text):
                violations.append(path.relative_to(REPOSITORY_ROOT).as_posix())
        self.assertEqual([], violations)

    def test_hook_bearing_plugins_disclose_manual_codex_replacement(self):
        components = load_json(REPOSITORY_ROOT / "sources/components.json")
        hook_entries = [entry for entry in components["plugins"] if entry["hooks"]]
        self.assertEqual(21, len(hook_entries))
        self.assertEqual(26, sum(len(entry["hooks"]) for entry in hook_entries))

        violations = []
        for entry in hook_entries:
            plugin_name = entry["name"]
            plugin_root = REPOSITORY_ROOT / "plugins" / plugin_name
            readme = plugin_root / "README.md"
            if not readme.is_file():
                violations.append(f"{plugin_name}: missing README.md")
                continue
            readme_text = readme.read_text(encoding="utf-8")
            normalized = readme_text.replace("**", "")
            if not re.search(
                r"Codex does not (?:automatically run|run[^.\n]{0,100} automatically)",
                normalized,
            ):
                violations.append(f"{plugin_name}: missing non-automatic disclosure")
            if not re.search(r"`[^`]*(?:hooks|scripts|skills)/[^`]+`", readme_text):
                violations.append(f"{plugin_name}: missing exact replacement path")
            for target in set(entry["hooks"].values()):
                prefix, value = target.split(":", 1)
                if prefix in {"skill", "preflight"}:
                    expected_path = f"`skills/{value}/SKILL.md`"
                    if expected_path not in readme_text:
                        violations.append(f"{plugin_name}: missing {expected_path}")

            manifest = load_json(plugin_root / ".codex-plugin/plugin.json")
            interface = manifest.get("interface", {})
            public_claims = [manifest.get("description", "")]
            public_claims.extend(
                interface.get(field, "")
                for field in ("shortDescription", "longDescription")
            )
            public_claims.extend(interface.get("defaultPrompt", []))
            for claim in public_claims:
                if re.search(
                    r"(?:hook.{0,60}automatically|automatically.{0,60}hook|"
                    r"hook.{0,30}自動|自動.{0,30}hook)",
                    claim,
                    flags=re.IGNORECASE,
                ):
                    violations.append(f"{plugin_name}: automatic hook claim")
                    break
        self.assertEqual([], violations)


class ProductionAuditContractTest(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="codex-audit-")
        self.root = Path(self.temporary.name)
        write_audit_fixture(self.root)

    def tearDown(self):
        self.temporary.cleanup()

    def test_component_audit_rejects_malicious_types_duplicates_and_ghosts(self):
        write_json(
            self.root / "sources/components.json",
            {
                "schemaVersion": 1,
                "plugins": [
                    {
                        "name": "alpha",
                        "skills": ["shared", "shared"],
                        "commands": {"run": "skill:ghost"},
                        "agents": [],
                        "hooks": {"SessionStart": "agent:ghost"},
                        "mcpServers": ["missing", "missing"],
                    }
                ],
            },
        )

        errors = audit_repository(self.root)
        expected_fragments = (
            "alpha field agents must be an object",
            "alpha duplicate skills value: shared",
            "alpha duplicate mcpServers value: missing",
            "alpha missing command skill target: ghost",
            "alpha hook SessionStart has unsupported target: agent:ghost",
            "alpha missing MCP server target: missing",
        )
        for fragment in expected_fragments:
            self.assertIn(fragment, errors)

    def test_external_denylist_checks_identifiers_but_allows_ordinary_prose(self):
        readme = self.root / "plugins/alpha/README.md"
        readme.write_text("An educator can use this ordinary prose.\n", encoding="utf-8")
        self.assertEqual([], audit_repository(self.root, {"educator"}))

        readme.write_text(
            "Install marketplace:educator:private-tool before use.\n",
            encoding="utf-8",
        )
        self.assertIn(
            "denylisted public content: plugins/alpha/README.md:1: educator",
            audit_repository(self.root, {"educator"}),
        )

    def test_component_cli_failure_has_stable_stderr_and_no_traceback(self):
        components = load_json(self.root / "sources/components.json")
        components["plugins"][0]["skills"] = "not-a-list"
        write_json(self.root / "sources/components.json", components)

        result = subprocess.run(
            [
                sys.executable,
                str(REPOSITORY_ROOT / "scripts/audit_codex_compat.py"),
                "--root",
                str(self.root),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(1, result.returncode)
        self.assertEqual("", result.stdout)
        self.assertIn("alpha field skills must be a list", result.stderr)
        self.assertNotIn("Traceback", result.stderr)


class IsolatedInstallContractTest(unittest.TestCase):
    def test_clean_install_has_only_manifest_declared_components(self):
        codex = shutil.which("codex")
        self.assertIsNotNone(codex, "codex CLI is required for the isolated-install contract")
        isolated_root = Path(tempfile.mkdtemp(prefix="codex-marketplace-contract-"))
        resolved_root = isolated_root.resolve()
        try:
            marketplace = load_json(REPOSITORY_ROOT / ".agents/plugins/marketplace.json")
            marketplace_name = marketplace["name"]
            expected_names = [entry["name"] for entry in marketplace["plugins"]]
            environment = os.environ.copy()
            environment["CODEX_HOME"] = str(resolved_root)

            add_marketplace = subprocess.run(
                [codex, "plugin", "marketplace", "add", str(REPOSITORY_ROOT)],
                env=environment,
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(0, add_marketplace.returncode, add_marketplace.stderr)
            for plugin_name in expected_names:
                install = subprocess.run(
                    [codex, "plugin", "add", f"{plugin_name}@{marketplace_name}", "--json"],
                    env=environment,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                self.assertEqual(0, install.returncode, install.stderr)

            cache_root = resolved_root / "plugins/cache" / marketplace_name
            installed_names = sorted(path.name for path in cache_root.iterdir() if path.is_dir())
            self.assertEqual(expected_names, installed_names)
            migrated = sorted(cache_root.glob("*/*/.codex-plugin/migrated-command-skills/*/SKILL.md"))
            source_agents = sorted(cache_root.glob("*/*/agents/*.md"))
            installed_skills = sorted(cache_root.glob("*/*/skills/*/SKILL.md"))
            self.assertEqual([], migrated)
            self.assertEqual([], source_agents)
            self.assertEqual(238, len(installed_skills))

            for plugin_name in EXPECTED_RUNTIME_METADATA:
                versions = list((cache_root / plugin_name).iterdir())
                self.assertEqual(1, len(versions), plugin_name)
                self.assertTrue((versions[0] / "runtime.json").is_file(), plugin_name)

            mcp_file_count = 0
            mcp_server_count = 0
            for plugin_name in expected_names:
                versions = list((cache_root / plugin_name).iterdir())
                self.assertEqual(1, len(versions), plugin_name)
                installed_plugin = versions[0]
                mcp_path = installed_plugin / ".mcp.json"
                if not mcp_path.is_file():
                    continue
                mcp_file_count += 1
                servers = load_json(mcp_path)["mcpServers"]
                mcp_server_count += len(servers)
                for server_name, server in servers.items():
                    self.assertEqual(".", server.get("cwd"), server_name)
                    command = server["command"]
                    if command.startswith("./"):
                        executable = installed_plugin / command
                        self.assertTrue(executable.is_file(), executable)
                        self.assertTrue(os.access(executable, os.X_OK), executable)
                    else:
                        self.assertIsNotNone(shutil.which(command), command)
            self.assertEqual(25, mcp_file_count)
            self.assertEqual(23, mcp_server_count)
        finally:
            self.assertEqual(resolved_root, isolated_root.resolve())
            self.assertTrue(resolved_root.is_dir())
            self.assertFalse(resolved_root.is_symlink())
            shutil.rmtree(resolved_root)
            self.assertFalse(resolved_root.exists())

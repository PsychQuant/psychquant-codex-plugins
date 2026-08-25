import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.audit_codex_compat import audit_repository, parse_skill_frontmatter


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
HOST_CALL_PATTERNS = {
    "Skill(": re.compile(r"\bSkill\("),
    "Workflow(": re.compile(r"\bWorkflow\("),
    "Agent(": re.compile(r"\bAgent\("),
    "SendMessage": re.compile(r"\bSendMessage\b"),
    "WebFetch(": re.compile(r"\bWebFetch\("),
    "WebSearch(": re.compile(r"\bWebSearch\("),
    "Bash(": re.compile(r"\bBash\("),
    "Read(": re.compile(r"\bRead\("),
    "Write(": re.compile(r"\bWrite\("),
    "Edit(": re.compile(r"\bEdit\("),
    "Glob(": re.compile(r"\bGlob\("),
    "Grep(": re.compile(r"\bGrep\("),
    "Task(": re.compile(r"\bTask\("),
    "TodoWrite(": re.compile(r"\bTodoWrite\("),
}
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

    def test_manifest_loaded_skills_do_not_invoke_host_specific_pseudo_apis(self):
        violations = []
        for skill in manifest_loaded_skills(REPOSITORY_ROOT):
            for line_number, line in enumerate(
                skill.read_text(encoding="utf-8").splitlines(), 1
            ):
                for label, pattern in HOST_CALL_PATTERNS.items():
                    if pattern.search(line):
                        violations.append(
                            f"{skill.relative_to(REPOSITORY_ROOT)}:{line_number}: {label}"
                        )
                if re.search(
                    r"Codex plan/task tracker\s+(?:add-item|update-item)", line
                ):
                    violations.append(
                        f"{skill.relative_to(REPOSITORY_ROOT)}:{line_number}: "
                        "fixed tracker pseudo API"
                    )
                if re.search(
                    r"Codex plan/task tracker[^\n]{0,60}"
                    r"(?:新增項目|更新對應項目)\(",
                    line,
                ):
                    violations.append(
                        f"{skill.relative_to(REPOSITORY_ROOT)}:{line_number}: "
                        "tracker prose resembles a callable API"
                    )
        self.assertEqual([], violations)

    def test_claude_target_skill_templates_are_isolated_and_valid(self):
        template_paths = (
            REPOSITORY_ROOT
            / "plugins/plugin-tools/skills/plugin-create/references/claude-skill-template.md",
            REPOSITORY_ROOT
            / "plugins/harness-devtools/skills/plugin-create/references/claude-skill-template.md",
        )
        for template_path in template_paths:
            with self.subTest(template=template_path):
                self.assertTrue(template_path.is_file(), template_path)
                template = template_path.read_text(encoding="utf-8")
                match = re.search(r"```yaml\n---\n(.*?)\n---\n```", template, re.DOTALL)
                self.assertIsNotNone(match, template_path)
                parse_errors: list[str] = []
                frontmatter = parse_skill_frontmatter(
                    match.group(1), template_path.as_posix(), parse_errors
                )
                self.assertEqual([], parse_errors)
                self.assertIsNotNone(frontmatter)
                self.assertEqual("{skill-name}", frontmatter["name"])
                self.assertTrue(frontmatter["description"].strip())
                self.assertEqual(
                    ["Read", "Write", "Edit", "Bash", "AskUserQuestion"],
                    frontmatter["allowed-tools"],
                )

                canonical = template_path.parents[1] / "SKILL.md"
                canonical_text = canonical.read_text(encoding="utf-8")
                self.assertIn(
                    "references/claude-skill-template.md", canonical_text, canonical
                )
                self.assertNotIn("allowed-tools:", canonical_text)
                self.assertNotIn("AskUserQuestion", canonical_text)

    def test_tool_finder_shell_templates_parse_with_bash(self):
        for name in ("which", "which-better"):
            skill = REPOSITORY_ROOT / f"plugins/tool-finder/skills/{name}/SKILL.md"
            blocks = [
                block
                for block in re.findall(
                    r"```bash\n(.*?)\n```", skill.read_text(encoding="utf-8"), re.DOTALL
                )
                if "USER_REQUEST=" in block
            ]
            self.assertEqual(1, len(blocks), skill)
            result = subprocess.run(
                ["bash", "-n"],
                input=blocks[0],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(0, result.returncode, f"{skill}: {result.stderr}")

    def test_skill_best_practices_describes_tracker_as_runtime_capability(self):
        skill = (
            REPOSITORY_ROOT
            / "plugins/skill-best-practices/skills/skill-best-practices/SKILL.md"
        )
        text = skill.read_text(encoding="utf-8")
        self.assertNotIn("Claude Code's `Codex plan/task tracker", text)
        self.assertNotIn("Codex plan/task tracker add-item", text)
        self.assertIn("目前 runtime 可用的 plan/task tracker", text)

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

    def test_packaged_pdfs_contain_no_raw_home_paths(self):
        pdfs = sorted((REPOSITORY_ROOT / "plugins").rglob("*.pdf"))
        self.assertGreater(len(pdfs), 0)
        violations = [
            path.relative_to(REPOSITORY_ROOT).as_posix()
            for path in pdfs
            if b"/Users/" in path.read_bytes()
        ]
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

    def assert_api_and_cli_reject(
        self,
        expected_fragments: tuple[str, ...],
        *,
        no_site_packages: bool = False,
    ) -> None:
        errors = audit_repository(self.root)
        interpreter = [sys.executable]
        if no_site_packages:
            interpreter.append("-S")
        result = subprocess.run(
            interpreter
            + [
                str(REPOSITORY_ROOT / "scripts/audit_codex_compat.py"),
                "--root",
                str(self.root),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        with self.subTest(contract="production-api"):
            for fragment in expected_fragments:
                self.assertIn(fragment, errors)
        with self.subTest(contract="production-cli"):
            self.assertEqual(1, result.returncode)
            self.assertEqual("", result.stdout)
            for fragment in expected_fragments:
                self.assertIn(fragment, result.stderr)
            self.assertNotIn("Traceback", result.stderr)

    def test_component_cli_runs_without_site_packages(self):
        result = subprocess.run(
            [
                sys.executable,
                "-S",
                str(REPOSITORY_ROOT / "scripts/audit_codex_compat.py"),
                "--root",
                str(self.root),
            ],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("", result.stdout)
        self.assertEqual("", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_stdlib_frontmatter_parser_handles_legal_yaml_scalar_forms(self):
        cases = (
            (
                'name: "quoted-skill"\n'
                'description: "Use when a request contains: a colon and '
                '\\"quoted text\\"."\n'
                "license: MIT\n"
                'allowed-tools: [Read, "AskUserQuestion"]\n'
                "metadata:\n  audience: public\n",
                "quoted-skill",
                'Use when a request contains: a colon and "quoted text".',
                ["Read", "AskUserQuestion"],
            ),
            (
                "name: 'block-skill'\n"
                "description: >-\n"
                "  Use when a request spans\n"
                "  more than one line: safely.\n"
                "allowed-tools:\n"
                "  - Read\n"
                "  - 'AskUserQuestion'\n",
                "block-skill",
                "Use when a request spans more than one line: safely.",
                ["Read", "AskUserQuestion"],
            ),
            (
                "name: literal-skill\n"
                "description: |-\n"
                "  First line: context\n"
                "  Second line\n",
                "literal-skill",
                "First line: context\nSecond line",
                None,
            ),
        )
        for source, expected_name, expected_description, expected_tools in cases:
            with self.subTest(name=expected_name):
                errors: list[str] = []
                parsed = parse_skill_frontmatter(source, expected_name, errors)
                self.assertEqual([], errors)
                self.assertIsNotNone(parsed)
                self.assertEqual(expected_name, parsed["name"])
                self.assertEqual(expected_description, parsed["description"])
                if expected_tools is not None:
                    self.assertEqual(expected_tools, parsed["allowed-tools"])

    def test_stdlib_frontmatter_parser_rejects_malformed_flow_sequences(self):
        cases = (
            ("allowed-tools: [Read, [nested]]", "nested flow collections"),
            ("allowed-tools: [Read,]", "empty flow sequence item"),
            ("allowed-tools: [Read", "unterminated flow sequence"),
            ("allowed-tools: [Read, *missing]", "aliases, anchors, and tags"),
            ("allowed-tools: [Read # hidden]", "comments inside flow sequences"),
        )
        for flow_line, expected in cases:
            with self.subTest(flow=flow_line):
                errors: list[str] = []
                parsed = parse_skill_frontmatter(
                    f"name: flow-skill\n"
                    f"description: Use when testing.\n{flow_line}\n",
                    "fixture.md",
                    errors,
                )
                self.assertIsNone(parsed)
                self.assertEqual(1, len(errors))
                self.assertIn(expected, errors[0])

    def test_component_audit_rejects_malformed_yaml_control_syntax(self):
        cases = (
            (
                "unquoted-colon",
                "name: bad\ndescription: foo: bar\n",
                "invalid skill frontmatter: plugins/alpha/skills/bad/SKILL.md: "
                "field description: "
                "unquoted structural ': '",
            ),
            (
                "missing-alias",
                "name: bad\ndescription: *missing\n",
                "invalid skill frontmatter: plugins/alpha/skills/bad/SKILL.md: "
                "field description: "
                "YAML aliases, anchors, and tags are unsupported",
            ),
            (
                "unsafe-tag",
                "name: bad\ndescription: !!python/object:foo {}\n",
                "invalid skill frontmatter: plugins/alpha/skills/bad/SKILL.md: "
                "field description: "
                "YAML aliases, anchors, and tags are unsupported",
            ),
            (
                "malformed-flow-mapping",
                "name: bad\ndescription: Use when testing.\nmetadata: {foo: [}\n",
                "invalid skill frontmatter: plugins/alpha/skills/bad/SKILL.md: "
                "field metadata: "
                "flow mappings are unsupported",
            ),
        )
        components = load_json(self.root / "sources/components.json")
        components["plugins"][0]["skills"] = ["bad"]
        write_json(self.root / "sources/components.json", components)
        skill = self.root / "plugins/alpha/skills/bad/SKILL.md"
        skill.parent.mkdir(parents=True, exist_ok=True)

        for label, frontmatter, expected in cases:
            with self.subTest(case=label):
                skill.write_text(
                    f"---\n{frontmatter}---\n\n# Bad\n", encoding="utf-8"
                )
                self.assert_api_and_cli_reject(
                    (expected,), no_site_packages=True
                )

    def test_component_audit_rejects_malicious_top_level_schema(self):
        components = load_json(self.root / "sources/components.json")
        components["schemaVersion"] = 2
        components["unexpected"] = True
        write_json(self.root / "sources/components.json", components)
        self.assert_api_and_cli_reject(
            (
                "sources/components.json fields must be exactly: plugins, schemaVersion",
                "sources/components.json schemaVersion must equal 1",
            )
        )

    def test_component_audit_rejects_empty_skill_body_and_description(self):
        skill = self.root / "plugins/alpha/skills/empty/SKILL.md"
        skill.parent.mkdir(parents=True, exist_ok=True)
        skill.write_text(
            '---\nname: empty\ndescription: ""\n---\n\n', encoding="utf-8"
        )
        components = load_json(self.root / "sources/components.json")
        components["plugins"][0]["skills"] = ["empty"]
        write_json(self.root / "sources/components.json", components)
        self.assert_api_and_cli_reject(
            (
                "alpha skill description must be non-empty: empty",
                "alpha skill body must be non-empty: empty",
            )
        )

    def test_component_audit_rejects_empty_map_key_and_target(self):
        skill = self.root / "plugins/alpha/skills/run/SKILL.md"
        skill.parent.mkdir(parents=True, exist_ok=True)
        skill.write_text(
            "---\nname: run\ndescription: Run safely.\n---\n\n# Run\n",
            encoding="utf-8",
        )
        components = load_json(self.root / "sources/components.json")
        components["plugins"][0]["commands"] = {"": ""}
        write_json(self.root / "sources/components.json", components)
        self.assert_api_and_cli_reject(
            (
                "alpha field commands keys must be non-empty strings",
                "alpha field commands values must be non-empty strings",
            )
        )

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

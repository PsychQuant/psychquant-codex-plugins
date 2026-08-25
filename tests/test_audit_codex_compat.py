import json
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from scripts.audit_codex_compat import audit_repository, read_denylist


EXPECTED_PUBLIC_SOURCE_NAMES = (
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
)
EXPECTED_CODEX_ONLY_NAMES = (
    "ai-docs-guide",
    "claude-config-guide",
    "cli-tools",
    "codex-batch",
    "mcp-tools",
    "plugin-tools",
)
EXPECTED_MARKETPLACE_NAMES = tuple(
    sorted(EXPECTED_PUBLIC_SOURCE_NAMES + EXPECTED_CODEX_ONLY_NAMES)
)
EXPECTED_CODEX_ONLY_VERSIONS = {
    "ai-docs-guide": "1.4.0",
    "claude-config-guide": "1.0.0",
    "cli-tools": "1.0.1",
    "codex-batch": "1.0.0",
    "mcp-tools": "1.14.0",
    "plugin-tools": "1.12.0",
}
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
MANIFEST_KEY_ORDER = (
    "name",
    "version",
    "description",
    "author",
    "homepage",
    "repository",
    "license",
    "keywords",
    "skills",
    "mcpServers",
    "apps",
    "interface",
)
INTERFACE_KEY_ORDER = (
    "displayName",
    "shortDescription",
    "longDescription",
    "developerName",
    "category",
    "capabilities",
    "defaultPrompt",
)
EXPECTED_PUBLIC_AUTHOR_NAMES = {
    name: (
        "PsychQuant"
        if name in {"bestasr", "bestocr"}
        else "che (PsychQuantMusic)"
        if name == "mic-frequency-response"
        else "Che Cheng"
    )
    for name in EXPECTED_PUBLIC_SOURCE_NAMES
}
EXPECTED_MISSING_PAYLOAD_NAMES = (
    "agent-cacher",
    "akashic-mcp",
    "anything-downloader",
    "batch-ocr",
    "bestasr",
    "bestocr",
    "che-biblatex-mcp",
    "che-keychain",
    "che-latex-mcp",
    "che-pdf-mcp",
    "che-pptx-mcp",
    "checklist-visibility",
    "claude-hot-limit",
    "codex-pro",
    "doc-guardian",
    "docflow",
    "harness-devtools",
    "idd-route",
    "live-submission-guidelines",
    "livedocs",
    "math-tools",
    "mic-frequency-response",
    "pai-lenses",
    "plaud-mcp-connector",
    "propositions",
    "rush",
    "skill-best-practices",
    "truth-conditions",
)
PAYLOAD_DIRECTORY_NAMES = {
    "assets",
    "bin",
    "docs",
    "lib",
    "references",
    "rules",
    "runtime",
    "scripts",
    "server",
    "servers",
    "skills",
    "src",
}
SOURCE_PROJECTION_FIELDS = ('name', 'sourceRepo', 'sourcePath', 'sourceRef', 'sourceVersion', 'visibility', 'license', 'syncMode')
EXPECTED_SOURCE_PROJECTION = (('agent-cacher', 'PsychQuant/psychquant-claude-plugins', 'plugins/agent-cacher', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '0.1.0', 'public', 'MIT', 'overlay'),
 ('akashic-mcp', 'PsychQuant/psychquant-claude-plugins', 'plugins/akashic-mcp', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '0.4.0', 'public', 'MIT', 'overlay'),
 ('anything-downloader', 'PsychQuant/anything-downloader', 'plugins/anything-downloader', '95447f134dcb33e69c54d7ec46456e6a5f55a1ef', '0.2.0', 'public', 'UNSPECIFIED', 'overlay'),
 ('archive-first', 'PsychQuant/psychquant-claude-plugins', 'plugins/archive-first', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '2.2.0', 'public', 'MIT', 'overlay'),
 ('batch-ocr', 'PsychQuant/psychquant-claude-plugins', 'plugins/batch-ocr', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '0.1.0', 'public', 'MIT', 'overlay'),
 ('bestasr', 'PsychQuant/bestASR', 'plugins/bestasr', 'c9c1aa777ed0e5a0f3f0ebec2b8197bcb23127e6', '0.16.0', 'public', 'UNSPECIFIED', 'overlay'),
 ('bestocr', 'PsychQuant/bestOCR', 'plugins/bestocr', '86b4b3b5fee2bf3a5c510b578d1d2cc137722684', '0.10.0', 'public', 'UNSPECIFIED', 'overlay'),
 ('che-apple-dev', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-apple-dev', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.2.0', 'public', 'MIT', 'overlay'),
 ('che-apple-mail-mcp', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-apple-mail-mcp', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '2.44.1', 'public', 'MIT', 'overlay'),
 ('che-apple-notes-mcp', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-apple-notes-mcp', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '0.2.1', 'public', 'MIT', 'overlay'),
 ('che-archive-lines', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-archive-lines', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.0.0', 'public', 'MIT', 'overlay'),
 ('che-axiom-systems', 'PsychQuant/che-axiom-systems', 'plugins/che-axiom-systems', '34764672acd4ef0886358bab9525c7842a0a815d', '1.5.0', 'public', 'MIT', 'overlay'),
 ('che-biblatex-mcp', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-biblatex-mcp', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '0.4.0', 'public', 'MIT', 'overlay'),
 ('che-bot-toolkit', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-bot-toolkit', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '0.1.0', 'public', 'MIT', 'overlay'),
 ('che-creative-suite', 'PsychQuant/macreate', 'plugins/che-creative-suite', '3425b498b01cce4d8a894c12327435baba00b571', '0.1.0', 'public', 'MIT', 'overlay'),
 ('che-dropbox-ignore', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-dropbox-ignore', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '2.1.0', 'public', 'MIT', 'overlay'),
 ('che-duckdb-mcp', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-duckdb-mcp', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '2.3.0', 'public', 'MIT', 'overlay'),
 ('che-ical-mcp', 'PsychQuant/che-ical-mcp', 'plugin', '756a70cfbc15411ca80274c5d7fea6636eb9623a', '1.15.0', 'public', 'MIT', 'overlay'),
 ('che-keychain', 'PsychQuant/che-keychain', 'plugin', '6da3af60b8458b28f7c5239b5e49b4e1fe8e099d', '0.2.0', 'public', 'MIT', 'overlay'),
 ('che-latex-mcp', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-latex-mcp', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '0.5.0', 'public', 'MIT', 'overlay'),
 ('che-pdf-mcp', 'PsychQuant/macdoc', 'plugins/che-pdf-mcp', 'f3efc3fa8ca1831a4900e55d6f0578e3fbd1a9b5', '0.1.3', 'public', 'UNSPECIFIED', 'overlay'),
 ('che-pixel-mcp', 'PsychQuant/macreate', 'plugins/che-pixel-mcp', '3425b498b01cce4d8a894c12327435baba00b571', '0.1.1', 'public', 'MIT', 'overlay'),
 ('che-pptx-mcp', 'PsychQuant/macdoc', 'plugins/che-pptx-mcp', 'f3efc3fa8ca1831a4900e55d6f0578e3fbd1a9b5', '0.1.2', 'public', 'UNSPECIFIED', 'overlay'),
 ('che-svg-mcp', 'PsychQuant/macreate', 'plugins/che-svg-mcp', '3425b498b01cce4d8a894c12327435baba00b571', '0.1.1', 'public', 'MIT', 'overlay'),
 ('che-telegram-mcp', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-telegram-mcp', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.3.2', 'public', 'MIT', 'overlay'),
 ('che-things-mcp', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-things-mcp', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.6.2', 'public', 'MIT', 'overlay'),
 ('che-word-mcp', 'PsychQuant/macdoc', 'plugins/che-word-mcp', 'f3efc3fa8ca1831a4900e55d6f0578e3fbd1a9b5', '3.22.0', 'public', 'MIT', 'overlay'),
 ('che-xcode-mcp', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-xcode-mcp', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.0.1', 'public', 'MIT', 'overlay'),
 ('che-zotero-mcp', 'PsychQuant/psychquant-claude-plugins', 'plugins/che-zotero-mcp', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.0.2', 'public', 'MIT', 'overlay'),
 ('checklist-visibility', 'PsychQuant/claude-code-logos', 'lab/checklist-visibility', '0e58dd04a2accf0c827e65c7340bb6be4874c0e4', '0.1.0', 'public', 'MIT', 'overlay'),
 ('claude-hot-limit', 'PsychQuant/claude-hot-limit', 'plugins/claude-hot-limit', 'c7fe5abe8dbedda1eabe33ac5a3df63448ff5782', '1.19.0', 'public', 'UNSPECIFIED', 'overlay'),
 ('claude-switch', 'PsychQuant/psychquant-claude-plugins', 'plugins/claude-switch', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.0.0', 'public', 'MIT', 'overlay'),
 ('codex-pro', 'PsychQuant/codex-pro', 'plugins/codex-pro', '96ecb15b4724c1eab9d2e2c2944b6ba7811faf26', '0.7.0', 'public', 'MIT', 'overlay'),
 ('doc-guardian', 'PsychQuant/che-plugin-devtools', 'plugins/doc-guardian', 'b3c5129c059f540cc9aa57201e466dd8e8f2e024', '2.0.2', 'public', 'MIT', 'overlay'),
 ('docflow', 'PsychQuant/psychquant-claude-plugins', 'plugins/docflow', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.0.1', 'public', 'MIT', 'overlay'),
 ('gifthub', 'PsychQuant/psychquant-claude-plugins', 'plugins/gifthub', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.2.1', 'public', 'MIT', 'overlay'),
 ('harness-devtools', 'PsychQuant/che-plugin-devtools', 'plugins/harness-devtools', 'b3c5129c059f540cc9aa57201e466dd8e8f2e024', '2.1.0', 'public', 'MIT', 'overlay'),
 ('idd-route', 'PsychQuant/issue-driven-development', 'plugins/idd-route', '8d0ec33df4134e5f324f5154c2eb3c6edfbd0f80', '0.2.1', 'public', 'MIT', 'overlay'),
 ('issue-driven-dev', 'PsychQuant/issue-driven-development', 'plugins/issue-driven-dev', '8d0ec33df4134e5f324f5154c2eb3c6edfbd0f80', '2.103.0', 'public', 'MIT', 'overlay'),
 ('lean-prover', 'PsychQuant/psychquant-claude-plugins', 'plugins/lean-prover', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.1.0', 'public', 'MIT', 'overlay'),
 ('live-submission-guidelines', 'PsychQuant/live-submission-guidelines', 'plugins/live-submission-guidelines', '554d75cb8635dec054286820bb301cc16076612c', '0.2.0', 'public', 'MIT', 'overlay'),
 ('livedocs', 'PsychQuant/livedocs', 'plugins/livedocs', 'f4c0c3c5bb83180638c8514814b5b20aa2f5662d', '0.9.0', 'public', 'MIT', 'overlay'),
 ('macdoc', 'PsychQuant/macdoc', 'plugins/macdoc', 'f3efc3fa8ca1831a4900e55d6f0578e3fbd1a9b5', '1.2.0', 'public', 'UNSPECIFIED', 'overlay'),
 ('math-tools', 'PsychQuant/psychquant-claude-plugins', 'plugins/math-tools', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '0.5.0', 'public', 'MIT', 'overlay'),
 ('mic-frequency-response', 'PsychQuantMusic/mic-frequency-response', '.', '01274bca66e5bc5d07276aca9a029a78db9b2d29', '0.1.0', 'public', 'UNSPECIFIED', 'overlay'),
 ('pai-lenses', 'PsychQuant/pai-lenses', '.', 'b550683111c8ddcc4d359741bc649981cad43f49', '0.1.0', 'public', 'MIT', 'overlay'),
 ('parallel-ai-agents', 'PsychQuant/parallel-ai-agents', 'plugins/parallel-ai-agents', '6fc6883ef1d655f5f782a97accc0a5adacc76226', '2.22.0', 'public', 'MIT', 'overlay'),
 ('perspective-writer', 'PsychQuant/perspective-writer', 'plugins/perspective-writer', '327f43698335d8f126f9a34b95206096cd890779', '4.2.0', 'public', 'UNSPECIFIED', 'overlay'),
 ('plaud-mcp-connector', 'PsychQuant/plaud-mcp-connector', '.', '911fc85813ecd177f81f0b0b07a2d6fc124304ab', '0.8.1', 'public', 'MIT', 'overlay'),
 ('postgresql-guide', 'PsychQuant/psychquant-claude-plugins', 'plugins/postgresql-guide', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.0.0', 'public', 'MIT', 'overlay'),
 ('propositions', 'PsychQuantHsu/propositions-projects', 'plugins/propositions', '37003e9ffb506b53ef0ae8c9278c42474067ace5', '0.2.1', 'public', 'MIT', 'overlay'),
 ('r-docs-guide', 'PsychQuant/psychquant-claude-plugins', 'plugins/r-docs-guide', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.0.0', 'public', 'MIT', 'overlay'),
 ('r-shiny-debugger', 'PsychQuant/psychquant-claude-plugins', 'plugins/r-shiny-debugger', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.3.0', 'public', 'MIT', 'overlay'),
 ('rush', 'PsychQuant/rush', 'plugin', '1f2b49385e954ce5dbeca31070182883c6cd6c71', '1.0.2', 'public', 'MIT', 'overlay'),
 ('safari-browser', 'PsychQuant/psychquant-claude-plugins', 'plugins/safari-browser', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '2.6.0', 'public', 'MIT', 'overlay'),
 ('skill-best-practices', 'PsychQuant/claude-code-logos', 'plugins/skill-best-practices', '0e58dd04a2accf0c827e65c7340bb6be4874c0e4', '0.1.0', 'public', 'MIT', 'overlay'),
 ('tool-finder', 'PsychQuant/psychquant-claude-plugins', 'plugins/tool-finder', 'a8c4c5200f508f5aa6c1a3c3e06b0e98f9a71600', '1.0.0', 'public', 'MIT', 'overlay'),
 ('truth-conditions', 'PsychQuant/truth-conditions', 'plugins/truth-conditions', 'edb4856543580a95121d5caa846b5d321bd46ed8', '0.3.0', 'public', 'UNSPECIFIED', 'overlay'))
EXPECTED_COMPONENT_TOKENS = {'agent-cacher': ('mcp:agent-cacher',),
 'akashic-mcp': ('skill:akashic-bootstrap', 'skill:akashic-bootstrap-workspace', 'mcp:akashic'),
 'anything-downloader': ('skill:add-download-recipe', 'skill:download-from', 'skill:verify-recipes'),
 'archive-first': ('command:archive-files->skill:archive-files',
                   'command:archived-lock->skill:archived-lock',
                   'command:archived-unlock->skill:archived-unlock',
                   'hook:PreToolUse->preflight:archive-first-preflight'),
 'batch-ocr': ('skill:batch-ocr', 'command:batch-ocr->skill:batch-ocr-command', 'command:batch-ocr-resume->skill:batch-ocr-resume', 'command:batch-ocr-status->skill:batch-ocr-status'),
 'bestasr': ('skill:bench-contribute', 'skill:context-ingest', 'skill:srt-proofread', 'skill:transcript', 'skill:transcript-record', 'mcp:bestasr'),
 'bestocr': ('skill:compare', 'skill:consensus', 'skill:evidence-ingest', 'skill:ocr', 'skill:ocr-to', 'mcp:bestocr'),
 'che-apple-dev': ('skill:apple-agreement-accept', 'skill:apple-oauth-setup', 'skill:build-deploy', 'skill:debug-crash', 'skill:device-manage'),
 'che-apple-mail-mcp': ('skill:bulk-operation-preview',
                        'skill:confirmation-protocol',
                        'skill:email-search-disambiguation',
                        'command:archive-mail->skill:archive-mail',
                        'command:archive-mail-migrate->skill:archive-mail-migrate',
                        'command:archive-mail-rebuild-threads->skill:archive-mail-rebuild-threads',
                        'command:archive-mail-repair-synthetic-ids->skill:archive-mail-repair-synthetic-ids',
                        'command:archive-mail-view->skill:archive-mail-view',
                        'hook:SessionStart->documented:README.md#codex-hook-limitations',
                        'mcp:mail'),
 'che-apple-notes-mcp': ('skill:notes-management',
                         'command:list-folders->skill:list-folders',
                         'command:new-note->skill:new-note',
                         'command:search-notes->skill:search-notes',
                         'hook:SessionStart->documented:README.md#codex-hook-limitations',
                         'mcp:notes'),
 'che-archive-lines': ('command:archive-lines->skill:archive-lines',),
 'che-axiom-systems': ('skill:axiom-based', 'skill:axiom-capture', 'skill:axiom-create', 'skill:axiom-validate'),
 'che-biblatex-mcp': ('mcp:biblatex',),
 'che-bot-toolkit': ('skill:inbox-pipeline',),
 'che-creative-suite': ('skill:creative-router', 'agent:creative-agent->skill:creative-agent', 'hook:SessionStart->documented:README.md#codex-hook-limitations'),
 'che-dropbox-ignore': ('command:dropbox-ignore->skill:dropbox-ignore', 'hook:SessionStart->skill:dropbox-ignore'),
 'che-duckdb-mcp': ('skill:che-duckdb-mcp', 'hook:SessionStart->documented:README.md#codex-hook-limitations', 'mcp:duckdb'),
 'che-ical-mcp': ('skill:calendar-management',
                  'skill:troubleshoot-tcc',
                  'command:check-tcc->skill:check-tcc',
                  'command:quick-event->skill:quick-event',
                  'command:remind->skill:remind',
                  'command:today->skill:today',
                  'command:week->skill:week',
                  'hook:PreToolUse->documented:README.md#codex-hook-limitations',
                  'hook:SessionStart->documented:README.md#codex-hook-limitations',
                  'mcp:ical'),
 'che-keychain': ('hook:SessionStart->preflight:keychain-preflight',),
 'che-latex-mcp': ('skill:latex-precompile', 'skill:latex-preview-chunk', 'skill:latex-validate', 'skill:latex-visual-diff', 'mcp:che-latex-mcp'),
 'che-pdf-mcp': ('skill:che-pdf-mcp', 'mcp:pdf'),
 'che-pixel-mcp': ('mcp:pixel',),
 'che-pptx-mcp': ('mcp:pptx',),
 'che-svg-mcp': ('mcp:svg',),
 'che-telegram-mcp': ('skill:telegram-messaging',
                      'command:auth->skill:auth',
                      'command:chats->skill:chats',
                      'command:search->skill:search',
                      'command:send->skill:send',
                      'hook:SessionStart->documented:README.md#codex-hook-limitations',
                      'mcp:telegram-all',
                      'mcp:telegram-bot'),
 'che-things-mcp': ('skill:task-management',
                    'command:inbox->skill:inbox',
                    'command:projects->skill:projects',
                    'command:quick-task->skill:quick-task',
                    'command:today->skill:today',
                    'command:upcoming->skill:upcoming',
                    'hook:SessionStart->documented:README.md#codex-hook-limitations',
                    'mcp:things'),
 'che-word-mcp': ('skill:che-word-mcp', 'mcp:word'),
 'che-xcode-mcp': ('mcp:xcode',),
 'che-zotero-mcp': ('skill:che-zotero-mcp',
                    'command:add-doi->skill:add-doi',
                    'command:cite->skill:cite',
                    'command:recent->skill:recent',
                    'command:search->skill:search',
                    'hook:SessionStart->documented:README.md#codex-hook-limitations',
                    'mcp:zotero'),
 'checklist-visibility': (),
 'claude-hot-limit': ('skill:pacing-playbook', 'hook:PreToolUse->preflight:pacing-preflight', 'hook:SessionStart->preflight:pacing-preflight', 'hook:StopFailure->preflight:pacing-preflight'),
 'claude-switch': ('command:current->skill:current', 'command:list->skill:list', 'command:setup->skill:setup', 'command:switch->skill:switch'),
 'codex-pro': ('skill:codex-adversarial-review',
               'skill:codex-batch',
               'skill:codex-cancel',
               'skill:codex-config',
               'skill:codex-rescue',
               'skill:codex-result',
               'skill:codex-review',
               'skill:codex-setup',
               'skill:codex-status'),
 'doc-guardian': ('skill:changelog-init',
                  'skill:changelog-migrate',
                  'skill:changelog-validate',
                  'skill:doc-guardian',
                  'hook:PostToolUse->preflight:doc-guardian-preflight',
                  'hook:Stop->preflight:doc-guardian-preflight'),
 'docflow': ('skill:doc-synth',),
 'gifthub': ('skill:gfh-import', 'skill:gfh-status', 'hook:PostToolUse->documented:README.md#codex-hook-limitations', 'hook:SessionStart->documented:README.md#codex-hook-limitations'),
 'harness-devtools': ('skill:cli-deploy',
                      'skill:cli-install',
                      'skill:cli-new-app',
                      'skill:cli-upgrade',
                      'skill:mcp-clone',
                      'skill:mcp-clone-references',
                      'skill:mcp-debug',
                      'skill:mcp-deploy',
                      'skill:mcp-diagnose',
                      'skill:mcp-install',
                      'skill:mcp-issue',
                      'skill:mcp-new-app',
                      'skill:mcp-publish',
                      'skill:mcp-sign-pipeline',
                      'skill:mcp-sync',
                      'skill:mcp-test',
                      'skill:mcp-to-plugin',
                      'skill:mcp-upgrade',
                      'skill:plugin-create',
                      'skill:plugin-debug',
                      'skill:plugin-deploy',
                      'skill:plugin-health',
                      'skill:plugin-update',
                      'skill:plugin-upgrade',
                      'hook:PostToolUse->preflight:harness-preflight'),
 'idd-route': ('skill:idd-route-backfill', 'skill:idd-route-recommend', 'skill:idd-route-stats'),
 'issue-driven-dev': ('skill:idd-all',
                      'skill:idd-all-chain',
                      'skill:idd-ask',
                      'skill:idd-clarify',
                      'skill:idd-close',
                      'skill:idd-comment',
                      'skill:idd-config',
                      'skill:idd-diagnose',
                      'skill:idd-edit',
                      'skill:idd-find',
                      'skill:idd-implement',
                      'skill:idd-issue',
                      'skill:idd-list',
                      'skill:idd-plan',
                      'skill:idd-report',
                      'skill:idd-update',
                      'skill:idd-verify',
                      'hook:SessionStart->preflight:idd-preflight'),
 'lean-prover': ('skill:codex-prove-assist', 'skill:grind', 'skill:status', 'agent:lean-prover->skill:lean-prover', 'hook:PostToolUse->documented:README.md#codex-hook-limitations'),
 'live-submission-guidelines': ('skill:add-venue', 'skill:submit-to'),
 'livedocs': ('skill:look-up', 'mcp:livedocs'),
 'macdoc': ('skill:macdoc', 'hook:SessionStart->documented:README.md#codex-hook-limitations'),
 'math-tools': ('skill:clarity-audit', 'skill:manuscript-audit', 'skill:proofread', 'skill:propositions'),
 'mic-frequency-response': ('skill:digitize-frequency-response', 'skill:digitize-polar-pattern'),
 'pai-lenses': (),
 'parallel-ai-agents': ('skill:ensemble-academic-review',
                        'skill:ensemble-code-review',
                        'skill:ensemble-compose',
                        'skill:ensemble-eval',
                        'skill:ensemble-lecture-review',
                        'skill:ensemble-minutes-review'),
 'perspective-writer': ('skill:draft-learner', 'skill:perspective-writer', 'skill:perspective-writer-email', 'skill:role-calibrator', 'skill:save-feedback'),
 'plaud-mcp-connector': ('skill:plaud-audio',
                         'skill:plaud-grep',
                         'skill:plaud-index',
                         'skill:plaud-outline',
                         'skill:plaud-proofread',
                         'skill:plaud-repo-audit',
                         'skill:plaud-srt',
                         'skill:plaud-upload',
                         'hook:SessionStart->documented:README.md#codex-hook-limitations',
                         'mcp:plaud'),
 'postgresql-guide': ('skill:postgresql-guide',),
 'propositions': ('skill:clarity-audit', 'skill:manuscript-audit', 'skill:proofread', 'skill:propositions'),
 'r-docs-guide': ('skill:cran-guide', 'skill:r-docs-guide', 'skill:shiny-guide', 'skill:tidyverse-guide'),
 'r-shiny-debugger': ('command:connect-cloud-logs->skill:connect-cloud-logs', 'command:shiny-adaptive-walk->skill:shiny-adaptive-walk', 'command:shiny-debug->skill:shiny-debug'),
 'rush': ('skill:nearby-bike', 'skill:setup-tdx', 'skill:today-rail', 'hook:SessionStart->documented:README.md#codex-hook-limitations', 'mcp:rush'),
 'safari-browser': ('skill:safari-browser', 'skill:safari-github-star', 'skill:safari-plaud-upload', 'hook:SessionStart->preflight:safari-preflight'),
 'skill-best-practices': ('skill:skill-best-practices',),
 'tool-finder': ('skill:which', 'skill:which-better'),
 'truth-conditions': ('skill:tschema-check',)}
REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
SOURCE_FIELDS = set(SOURCE_PROJECTION_FIELDS)
COMPONENT_FIELDS = {"name", "skills", "commands", "agents", "hooks", "mcpServers"}
HOOK_TARGET_PREFIXES = ("skill:", "reference:", "preflight:", "documented:")
TARGET_PREFIXES = ("skill:", "reference:", "mcp:", "preflight:", "documented:")
CLAUDE_ONLY_ADAPTER_TOKENS = (
    "$ARGUMENTS",
    "TaskCreate",
    "TaskUpdate",
    "AskUserQuestion",
    "run_in_background",
)
DIRECT_REQUEST_ONLY_SKILLS = (
    "plugins/cli-tools/skills/cli-deploy/SKILL.md",
    "plugins/harness-devtools/skills/cli-deploy/SKILL.md",
    "plugins/harness-devtools/skills/mcp-clone-references/SKILL.md",
    "plugins/harness-devtools/skills/mcp-clone/SKILL.md",
    "plugins/harness-devtools/skills/mcp-deploy/SKILL.md",
    "plugins/harness-devtools/skills/mcp-install/SKILL.md",
    "plugins/harness-devtools/skills/mcp-new-app/SKILL.md",
    "plugins/harness-devtools/skills/mcp-publish/SKILL.md",
    "plugins/harness-devtools/skills/mcp-sync/SKILL.md",
    "plugins/harness-devtools/skills/mcp-upgrade/SKILL.md",
    "plugins/mcp-tools/skills/mcp-clone-references/SKILL.md",
    "plugins/mcp-tools/skills/mcp-clone/SKILL.md",
    "plugins/mcp-tools/skills/mcp-deploy/SKILL.md",
    "plugins/mcp-tools/skills/mcp-install/SKILL.md",
    "plugins/mcp-tools/skills/mcp-new-app/SKILL.md",
    "plugins/mcp-tools/skills/mcp-publish/SKILL.md",
    "plugins/mcp-tools/skills/mcp-sync/SKILL.md",
    "plugins/mcp-tools/skills/mcp-upgrade/SKILL.md",
)
MCP_CONFIG_GENERATOR_SKILLS = (
    "plugins/harness-devtools/skills/mcp-deploy/SKILL.md",
    "plugins/harness-devtools/skills/mcp-to-plugin/SKILL.md",
    "plugins/mcp-tools/skills/mcp-deploy/SKILL.md",
    "plugins/mcp-tools/skills/mcp-to-plugin/SKILL.md",
)
MCP_CONFIG_HEALTH_SKILLS = (
    "plugins/harness-devtools/skills/plugin-health/SKILL.md",
    "plugins/plugin-tools/skills/plugin-health/SKILL.md",
)


def reject_duplicate_json_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result: dict[str, object] = {}
    for key, value in pairs:
        if key in result:
            raise AssertionError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def load_contract_json(path: Path) -> dict[str, object]:
    return json.loads(
        path.read_text(encoding="utf-8"),
        object_pairs_hook=reject_duplicate_json_keys,
    )


def flatten_component_tokens(entry: dict[str, object]) -> tuple[str, ...]:
    tokens = [f"skill:{name}" for name in entry["skills"]]
    tokens.extend(f"command:{name}->{target}" for name, target in entry["commands"].items())
    tokens.extend(f"agent:{name}->{target}" for name, target in entry["agents"].items())
    tokens.extend(f"hook:{name}->{target}" for name, target in entry["hooks"].items())
    tokens.extend(f"mcp:{name}" for name in entry["mcpServers"])
    return tuple(tokens)


def markdown_heading_anchors(markdown: str) -> set[str]:
    anchors: set[str] = set()
    counts: dict[str, int] = {}
    for line in markdown.splitlines():
        match = re.match(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", line)
        if not match:
            continue
        heading = re.sub(r"<[^>]+>", "", match.group(1)).strip().lower()
        heading = re.sub(r"[`*_~]", "", heading)
        anchor = re.sub(r"[^\w\- ]", "", heading, flags=re.UNICODE)
        anchor = re.sub(r"\s+", "-", anchor)
        duplicate_index = counts.get(anchor, 0)
        counts[anchor] = duplicate_index + 1
        anchors.add(anchor if duplicate_index == 0 else f"{anchor}-{duplicate_index}")
    return anchors


def parse_skill(path: Path) -> tuple[dict[str, object], str]:
    text = path.read_text(encoding="utf-8")
    match = re.match(r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z", text, flags=re.DOTALL)
    if not match:
        return {}, ""

    metadata: dict[str, object] = {}
    for line in match.group(1).splitlines():
        if not line.strip() or line.startswith((" ", "\t")) or ":" not in line:
            continue
        key, value = line.split(":", 1)
        metadata[key.strip()] = value.strip().strip('"\'')
    return metadata, match.group(2).strip()


def component_target_errors(root: Path, ledger: dict[str, object]) -> list[str]:
    errors: list[str] = []
    for entry in ledger["plugins"]:
        plugin_name = entry["name"]
        plugin_root = root / "plugins" / plugin_name
        targets: list[tuple[str, str]] = []
        targets.extend((f"skill:{name}", "skill") for name in entry["skills"])
        targets.extend((target, "command") for target in entry["commands"].values())
        targets.extend((target, "agent") for target in entry["agents"].values())
        targets.extend((target, "hook") for target in entry["hooks"].values())
        targets.extend((f"mcp:{name}", "mcp") for name in entry["mcpServers"])

        for target, source_kind in targets:
            if not target.startswith(TARGET_PREFIXES):
                errors.append(f"{plugin_name} {source_kind} has unsupported target: {target}")
                continue

            prefix, value = target.split(":", 1)
            if not value:
                errors.append(f"{plugin_name} {source_kind} has empty target: {target}")
                continue

            if prefix in {"skill", "preflight"}:
                skill_path = plugin_root / "skills" / value / "SKILL.md"
                if not skill_path.is_file():
                    errors.append(f"{plugin_name} missing {prefix} target: {value}")
                    continue
                metadata, body = parse_skill(skill_path)
                if set(metadata) != {"name", "description"}:
                    errors.append(f"{plugin_name} invalid {prefix} frontmatter: {value}")
                if metadata.get("name") != value:
                    errors.append(f"{plugin_name} mismatched {prefix} name: {value}")
                if not metadata.get("description") or not body:
                    errors.append(f"{plugin_name} empty {prefix} target: {value}")
            elif prefix == "reference":
                reference_path = plugin_root / value
                if not reference_path.is_file():
                    errors.append(f"{plugin_name} missing reference target: {value}")
            elif prefix == "mcp":
                mcp_path = plugin_root / ".mcp.json"
                if not mcp_path.is_file():
                    errors.append(f"{plugin_name} missing MCP file for target: {value}")
                    continue
                mcp_config = load_contract_json(mcp_path)
                if value not in mcp_config.get("mcpServers", {}):
                    errors.append(f"{plugin_name} missing MCP server target: {value}")
            elif prefix == "documented":
                document, separator, anchor = value.partition("#")
                document_path = plugin_root / document
                if not separator or not anchor or not document_path.is_file():
                    errors.append(f"{plugin_name} missing documented target: {value}")
                    continue
                anchors = markdown_heading_anchors(document_path.read_text(encoding="utf-8"))
                if anchor not in anchors:
                    errors.append(f"{plugin_name} missing documented anchor: {value}")

        skills_root = plugin_root / "skills"
        if not skills_root.is_dir():
            continue
        canonical_by_name: dict[str, list[Path]] = {}
        for skill_path in skills_root.rglob("SKILL.md"):
            relative = skill_path.relative_to(skills_root)
            if len(relative.parts) != 2:
                errors.append(f"{plugin_name} nested skill: {relative.as_posix()}")
            metadata, _ = parse_skill(skill_path)
            skill_name = metadata.get("name")
            if isinstance(skill_name, str) and skill_name:
                canonical_by_name.setdefault(skill_name, []).append(relative)
        for skill_name, paths in canonical_by_name.items():
            if len(paths) > 1:
                locations = ", ".join(path.as_posix() for path in paths)
                errors.append(f"{plugin_name} duplicate skill {skill_name}: {locations}")

    return sorted(errors)


def component_adapter_paths(root: Path, ledger: dict[str, object]) -> list[Path]:
    paths: list[Path] = []
    for entry in ledger["plugins"]:
        plugin_name = entry["name"]
        for source_kind in ("commands", "agents"):
            for target in entry[source_kind].values():
                prefix, skill_name = target.split(":", 1)
                if prefix == "skill":
                    paths.append(root / "plugins" / plugin_name / "skills" / skill_name / "SKILL.md")
    paths.append(root / "plugins/codex-batch/skills/codex-batch/SKILL.md")
    return paths


def write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload), encoding="utf-8")


def structured_denylist_payload() -> dict[str, object]:
    return {
        "privateOnlyNames": ["alpha"],
        "publicClaudeNames": ["alpha-public"],
        "codexOnlyNames": ["beta-codex"],
    }


NONCANONICAL_DENYLIST_NAMES = (
    "-a",
    "a-",
    "a--b",
    "A",
    "a_b",
    "privateOnlyNames:",
    "'alpha'",
    "(alpha)",
    "{alpha}",
    "[alpha]",
    "alpha,",
    "alpha:beta",
    "alpha/beta",
    ".alpha",
)


def write_fixture_repository(
    root: Path,
    names: list[str],
    source_version: str,
    manifest_version: str,
    marketplace_category: str = "Developer Tools",
    manifest_category: str | None = None,
) -> None:
    unique_names = list(dict.fromkeys(names))
    manifest_category = manifest_category or marketplace_category
    for name in unique_names:
        write_json(
            root / "plugins" / name / ".codex-plugin/plugin.json",
            {
                "name": name,
                "version": manifest_version,
                "interface": {"category": manifest_category},
            },
        )
    marketplace_entries = [
        {
            "name": name,
            "source": {"source": "local", "path": f"./plugins/{name}"},
            "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
            "category": marketplace_category,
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
        marketplace_category: str = "Developer Tools",
        manifest_category: str | None = None,
    ) -> Path:
        root = Path(self.temp.name)
        names = marketplace_names or ["alpha"]
        write_fixture_repository(
            root,
            names,
            source_version,
            manifest_version,
            marketplace_category,
            manifest_category,
        )
        return root

    def assert_cli_contract_error(self, root: Path, expected_error: str) -> None:
        result = subprocess.run(
            [sys.executable, "scripts/audit_codex_compat.py", "--root", str(root)],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(1, result.returncode)
        self.assertEqual("", result.stdout)
        self.assertIn(expected_error, result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_cli_rejects_malformed_and_wrong_container_json_without_traceback(self):
        cases = (
            (
                ".agents/plugins/marketplace.json",
                '{"plugins": [}',
                "invalid JSON in .agents/plugins/marketplace.json",
            ),
            (
                ".agents/plugins/marketplace.json",
                "[]",
                ".agents/plugins/marketplace.json must contain a JSON object",
            ),
            (
                ".agents/plugins/marketplace.json",
                '{"plugins": {}}',
                ".agents/plugins/marketplace.json field plugins must be a list",
            ),
            (
                "sources/plugins.json",
                '{"schemaVersion": 1, "codexOnlyNames": [], "plugins": "alpha"}',
                "sources/plugins.json field plugins must be a list",
            ),
            (
                "sources/components.json",
                '"components"',
                "sources/components.json must contain a JSON object",
            ),
        )
        for relative, raw_json, expected_error in cases:
            with self.subTest(path=relative, expected=expected_error):
                root = self.make_fixture()
                (root / relative).write_text(raw_json, encoding="utf-8")
                self.assert_cli_contract_error(root, expected_error)

    def test_cli_rejects_duplicate_json_keys_at_any_depth_without_traceback(self):
        cases = (
            (
                '{"plugins": [], "plugins": []}',
                "duplicate JSON key in .agents/plugins/marketplace.json: plugins",
            ),
            (
                """{
                  "plugins": [{
                    "name": "alpha",
                    "source": {
                      "source": "local",
                      "source": "remote",
                      "path": "./plugins/alpha"
                    },
                    "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                    "category": "Developer Tools"
                  }]
                }""",
                "duplicate JSON key in .agents/plugins/marketplace.json: source",
            ),
        )
        for raw_json, expected_error in cases:
            with self.subTest(expected=expected_error):
                root = self.make_fixture()
                (root / ".agents/plugins/marketplace.json").write_text(
                    raw_json,
                    encoding="utf-8",
                )
                self.assert_cli_contract_error(root, expected_error)

    def test_cli_rejects_wrong_field_types_and_non_object_manifest_without_traceback(self):
        cases = (
            (
                ".agents/plugins/marketplace.json",
                {
                    "plugins": [
                        {
                            "name": ["alpha"],
                            "source": {"source": "local", "path": "./plugins/alpha"},
                            "policy": {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                            "category": "Developer Tools",
                        }
                    ]
                },
                "marketplace entry 0 field name must be a string",
            ),
            (
                "sources/plugins.json",
                {
                    "schemaVersion": 1,
                    "codexOnlyNames": [],
                    "plugins": [
                        {
                            "name": ["alpha"],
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
                "source entry 0 field name must be a string",
            ),
            (
                "sources/components.json",
                {
                    "schemaVersion": 1,
                    "plugins": [
                        {
                            "name": ["alpha"],
                            "skills": [],
                            "commands": {},
                            "agents": {},
                            "hooks": {},
                            "mcpServers": [],
                        }
                    ],
                },
                "component entry 0 field name must be a string",
            ),
        )
        for relative, payload, expected_error in cases:
            with self.subTest(path=relative, expected=expected_error):
                root = self.make_fixture()
                write_json(root / relative, payload)
                self.assert_cli_contract_error(root, expected_error)

        root = self.make_fixture()
        sources = load_contract_json(root / "sources/plugins.json")
        sources["plugins"][0]["sourceRef"] = 7
        write_json(root / "sources/plugins.json", sources)
        self.assert_cli_contract_error(
            root,
            "source entry alpha field sourceRef must be a string",
        )

        root = self.make_fixture()
        marketplace = load_contract_json(root / ".agents/plugins/marketplace.json")
        marketplace["plugins"][0]["source"]["path"] = 7
        write_json(root / ".agents/plugins/marketplace.json", marketplace)
        self.assert_cli_contract_error(
            root,
            "marketplace entry alpha field source.path must be a string",
        )

        root = self.make_fixture()
        marketplace = load_contract_json(root / ".agents/plugins/marketplace.json")
        marketplace["plugins"][0]["category"] = ["Developer Tools"]
        write_json(root / ".agents/plugins/marketplace.json", marketplace)
        self.assert_cli_contract_error(
            root,
            "marketplace entry alpha field category must be a string",
        )

        root = self.make_fixture()
        write_json(root / "plugins/alpha/.codex-plugin/plugin.json", [])
        self.assert_cli_contract_error(
            root,
            "plugins/alpha/.codex-plugin/plugin.json must contain a JSON object",
        )

    def test_rejects_duplicate_marketplace_name(self):
        root = self.make_fixture(marketplace_names=["alpha", "alpha"])
        self.assertIn("duplicate marketplace name: alpha", audit_repository(root))

    def test_rejects_source_manifest_version_mismatch(self):
        root = self.make_fixture(source_version="1.0.0", manifest_version="1.1.0")
        self.assertIn("version mismatch for alpha: source=1.0.0 manifest=1.1.0", audit_repository(root))

    def test_source_version_check_uses_target_name_not_upstream_source_path(self):
        root = self.make_fixture()
        ledger = load_contract_json(root / "sources/plugins.json")
        ledger["plugins"][0]["sourcePath"] = "upstream/plugin"
        write_json(root / "sources/plugins.json", ledger)

        self.assertEqual([], audit_repository(root))

    def test_rejects_external_denylist_match(self):
        root = self.make_fixture(marketplace_names=["private-alpha"])
        self.assertIn("denylisted public plugin: private-alpha", audit_repository(root, {"private-alpha"}))

    def test_structured_denylist_extracts_only_private_names_for_the_audit(self):
        root = self.make_fixture(marketplace_names=["alpha"])
        (root / "plugins/alpha/README.md").write_text(
            "See repository/example/beta for details.\n",
            encoding="utf-8",
        )
        denylist_path = root / "private-inventory.json"
        denylist_path.write_text(
            json.dumps(
                {
                    "privateOnlyNames": ["alpha", "beta"],
                    "publicClaudeNames": ["alpha-public"],
                    "codexOnlyNames": ["beta-codex"],
                },
                indent=2,
            ),
            encoding="utf-8",
        )

        denylist = read_denylist(denylist_path)
        errors = audit_repository(root, denylist)

        self.assertEqual({"alpha", "beta"}, denylist)
        self.assertIn("denylisted public plugin: alpha", errors)
        self.assertIn(
            "denylisted public content: plugins/alpha/README.md:1: beta",
            errors,
        )
        combined_errors = "\n".join(errors)
        self.assertNotIn("alpha-public", combined_errors)
        self.assertNotIn("beta-codex", combined_errors)
        self.assertNotIn("privateOnlyNames", combined_errors)
        self.assertNotIn("{", denylist)
        self.assertNotIn("}", denylist)
        self.assertFalse(
            any(
                field in token
                for field in ("publicClaudeNames", "codexOnlyNames")
                for token in denylist
            )
        )

    def test_structured_denylist_rejects_malformed_or_unrecognized_json(self):
        root = self.make_fixture()
        denylist_path = root / "private-inventory.json"
        cases = (
            ('{"privateOnlyNames": ["alpha",}', "invalid JSON denylist"),
            ('["alpha"]', "JSON denylist must contain an object"),
            (
                json.dumps({**structured_denylist_payload(), "unexpected": []}),
                "JSON denylist must contain exactly coordinator inventory fields",
            ),
            (
                '{"privateOnlyNames": ["alpha"], "privateOnlyNames": ["beta"]}',
                "duplicate JSON key in denylist",
            ),
            ("alpha\nbeta\n", "invalid JSON denylist"),
        )

        for raw_json, expected_error in cases:
            with self.subTest(expected=expected_error):
                denylist_path.write_text(raw_json, encoding="utf-8")
                with self.assertRaisesRegex(ValueError, expected_error):
                    read_denylist(denylist_path)

    def test_structured_denylist_accepts_utf8_bom(self):
        root = self.make_fixture()
        denylist_path = root / "private-inventory.json"
        encoded = json.dumps(structured_denylist_payload()).encode("utf-8")
        denylist_path.write_bytes(b"\xef\xbb\xbf" + encoded)

        self.assertEqual({"alpha"}, read_denylist(denylist_path))

    def test_json_denylist_fails_closed_on_decode_and_document_errors(self):
        root = self.make_fixture()
        denylist_path = root / "private-inventory.json"
        valid = json.dumps(structured_denylist_payload()).encode("utf-8")
        cases = (
            (b"\xef\xbb\xbf{", "invalid JSON denylist"),
            (b'{"privateOnlyNames": ["alpha"]', "invalid JSON denylist"),
            (valid + b" trailing", "invalid JSON denylist"),
            (b"\xffalpha", "invalid UTF-8 denylist"),
        )

        for raw_json, expected_error in cases:
            with self.subTest(expected=expected_error):
                denylist_path.write_bytes(raw_json)
                with self.assertRaisesRegex(ValueError, expected_error):
                    read_denylist(denylist_path)

    def test_structured_denylist_requires_exact_coordinator_fields(self):
        root = self.make_fixture()
        denylist_path = root / "private-inventory.json"

        for missing_field in structured_denylist_payload():
            with self.subTest(missing=missing_field):
                payload = structured_denylist_payload()
                del payload[missing_field]
                write_json(denylist_path, payload)
                with self.assertRaisesRegex(
                    ValueError,
                    "JSON denylist must contain exactly coordinator inventory fields",
                ):
                    read_denylist(denylist_path)

    def test_structured_denylist_validates_every_coordinator_name_list(self):
        root = self.make_fixture()
        denylist_path = root / "private-inventory.json"
        invalid_values = (
            ("alpha", "must be a list"),
            (["alpha", 7], "entries must be strings"),
            (["alpha", ""], "entries must be non-empty"),
            (["alpha", "   "], "entries must be non-empty"),
            (["alpha", " beta"], "entries must not have surrounding whitespace"),
            (["alpha", "beta "], "entries must not have surrounding whitespace"),
            (["alpha", "beta\u0000"], "entries must not contain control characters"),
            (["alpha", "alpha"], "entries must be unique"),
        )

        for field in structured_denylist_payload():
            for invalid_value, expected_error in invalid_values:
                with self.subTest(field=field, expected=expected_error):
                    payload = structured_denylist_payload()
                    payload[field] = invalid_value
                    write_json(denylist_path, payload)
                    with self.assertRaisesRegex(
                        ValueError,
                        f"{field} {expected_error}",
                    ):
                        read_denylist(denylist_path)

    def test_structured_denylist_accepts_canonical_name_boundaries(self):
        root = self.make_fixture()
        denylist_path = root / "private-inventory.json"
        payload = structured_denylist_payload()
        payload["privateOnlyNames"] = ["a", "a1", "a-b2"]
        write_json(denylist_path, payload)

        self.assertEqual({"a", "a1", "a-b2"}, read_denylist(denylist_path))

    def test_structured_denylist_rejects_noncanonical_names_in_every_field(self):
        root = self.make_fixture()
        denylist_path = root / "private-inventory.json"

        for field in structured_denylist_payload():
            for invalid_name in NONCANONICAL_DENYLIST_NAMES:
                with self.subTest(field=field, value=invalid_name):
                    payload = structured_denylist_payload()
                    payload[field] = [invalid_name]
                    write_json(denylist_path, payload)
                    with self.assertRaisesRegex(
                        ValueError,
                        f"{field} entries must use canonical lower-kebab names",
                    ):
                        read_denylist(denylist_path)

    def test_structured_denylist_rejects_names_shared_between_coordinator_sets(self):
        root = self.make_fixture()
        denylist_path = root / "private-inventory.json"
        field_pairs = (
            ("privateOnlyNames", "publicClaudeNames"),
            ("privateOnlyNames", "codexOnlyNames"),
            ("publicClaudeNames", "codexOnlyNames"),
        )

        for first, second in field_pairs:
            with self.subTest(first=first, second=second):
                payload = structured_denylist_payload()
                payload[first] = ["alpha"]
                payload[second] = ["alpha"]
                write_json(denylist_path, payload)
                with self.assertRaisesRegex(
                    ValueError,
                    "JSON denylist coordinator name sets must not overlap",
                ):
                    read_denylist(denylist_path)

    def test_legacy_text_denylist_remains_supported(self):
        root = self.make_fixture()
        denylist_path = root / "denylist.txt"
        denylist_path.write_text(
            " beta \n\nalpha\nalpha\na\na1\na-b2\n",
            encoding="utf-8",
        )

        self.assertEqual(
            {"alpha", "beta", "a", "a1", "a-b2"},
            read_denylist(denylist_path),
        )

    def test_legacy_text_denylist_rejects_noncanonical_and_ambiguous_lines(self):
        root = self.make_fixture()
        denylist_path = root / "denylist.txt"
        cases = (
            "\ufeff{\"privateOnlyNames\": [\"alpha\"]",
            '"alpha',
            'privateOnlyNames: ["alpha"]',
            "alpha beta\n",
            "alpha\u0000\n",
        ) + NONCANONICAL_DENYLIST_NAMES

        for content in cases:
            with self.subTest(content=content.encode("unicode_escape")):
                denylist_path.write_text(content, encoding="utf-8")
                with self.assertRaises(ValueError):
                    read_denylist(denylist_path)

    def test_cli_reports_invalid_structured_denylist_without_values_or_traceback(self):
        root = self.make_fixture()
        denylist_path = root / "private-inventory.json"
        payload = structured_denylist_payload()
        payload["privateOnlyNames"] = ["alpha", "alpha"]
        write_json(denylist_path, payload)

        result = subprocess.run(
            [
                sys.executable,
                "scripts/audit_codex_compat.py",
                "--root",
                str(root),
                "--denylist",
                str(denylist_path),
            ],
            capture_output=True,
            text=True,
            check=False,
        )

        self.assertEqual(1, result.returncode)
        self.assertEqual("", result.stdout)
        self.assertIn("privateOnlyNames entries must be unique", result.stderr)
        self.assertNotIn("alpha", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_accepts_official_non_developer_category(self):
        root = self.make_fixture(marketplace_category="Productivity")
        self.assertEqual([], audit_repository(root))

    def test_rejects_invalid_marketplace_category(self):
        root = self.make_fixture(marketplace_category="Utilities")
        self.assertIn("invalid category for alpha: Utilities", audit_repository(root))

    def test_rejects_marketplace_manifest_category_mismatch(self):
        root = self.make_fixture(
            marketplace_category="Productivity",
            manifest_category="Developer Tools",
        )
        self.assertIn(
            "category mismatch for alpha: marketplace=Productivity manifest=Developer Tools",
            audit_repository(root),
        )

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

    def test_preserves_che_axiom_systems_domain_corpus(self):
        domain_files = [
            path
            for path in (REPOSITORY_ROOT / "plugins/che-axiom-systems/domains").rglob("*")
            if path.is_file()
        ]
        self.assertTrue(domain_files, "protected che-axiom-systems domain corpus is missing")

    def test_preserves_che_ical_ignore_file(self):
        self.assertTrue(
            (REPOSITORY_ROOT / "plugins/che-ical-mcp/references/.gitignore").is_file(),
            "protected che-ical-mcp ignore file is missing",
        )

    def test_preserves_parallel_ai_agents_codex_skill(self):
        self.assertTrue(
            (
                REPOSITORY_ROOT
                / "plugins/parallel-ai-agents/skills/ensemble-code-review/SKILL.md"
            ).is_file(),
            "protected parallel-ai-agents Codex skill is missing",
        )

    def test_missing_public_plugins_have_usable_source_payloads(self):
        missing_directories = []
        missing_payloads = []

        for name in EXPECTED_MISSING_PAYLOAD_NAMES:
            plugin_root = REPOSITORY_ROOT / "plugins" / name
            if not plugin_root.is_dir():
                missing_directories.append(name)
                continue

            payload_files = [
                path
                for path in plugin_root.rglob("*")
                if path.is_file()
                and (
                    path.name.casefold().startswith("readme")
                    or bool(PAYLOAD_DIRECTORY_NAMES.intersection(path.relative_to(plugin_root).parts))
                )
            ]
            if not payload_files:
                missing_payloads.append(name)

        self.assertEqual([], missing_directories, f"missing plugin directories: {missing_directories}")
        self.assertEqual([], missing_payloads, f"plugins without usable payloads: {missing_payloads}")

    def test_public_marketplace_and_manifests_match_exact_contract(self):
        source_ledger = load_contract_json(REPOSITORY_ROOT / "sources/plugins.json")
        source_entries = {entry["name"]: entry for entry in source_ledger["plugins"]}
        marketplace = load_contract_json(
            REPOSITORY_ROOT / ".agents/plugins/marketplace.json"
        )

        self.assertEqual(["name", "interface", "plugins"], list(marketplace))
        self.assertEqual("psychquant-codex-plugins", marketplace["name"])
        self.assertEqual(
            {"displayName": "PsychQuant Codex Plugins"},
            marketplace["interface"],
        )
        entries = marketplace["plugins"]
        self.assertIsInstance(entries, list)
        self.assertEqual(64, len(entries))
        names = [entry["name"] for entry in entries]
        self.assertEqual(64, len(set(names)))
        self.assertEqual(list(EXPECTED_MARKETPLACE_NAMES), names)

        prompt_sets: list[tuple[str, ...]] = []
        declared_skill_count = 0
        declared_mcp_count = 0
        mcp_file_count = 0
        declared_app_count = 0
        app_file_count = 0

        for entry in entries:
            name = entry["name"]
            with self.subTest(plugin=name):
                self.assertEqual(["name", "source", "policy", "category"], list(entry))
                self.assertEqual(
                    {"source": "local", "path": f"./plugins/{name}"},
                    entry["source"],
                )
                self.assertEqual(
                    {"installation": "AVAILABLE", "authentication": "ON_INSTALL"},
                    entry["policy"],
                )
                self.assertIn(entry["category"], OFFICIAL_MARKETPLACE_CATEGORIES)

                plugin_root = REPOSITORY_ROOT / "plugins" / name
                manifest_path = plugin_root / ".codex-plugin/plugin.json"
                self.assertTrue(manifest_path.is_file(), f"missing manifest: {name}")
                manifest = load_contract_json(manifest_path)
                self.assertEqual(
                    [key for key in MANIFEST_KEY_ORDER if key in manifest],
                    list(manifest),
                )
                self.assertNotIn("hooks", manifest)
                self.assertNotIn("dependencies", manifest)
                self.assertEqual(name, manifest["name"])

                if name in source_entries:
                    source = source_entries[name]
                    self.assertEqual(source["sourceVersion"], manifest["version"])
                    self.assertEqual(source["license"], manifest["license"])
                    self.assertEqual(
                        EXPECTED_PUBLIC_AUTHOR_NAMES[name],
                        manifest["author"]["name"],
                    )
                else:
                    self.assertEqual(EXPECTED_CODEX_ONLY_VERSIONS[name], manifest["version"])

                self.assertIsInstance(manifest["description"], str)
                self.assertTrue(manifest["description"].strip())
                self.assertIsInstance(manifest["author"], dict)
                self.assertTrue(manifest["author"]["name"].strip())

                interface = manifest["interface"]
                self.assertEqual(
                    [key for key in INTERFACE_KEY_ORDER if key in interface],
                    list(interface),
                )
                self.assertEqual(set(INTERFACE_KEY_ORDER), set(interface))
                for field in (
                    "displayName",
                    "shortDescription",
                    "longDescription",
                    "developerName",
                    "category",
                ):
                    self.assertIsInstance(interface[field], str)
                    self.assertTrue(interface[field].strip())
                self.assertEqual(entry["category"], interface["category"])
                self.assertIsInstance(interface["capabilities"], list)
                self.assertTrue(interface["capabilities"])
                self.assertTrue(
                    all(
                        isinstance(capability, str) and capability.strip()
                        for capability in interface["capabilities"]
                    )
                )

                prompts = interface["defaultPrompt"]
                self.assertIsInstance(prompts, list)
                self.assertGreaterEqual(len(prompts), 1)
                self.assertLessEqual(len(prompts), 3)
                self.assertTrue(
                    all(
                        isinstance(prompt, str)
                        and prompt.strip()
                        and len(prompt) <= 128
                        and "claude" not in prompt.casefold()
                        for prompt in prompts
                    )
                )
                prompt_sets.append(tuple(prompts))

                skill_files = sorted(plugin_root.glob("skills/*/SKILL.md"))
                if skill_files:
                    self.assertEqual("./skills/", manifest.get("skills"))
                    declared_skill_count += len(skill_files)
                else:
                    self.assertNotIn("skills", manifest)

                mcp_path = plugin_root / ".mcp.json"
                if mcp_path.is_file():
                    mcp_file_count += 1
                    mcp_payload = load_contract_json(mcp_path)
                    mcp_servers = mcp_payload.get("mcpServers")
                    self.assertIsInstance(mcp_servers, dict)
                    if mcp_servers:
                        self.assertEqual("./.mcp.json", manifest.get("mcpServers"))
                        declared_mcp_count += 1
                    else:
                        self.assertNotIn("mcpServers", manifest)
                else:
                    self.assertNotIn("mcpServers", manifest)

                app_path = plugin_root / ".app.json"
                if app_path.is_file():
                    app_file_count += 1
                    app_payload = load_contract_json(app_path)
                    apps = app_payload.get("apps")
                    self.assertIsInstance(apps, dict)
                    if apps:
                        self.assertEqual("./.app.json", manifest.get("apps"))
                        declared_app_count += 1
                    else:
                        self.assertNotIn("apps", manifest)
                else:
                    self.assertNotIn("apps", manifest)

                for field in ("skills", "mcpServers", "apps"):
                    if field not in manifest:
                        continue
                    raw_path = manifest[field]
                    self.assertIsInstance(raw_path, str)
                    self.assertTrue(raw_path.startswith("./"))
                    self.assertNotIn("..", Path(raw_path).parts)
                    self.assertTrue((plugin_root / raw_path).exists())

        self.assertEqual(64, len(set(prompt_sets)))
        self.assertEqual(238, declared_skill_count)
        all_skill_files = [
            path
            for path in (REPOSITORY_ROOT / "plugins").rglob("SKILL.md")
            if "skills" in path.parts
        ]
        self.assertEqual(239, len(all_skill_files))
        self.assertEqual(25, mcp_file_count)
        self.assertEqual(22, declared_mcp_count)
        self.assertEqual(0, app_file_count)
        self.assertEqual(0, declared_app_count)

    def test_validator_discovered_legacy_skills_are_canonical_and_safe(self):
        legacy_paths = (
            REPOSITORY_ROOT
            / "plugins/che-bot-toolkit/skills/inbox-pipeline/inbox-pipeline.md",
            REPOSITORY_ROOT
            / "plugins/che-things-mcp/skills/task-management/task-management.md",
        )
        self.assertTrue(all(not path.exists() for path in legacy_paths))

        inbox_path = (
            REPOSITORY_ROOT
            / "plugins/che-bot-toolkit/skills/inbox-pipeline/SKILL.md"
        )
        task_path = (
            REPOSITORY_ROOT
            / "plugins/che-things-mcp/skills/task-management/SKILL.md"
        )
        for path, expected_name in (
            (inbox_path, "inbox-pipeline"),
            (task_path, "task-management"),
        ):
            with self.subTest(skill=expected_name):
                metadata, body = parse_skill(path)
                self.assertEqual({"name", "description"}, set(metadata))
                self.assertEqual(expected_name, metadata["name"])
                self.assertTrue(metadata["description"])
                self.assertTrue(body)
                for token in (
                    "allowed-tools:",
                    "tools:",
                    "mcp__",
                    "AskUserQuestion",
                    "TaskCreate",
                    "TaskUpdate",
                ):
                    self.assertNotIn(token, path.read_text(encoding="utf-8"))

        inbox_text = inbox_path.read_text(encoding="utf-8")
        for sensitive_value in (
            "5042817596",
            "8555072302",
            "7039911891",
            "7712962679",
            "kiki830621/martingale",
            '"Hardy"',
            '"Che"',
        ):
            self.assertNotIn(sensitive_value, inbox_text)
        for placeholder in (
            "<telegram-group-id>",
            "<github-owner>/<repository>",
            "<telegram-user-id>",
        ):
            self.assertIn(placeholder, inbox_text)
        for safety_rule in (
            "Direct-request mutation gate",
            "Do not infer permission",
            "每 30 秒",
            "最多等 15 分鐘",
            "所有人",
            "共識",
        ):
            self.assertIn(safety_rule, inbox_text)

        task_text = task_path.read_text(encoding="utf-8")
        for preserved_behavior in (
            "get_today",
            "add_todo",
            "create_todos_batch",
            "project",
            "due_date",
            "Mutation safety gate",
            "Do not infer permission",
        ):
            self.assertIn(preserved_behavior, task_text)

    def test_public_source_ledger_matches_exact_contract(self):
        ledger = load_contract_json(REPOSITORY_ROOT / "sources/plugins.json")

        self.assertEqual({"schemaVersion", "codexOnlyNames", "plugins"}, set(ledger))
        self.assertIs(type(ledger["schemaVersion"]), int)
        self.assertEqual(1, ledger["schemaVersion"])
        self.assertIsInstance(ledger["codexOnlyNames"], list)
        self.assertEqual(6, len(ledger["codexOnlyNames"]))
        self.assertTrue(all(isinstance(name, str) for name in ledger["codexOnlyNames"]))
        self.assertEqual(len(ledger["codexOnlyNames"]), len(set(ledger["codexOnlyNames"])))
        self.assertEqual(sorted(ledger["codexOnlyNames"]), ledger["codexOnlyNames"])
        self.assertEqual(list(EXPECTED_CODEX_ONLY_NAMES), ledger["codexOnlyNames"])

        self.assertIsInstance(ledger["plugins"], list)
        self.assertEqual(58, len(ledger["plugins"]))
        names = [entry["name"] for entry in ledger["plugins"]]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(sorted(names), names)
        self.assertEqual(list(EXPECTED_PUBLIC_SOURCE_NAMES), names)

        for entry in ledger["plugins"]:
            with self.subTest(source=entry["name"]):
                self.assertIsInstance(entry, dict)
                self.assertEqual(SOURCE_FIELDS, set(entry))
                for field in SOURCE_PROJECTION_FIELDS:
                    self.assertIsInstance(entry[field], str)
                    self.assertNotEqual("", entry[field])
                self.assertRegex(entry["sourceRef"], r"\A[0-9a-f]{40}\Z")
                self.assertEqual("public", entry["visibility"])
                self.assertEqual("overlay", entry["syncMode"])

        actual_projection = tuple(
            tuple(entry[field] for field in SOURCE_PROJECTION_FIELDS)
            for entry in ledger["plugins"]
        )
        self.assertEqual(EXPECTED_SOURCE_PROJECTION, actual_projection)

    def test_public_component_ledger_matches_exact_contract(self):
        ledger = load_contract_json(REPOSITORY_ROOT / "sources/components.json")

        self.assertEqual({"schemaVersion", "plugins"}, set(ledger))
        self.assertIs(type(ledger["schemaVersion"]), int)
        self.assertEqual(1, ledger["schemaVersion"])
        self.assertIsInstance(ledger["plugins"], list)
        self.assertEqual(58, len(ledger["plugins"]))
        names = [entry["name"] for entry in ledger["plugins"]]
        self.assertEqual(len(names), len(set(names)))
        self.assertEqual(sorted(names), names)
        self.assertEqual(list(EXPECTED_PUBLIC_SOURCE_NAMES), names)

        for entry in ledger["plugins"]:
            with self.subTest(component=entry["name"]):
                self.assertIsInstance(entry, dict)
                self.assertEqual(COMPONENT_FIELDS, set(entry))
                self.assertIsInstance(entry["name"], str)

                for field in ("skills", "mcpServers"):
                    values = entry[field]
                    self.assertIsInstance(values, list)
                    self.assertTrue(all(isinstance(value, str) for value in values))
                    self.assertEqual(len(values), len(set(values)))
                    self.assertEqual(sorted(values), values)

                for field in ("commands", "agents", "hooks"):
                    mapping = entry[field]
                    self.assertIsInstance(mapping, dict)
                    self.assertTrue(all(isinstance(key, str) for key in mapping))
                    self.assertTrue(all(isinstance(target, str) for target in mapping.values()))
                    self.assertEqual(sorted(mapping), list(mapping))

                for target in entry["commands"].values():
                    self.assertTrue(target.startswith("skill:"), target)
                for target in entry["agents"].values():
                    self.assertTrue(target.startswith("skill:"), target)
                for target in entry["hooks"].values():
                    self.assertFalse(target.startswith("agent:"), target)
                    self.assertTrue(target.startswith(HOOK_TARGET_PREFIXES), target)

        actual_tokens = {
            entry["name"]: flatten_component_tokens(entry)
            for entry in ledger["plugins"]
        }
        self.assertEqual(EXPECTED_COMPONENT_TOKENS, actual_tokens)

    def test_every_public_component_mapping_resolves_to_a_real_target(self):
        ledger = load_contract_json(REPOSITORY_ROOT / "sources/components.json")
        self.assertEqual([], component_target_errors(REPOSITORY_ROOT, ledger))

    def test_component_target_check_rejects_missing_or_cross_plugin_skill(self):
        root = Path(self.temp.name)
        ledger = {
            "schemaVersion": 1,
            "plugins": [
                {
                    "name": "alpha",
                    "skills": ["shared"],
                    "commands": {},
                    "agents": {},
                    "hooks": {},
                    "mcpServers": [],
                }
            ],
        }
        skill = root / "plugins/beta/skills/shared/SKILL.md"
        skill.parent.mkdir(parents=True)
        skill.write_text(
            "---\nname: shared\ndescription: Use when testing shared behavior.\n---\n\n# Shared\n",
            encoding="utf-8",
        )

        self.assertIn("alpha missing skill target: shared", component_target_errors(root, ledger))

    def test_component_target_check_rejects_bad_documented_anchor(self):
        root = Path(self.temp.name)
        ledger = {
            "schemaVersion": 1,
            "plugins": [
                {
                    "name": "alpha",
                    "skills": [],
                    "commands": {},
                    "agents": {},
                    "hooks": {"SessionStart": "documented:README.md#missing-anchor"},
                    "mcpServers": [],
                }
            ],
        }
        readme = root / "plugins/alpha/README.md"
        readme.parent.mkdir(parents=True)
        readme.write_text("# Alpha\n\n## Actual anchor\n", encoding="utf-8")

        self.assertIn(
            "alpha missing documented anchor: README.md#missing-anchor",
            component_target_errors(root, ledger),
        )

    def test_component_target_check_rejects_nested_and_duplicate_skills(self):
        root = Path(self.temp.name)
        ledger = {
            "schemaVersion": 1,
            "plugins": [
                {
                    "name": "alpha",
                    "skills": ["shared"],
                    "commands": {},
                    "agents": {},
                    "hooks": {},
                    "mcpServers": [],
                }
            ],
        }
        for relative in ("shared/SKILL.md", "wrapper/shared-copy/SKILL.md"):
            skill = root / "plugins/alpha/skills" / relative
            skill.parent.mkdir(parents=True)
            skill.write_text(
                "---\nname: shared\ndescription: Use when testing shared behavior.\n---\n\n# Shared\n",
                encoding="utf-8",
            )

        errors = component_target_errors(root, ledger)
        self.assertTrue(any("alpha nested skill:" in error for error in errors), errors)
        self.assertTrue(any("alpha duplicate skill shared:" in error for error in errors), errors)

    def test_all_44_component_adapters_use_codex_interfaces(self):
        ledger = load_contract_json(REPOSITORY_ROOT / "sources/components.json")
        adapters = component_adapter_paths(REPOSITORY_ROOT, ledger)
        self.assertEqual(44, len(adapters))
        self.assertEqual(44, len(set(adapters)))

        violations: list[str] = []
        for path in adapters:
            text = path.read_text(encoding="utf-8")
            for token in CLAUDE_ONLY_ADAPTER_TOKENS:
                if token in text:
                    violations.append(f"{path.relative_to(REPOSITORY_ROOT)}: {token}")
        self.assertEqual([], violations)

    def test_base_disable_model_invocation_skills_require_a_direct_user_request(self):
        self.assertEqual(18, len(DIRECT_REQUEST_ONLY_SKILLS))
        violations: list[str] = []
        for relative in DIRECT_REQUEST_ONLY_SKILLS:
            metadata, body = parse_skill(REPOSITORY_ROOT / relative)
            description = str(metadata.get("description", ""))
            if not description.lower().startswith("use only when the user explicitly asks"):
                violations.append(f"{relative}: description")
            if "Direct-request-only gate" not in body:
                violations.append(f"{relative}: body gate")
            if "Do not infer permission" not in body:
                violations.append(f"{relative}: autonomous invocation")
        self.assertEqual([], violations)

    def test_mcp_config_generator_skills_emit_canonical_codex_schema(self):
        violations: list[str] = []
        for relative in MCP_CONFIG_GENERATOR_SKILLS:
            _, body = parse_skill(REPOSITORY_ROOT / relative)
            if re.search(r'"command"\s*:\s*"\$PLUGIN_ROOT/bin/', body):
                violations.append(f"{relative}: absolute plugin-root command")

            examples = re.findall(
                r'cat > "\$PLUGIN_DIR/\.mcp\.json" << \'EOF\'\n(\{.*?\})\nEOF',
                body,
                flags=re.DOTALL,
            )
            examples.extend(
                block
                for block in re.findall(r"```json\s*\n(.*?)\n```", body, flags=re.DOTALL)
                if '"type": "stdio"' in block
            )
            if not examples:
                violations.append(f"{relative}: no generated MCP config example")

            for index, example in enumerate(examples, start=1):
                try:
                    config = json.loads(example)
                except json.JSONDecodeError as error:
                    violations.append(f"{relative}: example {index} invalid JSON: {error}")
                    continue
                if set(config) != {"mcpServers"} or not isinstance(config["mcpServers"], dict):
                    violations.append(f"{relative}: example {index} top-level schema")
                    continue
                for server_name, server in config["mcpServers"].items():
                    if not isinstance(server, dict):
                        violations.append(f"{relative}: example {index} server {server_name} is not an object")
                        continue
                    command = server.get("command")
                    if not isinstance(command, str) or not command.startswith("./bin/"):
                        violations.append(f"{relative}: example {index} server {server_name} command")
                    if not isinstance(server.get("args"), list):
                        violations.append(f"{relative}: example {index} server {server_name} args")
                    if server.get("cwd") != ".":
                        violations.append(f"{relative}: example {index} server {server_name} cwd")
        self.assertEqual([], violations)

    def test_plugin_health_skills_read_mcp_servers_and_allow_an_empty_map(self):
        violations: list[str] = []
        for relative in MCP_CONFIG_HEALTH_SKILLS:
            _, body = parse_skill(REPOSITORY_ROOT / relative)
            if "if set(d) != {'mcpServers'}" not in body:
                violations.append(f"{relative}: does not reject a non-canonical top level")
            if "d.get('mcpServers', {})" not in body:
                violations.append(f"{relative}: does not select mcpServers")
            if "for name, cfg in d.items()" in body:
                violations.append(f"{relative}: iterates top level")
            if "if not servers:" not in body:
                violations.append(f"{relative}: no empty-map handling")
        self.assertEqual([], violations)

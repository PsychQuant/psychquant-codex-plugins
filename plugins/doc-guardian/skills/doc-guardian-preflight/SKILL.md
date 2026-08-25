---
name: doc-guardian-preflight
description: "Run doc-guardian's documentation, CLAUDE.md, and wiki integrity gates manually. Use when a commit has just completed and before declaring a coding task complete when Codex cannot receive PostToolUse or Stop hooks."
---

# Doc Guardian Preflight

Codex does not run the source PostToolUse or Stop hooks automatically. Run the equivalent checks from the repository root and treat any emitted block decision as unfinished work.

## After a commit

Run the architectural-document reminder with the hook's expected event payload:

```bash
printf '%s\n' '{"tool_name":"Bash","tool_input":{"command":"git commit"}}' |
  CLAUDE_PROJECT_DIR="$PWD" "$PLUGIN_ROOT/hooks/claude-md-reminder.sh"
```

This preserves the configured threshold and path patterns. If the commit changed enough architecture or configuration files but did not update `CLAUDE.md`, inspect the reported files and update the document or record why no update is needed.

## Before completion

Run both Stop-equivalent checks:

```bash
printf '%s\n' '{"stop_hook_active":false}' |
  CLAUDE_PROJECT_DIR="$PWD" "$PLUGIN_ROOT/hooks/doc-update-guard.sh"

printf '%s\n' '{"stop_hook_active":false}' |
  CLAUDE_PROJECT_DIR="$PWD" "$PLUGIN_ROOT/hooks/sync-wiki-check.sh"
```

The first gate detects a significant HEAD code change without documentation. The second detects changelog work that has not been synchronized to an enabled GitHub Wiki. Honor project and machine configuration, skip rules, the one-touch disabled flag, root-commit handling, and the hooks' fail-open behavior exactly. Never claim these checks happened unless their commands actually ran.

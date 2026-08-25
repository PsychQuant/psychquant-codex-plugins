---
name: idd-preflight
description: "Load and enforce IDD commit issue-reference discipline before commits, pull-request text, or issue closure. Use at the start of issue-driven work and again before writing any GitHub-visible commit or PR message."
---

# IDD Preflight

Codex does not receive the source SessionStart injection automatically. Read `$PLUGIN_ROOT/rules/commit-issue-reference.md` before issue-driven work and enforce its complete current wording.

At minimum, preserve these gates:

1. Put an issue reference at the end of a commit subject as `(#N)`, or use `Refs #N` in the body.
2. Never place any form of close, fix, or resolve next to `#<number>`, including a conventional-commit `fix:` prefix. GitHub's parser is server-side and ignores surrounding negation, quoting, bold, or italics.
3. When documenting a dangerous auto-close pattern as an example, use a code fence with the literal letter `N`, or link to the example without repeating a live keyword-number pair.
4. Close an issue only through the `idd-close` skill so its checklist and closing-summary gates run. Use its retroactive mode for an issue already closed by mistake.
5. If the work has no issue, do not invent an issue number or imply that one exists.

Apply this check to commit subjects, commit bodies, pull-request bodies, comments, and generated examples before they leave the local repository. The source hook at `$PLUGIN_ROOT/hooks/session-start-commit-rule.sh` is a short reminder only; the rule file above is canonical.

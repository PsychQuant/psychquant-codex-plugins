---
name: archive-first-preflight
description: "Manually enforce archive-first deletion and write protections before filesystem changes. Use before deleting, overwriting, moving, or editing any path that may be inside an archive/ or archived/ directory."
---

# Archive-First Preflight

Codex does not run the source PreToolUse hook automatically. Apply this gate manually before every filesystem mutation.

1. Check whether `~/.cache/archive-first/disabled` exists. If it does, protection has been explicitly disabled; state that fact before proceeding.
2. Resolve the exact target paths without following an unresolved variable, glob, or command substitution.
3. Treat path segments matching `archive/` or `archived/` as protected. Require the trailing slash so names such as `git archive` and `archive.tar` do not become false positives.
4. While protection is enabled, refuse:
   - `rm`, `rmdir`, or `unlink` operations targeting a protected directory;
   - writes, edits, replacements, or moves that mutate files inside a protected directory.
5. Tell the user to use the `archived-unlock` skill when they intentionally need temporary access. After the approved operation, use `archived-lock` to restore immutable protection.

Do not weaken the gate because a destructive command is embedded in a longer shell expression. Inspect each `;`, `&&`, or `||` segment separately. Prefer the `archive-files` skill to create a timestamped regression baseline before risky restructuring.

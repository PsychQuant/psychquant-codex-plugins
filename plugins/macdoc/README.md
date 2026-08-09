# macdoc

## Codex hook limitations

Codex does **not** run this plugin's `SessionStart` hook automatically. Before first CLI use or after a plugin update on Apple silicon, run `"$PLUGIN_ROOT/hooks/session-start.sh"` manually. The exact replacement reference is `hooks/session-start.sh`: it is session-fail-soft but artifact-fail-closed, installs only the pinned version, uses bounded version probing, downloads over HTTPS to a temporary file, verifies the release SHA-256 and Developer ID requirement, and only then atomically replaces `$HOME/bin/macdoc`. Never bypass a checksum or code-signature failure; Intel systems remain a source-build path.

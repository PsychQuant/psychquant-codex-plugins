---
name: keychain-preflight
description: "Verify the che-keychain wrapper and pinned signed binary are available without exposing stored secrets. Use before a workflow depends on che-keychain, during setup, or when the CLI is missing or stale."
---

# Keychain Preflight

Codex does not receive the source SessionStart hook automatically. Run this preflight manually before relying on `che-keychain`.

1. Confirm `$PLUGIN_ROOT/bin/che-keychain` exists and is executable.
2. Run `"$PLUGIN_ROOT/bin/che-keychain" --version`. The wrapper is the single download authority: when needed, it installs the plugin's pinned, signed, and notarized release at `$HOME/bin/che-keychain`, then executes that cached binary.
3. Confirm `$HOME/bin/che-keychain` is executable and report its version. If the wrapper fails or the binary remains absent, stop the dependent workflow and report a network or release-installation failure.
4. Never print, copy, or inspect credential values as part of this check. Verify availability and version only.

The source implementation is `$PLUGIN_ROOT/hooks/session-start.sh`; retain it as the behavioral reference, but do not claim it runs automatically in Codex.

---
name: safari-preflight
description: "Verify the safari-browser CLI is installed before Safari automation. Use at the start of any safari-browser workflow, during setup, or when the executable cannot be found."
---

# Safari Preflight

Codex does not run the source SessionStart hook automatically. Before Safari automation, run:

```bash
"$PLUGIN_ROOT/hooks/check-cli.sh"
```

The check is read-only. It succeeds when `$HOME/bin/safari-browser` is executable and otherwise prints the canonical build or clone instructions. If the binary is absent, stop the dependent browser workflow and present those instructions; do not clone, build, install, or change Accessibility permissions without the user's authorization.

After installation, verify `$HOME/bin/safari-browser` is executable before continuing. Do not claim that the SessionStart check ran automatically.

---
name: harness-preflight
description: "Check whether a pushed MCP project still needs deployment or registry publication. Use when git push has completed in a project containing mcpb/ and a Swift, Python, or Node package definition."
---

# Harness Preflight

Codex does not run the source PostToolUse hook automatically. After a successful `git push`, run:

```bash
bash "$PLUGIN_ROOT/hooks/post-push-deploy-reminder.sh" "git push"
```

The reference script intentionally stays silent unless all conditions hold:

- the completed command was a `git push`;
- the current directory contains `mcpb/`;
- the project contains `Package.swift`, `pyproject.toml`, or `package.json`.

If it prints a deployment reminder, determine whether server functionality changed. When it did, use the `mcp-deploy` skill to build, package, release, and update the plugin; use `mcp-publish` when the MCP Registry or Glama publication also needs refresh. A reminder is not permission to publish externally: preserve the deployment skill's confirmation and release gates.

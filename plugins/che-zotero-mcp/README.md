# che-zotero-mcp

## Codex hook limitations

Codex does **not** run this plugin's `SessionStart` hook automatically. Before first use, academic lookup, or version diagnosis, run `"$PLUGIN_ROOT/hooks/check-zotero.sh"` manually. The exact replacement reference is `hooks/check-zotero.sh`; it checks the supported binary locations, reports updates, and verifies only the existence of the `ZOTERO_API_KEY` Keychain item. Never print or request the API key in chat. If setup is required, use an approved secure Keychain workflow before using the `search`, `cite`, `recent`, or `add-doi` skills.

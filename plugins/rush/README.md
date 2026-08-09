# rush

[![Marketplace](https://img.shields.io/badge/marketplace-rush-blue)](https://github.com/PsychQuant/rush) [![Source](https://img.shields.io/badge/source-PsychQuant%2Frush-blue)](https://github.com/PsychQuant/rush)

Claude Code plugin wrapping the `rush` Swift MCP server.
27 tools querying Taiwan's [TDX 運輸資料流通服務](https://tdx.transportdata.tw/) across **Rail / Bus / Bike / Air / Traffic / Parking**.

## Install

```
/plugin marketplace add PsychQuant/rush
/plugin install rush@rush
```

The wrapper auto-downloads the signed + notarized `Rush` binary from the corresponding GitHub Release on first MCP spawn (atomic swap, sha256-verifiable).

## Setup (one-time, ~3 min)

1. Register a free TDX account: <https://tdx.transportdata.tw/register>
2. From the TDX 會員中心 → API 金鑰, create an API key (you get `client_id` + `client_secret`)
3. Seed the macOS keychain:

```
/rush:setup-tdx
```

The skill opens a **real Terminal window** running `Rush --setup` — a subcommand of the signed binary that prompts for `client_id` / `client_secret` (the secret hidden via `getpass`), writes them to keychain service `che-transport-tdx`, and verifies with a live OAuth round-trip. The secret is typed into that separate window, so it never appears in Claude Code's transcript.

4. **Quit Claude Code fully** (Cmd+Q) and reopen so the MCP server picks up the new credentials.

## What you can ask

| Example user query | Tools that fire |
|--------------------|-----------------|
| 下一班高鐵台北到左營 | `rail_search_stations` → `rail_find_trains` |
| 台北車站附近 YouBike | `bike_stations_nearby` |
| 307 公車到站時間 | `bus_search_stops` → `bus_status_arrivals` |
| 桃園機場 BR189 班機狀態 | `air_status_flights` |
| 國道 1 號現在塞嗎 | `traffic_freeway_live` |
| 信義區停車場 | `parking_list_lots` → `parking_status` |

## Components

- **MCP server**: `rush` (auto-spawned via `.mcp.json` + wrapper)
- **Skills**: `/rush:setup-tdx`, `/rush:today-rail`, `/rush:nearby-bike`
- **Hooks**: `SessionStart` — single-line banner with binary version + TDX credential status

## Architecture

See [CLAUDE.md](./CLAUDE.md) for invariants the LLM should respect:

- Time zone Asia/Taipei
- Empty ≠ error
- City required for Bus / Parking
- NSQL parse-confirm-call discipline for ambiguous queries

## Update

Plugin shell changes (skills, wrapper, hooks):
```
/plugin-tools:plugin-update rush
```

Binary upgrade — bump `version` in `.claude-plugin/plugin.json`; wrapper detects drift via the `~/bin/.Rush.version` sidecar and re-downloads on next spawn.

## License

MIT. See [LICENSE](https://github.com/PsychQuant/rush/blob/main/LICENSE) in the binary source repo.

## Codex hook limitations

Codex does **not** run this plugin's `SessionStart` hook automatically. Before first transport query or credential troubleshooting, run `"$PLUGIN_ROOT/hooks/session-start.sh"` manually. The exact replacement reference is `hooks/session-start.sh`; it reports the installed Rush version and checks whether both TDX Keychain entries exist without printing either value. If credentials are absent, use the `setup-tdx` skill so secrets are entered in a separate secure Terminal prompt. Never ask the user to paste `client_secret` into chat.

# Codex marketplace 相容性

本 repo 是公開 Codex Plugin Marketplace。目前
`.agents/plugins/marketplace.json` 精確收錄 **64 個名稱唯一的可安裝項目**；每個項目都以
`./plugins/<name>` 指向 repo 內的 plugin，並有對應的
`.codex-plugin/plugin.json`。

## 安裝

### Codex CLI

先登錄 marketplace，再查詢及安裝所需 plugin：

```bash
codex plugin marketplace add PsychQuant/psychquant-codex-plugins
codex plugin list --marketplace psychquant-codex-plugins
codex plugin add <plugin-name>@psychquant-codex-plugins
```

安裝後請開啟新 task，讓 Codex 載入新安裝的 skills 與 MCP servers。需要機械可讀的完整清單時，使用：

```bash
codex plugin list --available --json
```

### Codex App

從左側 **Plugins** 開啟目錄，加入 `PsychQuant/psychquant-codex-plugins`，選擇 plugin
並安裝。安裝完成後開啟新 task。

## 公開來源清冊與同步政策

公開來源資訊不依賴未公開設定：

- `sources/plugins.json` 是 source ledger（來源清冊）。其中 58 個同步項目記錄公開
  `sourceRepo`、`sourcePath`、固定的 40 字元 commit `sourceRef`、`sourceVersion`、
  `visibility`、`license` 與 `syncMode`。
- 同一份清冊另列 6 個既有的 Codex-only 項目；它們不冒用外部來源 provenance。58 個公開同步項目加上
  6 個 Codex-only 項目，正好對應 marketplace 的 64 個項目。
- `sources/components.json` 記錄公開來源的 skill、command、agent、hook 與 MCP server
  如何對應到本 repo 的 Codex 相容目標。

所有公開同步項目的 `syncMode` 都是 `overlay`。維護時只從清冊指定的 pinned commit
覆疊允許的來源檔案，不使用刪除式同步，也不因上游未出現某個檔案就刪除中央版本。這可保留
Codex 專用 manifest、adapter、說明與安全檢查。若上游真的移除功能，仍須另行審閱並以明確變更處理；
`overlay` 不代表自動接受刪除。

## 執行期路徑：`$PLUGIN_ROOT`

Codex 載入已安裝 plugin 時，skill 應以 `$PLUGIN_ROOT` 取得該 plugin 的實際根目錄：

```bash
"$PLUGIN_ROOT/scripts/check.sh"
python3 "$PLUGIN_ROOT/scripts/validate.py"
```

請一律引用變數，且不要硬編 Codex cache 或 marketplace checkout 的實體路徑。這樣同一份 skill
才能在不同安裝位置與版本下運作。

`$PLUGIN_ROOT` 用於 skill 內的 shell 指令；`.mcp.json` 的 `command` 則使用 plugin-root-relative
路徑，不把字串 `$PLUGIN_ROOT` 寫進 JSON。

## MCP schema

有 MCP server 的 plugin 會在 `.codex-plugin/plugin.json` 宣告：

```json
{
  "mcpServers": "./.mcp.json"
}
```

`.mcp.json` 的頂層必須是 `mcpServers` 物件。stdio server 的基本格式如下：

```json
{
  "mcpServers": {
    "server-name": {
      "type": "stdio",
      "command": "./bin/server-wrapper.sh",
      "args": [],
      "cwd": "."
    }
  }
}
```

- `command` 使用 `./` 開頭的相對路徑；`cwd: "."` 讓它相對於 plugin 根目錄解析。
- `args` 必須是字串陣列；不需要參數時可省略或使用空陣列。
- 需要環境變數時使用該 server 物件內的 `env` 物件。
- 空的 `mcpServers` 物件合法，但 manifest 不應宣告不存在的 MCP server。

## Claude hook 的相容性限制

Codex **不會自動執行 Claude hook 的同等生命週期事件**。因此，`SessionStart`、
`PreToolUse`、`PostToolUse`、`Stop` 等 Claude hook 即使仍保留作為來源參考，也不能視為已在
Codex 自動註冊或執行。

`sources/components.json` 的 hook 對應會明確採用以下替代方式之一：

- `preflight:<skill>`：在相關工作開始前載入並執行指定 preflight skill。
- `skill:<skill>`：由對應 skill 承接原本必要的檢查。
- `documented:README.md#codex-hook-limitations`：依該 plugin README 的
  **Codex hook limitations** 段落手動執行指定檢查。

手動替代不會擴張權限。若檢查可能下載檔案、更新程式、修改系統設定、要求憑證或執行其他外部副作用，
仍須先取得使用者明確授權；通過檢查也不等於已獲准執行後續寫入。若 plugin 沒有列出 Codex 替代方式，
請把該自動 hook 視為不受支援，改採等效的人工安全檢查，或在無法安全替代時停止操作。

## 相容性摘要

| 元件 | Codex 狀態 | 說明 |
|---|---|---|
| Marketplace metadata | 支援 | `.agents/plugins/marketplace.json` 提供 64 個 local-source 項目。 |
| Skills | 支援 | 以 canonical `skills/<name>/SKILL.md` 載入。 |
| Claude commands／agents | 經 adapter 支援 | 必要行為轉為 Codex skill，不依賴 Claude-only 工具名稱。 |
| MCP servers | 支援 | manifest 指向 canonical `.mcp.json`，相對路徑由 plugin 根目錄解析。 |
| Claude hooks | 不具自動同等支援 | 使用 preflight skill、一般 skill 或 README 所載手動步驟替代。 |

## 驗證

公開 repo 以以下檢查維持 64-entry、來源與元件契約：

```bash
python3 -m unittest discover -s tests -v
python3 scripts/audit_codex_compat.py --root .
```

實際 loader 驗證會建立暫時的 Codex 設定根目錄，只在個別命令上覆寫 `CODEX_HOME`，再執行
`codex plugin marketplace add` 與 `codex plugin list --available --json`。最近一次驗證已機械比對
CLI 輸出與 `.agents/plugins/marketplace.json`：64 個名稱完全相等且沒有重複；使用者全域 Codex
設定與 marketplace 相關檔案的前後 metadata、mtime 與雜湊均未改變。

公開稽核器也可另外接受維護者保管的 denylist；denylist 不會複製或提交到本 repo。

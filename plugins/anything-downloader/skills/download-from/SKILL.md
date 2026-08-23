---
name: download-from
description: "從任何影音網址下載檔案到本機 —— 查詢下載配方語料庫，命中就照配方做，沒命中就現場探測 出方法並收錄回去。當使用者貼出影音網址並想要本地檔案時使用，觸發語句包括「幫我下載」 「這個抓得到嗎」「存一下這個影片」「download this」「這個錄影可以下載嗎」，以及只貼了 網址而語境明顯是想要檔案的情況。已收錄 zoom.us 雲端錄影、mixwiththemasters.com、 goldcast.io webinar、youtube.com 字幕；未收錄的站台一樣可用（走探測階梯）。 不繞過 DRM 或權限控制 —— 站方沒開放的內容，本 skill 明確告知拿不到。 Use when the user asks for download-from or needs this workflow's documented capabilities."
---

# download-from

## 一句話

**先查語料庫，命中就照做；沒命中或做失敗，就從最便宜的方法往上試，成功後把配方寫回去。**

## 任務追蹤（必做）

動手前用 `在目前可用的 Codex plan/task tracker 中新增項目` 建下列任務，逐步 `在目前可用的 Codex plan/task tracker 中更新對應項目`：

1. 比對語料庫，判定命中或未命中
2. 執行（照配方 或 跑探測階梯）
3. 驗證產出
4. 更新或新增記錄

下載常有**沉默的長時段**（大檔傳輸、瀏覽器等待），沒有任務狀態的話「還在跑」與「已經
死了」看起來一模一樣。站台自己的 SKILL.md 可能會再細分任務，以它的為準。

## Step 1 — 比對語料庫

```bash
python3 $PLUGIN_ROOT/../../scripts/match.py "<url>"
```

或直接掃：讀 `sites/*/*/record.yaml`，用 `match.url_patterns`（Python 正則）比對網址。

| 結果 | 下一步 |
|---|---|
| 命中一筆，`status: active` | 讀同目錄的 `SKILL.md`，照它做 → Step 3 |
| 命中一筆，`status: broken` | 跳過配方，直接 → Step 2（配方已知壞掉） |
| 命中一筆，`status: not_available` | **立即回報拿不到並停止。不要跑探測** —— 已經查過了，重試既浪費也對站方無禮 |
| 命中一筆，`status: superseded` | 轉向 `superseded_by` 指的記錄 |
| 命中多筆 | 這是 bug（`url_patterns` 寫太寬）。回報衝突，不要任選一筆 |
| 未命中 | → Step 2 |

## Step 2 — 探測階梯（由便宜到貴，不可跳級）

**每一階都比上一階貴一個數量級，而且 browser 階會留下額外的網路痕跡。**依序試：

### 階 1：`http` —— 匿名可取？

```bash
yt-dlp --no-warnings -F "<url>"
```

列得出格式就到此為止 → `auth.tier: http`。

### 階 2：`cookies` —— 帶瀏覽器 session 就行？

```bash
yt-dlp --no-warnings --cookies-from-browser safari -F "<url>"
```

過了 → `auth.tier: cookies`。

### 階 3：`browser` —— 只能讓瀏覽器自己發請求

到這一階代表授權綁在 **HttpOnly cookie** 上，或站方 edge 有簽章以外的二次檢查。
`document.cookie` 讀不到、`safari-browser cookies get` 拿不到、`--cookies-from-browser`
也匯不出來。**補 header 不會有用，缺的是 cookie。**

先找便宜的出路，再走貴的：

**3a. 頁面自己有下載按鈕嗎？**（最省事）

```bash
safari-browser open --new-tab "<url>"
safari-browser documents | grep -i "<domain>"       # 找 wN.tM
safari-browser snapshot -c --window N --tab-in-window M
```

看到 `a.download-btn` 之類的元素就直接 `safari-browser click` 它。

> 現代 SPA 的下載按鈕常常 `href=""` 且 `onclick=null` —— 網址是框架用
> `addEventListener` 綁的 handler 在執行時才組出來的。**解析 DOM 找連結會一無所獲，
> 必須用 `click` 觸發真正的 handler。**

**3b. 借 session 抓 manifest，再交給 yt-dlp**

多數影音站只有 master playlist 需要簽章，**variant 與 segment 不需要**：

```bash
MASTER=$($PLUGIN_ROOT/../../lib/fetch_via_safari.sh "<分頁URL子字串>" "$MASTER_URL")
VARIANT=$(printf '%s\n' "$MASTER" | grep -m1 '^https.*1080')
yt-dlp --hls-prefer-native -f b -o out.mp4 "$VARIANT"       # 這步不需要任何 cookie
```

只有第一步需要 Safari，後面全走標準工具鏈，快很多也穩很多。

`lib/fetch_via_safari.sh` 存在的理由是兩個坑：

- **`safari-browser js` 不 await Promise。** `fetch()` 回 Promise，直接取值會拿到
  `[object Promise]` 或空字串。腳本把結果 stash 進 `window.__sb_fetch_body` 再輪詢。
- **`safari-browser js --output` 對某些 response 寫 0 bytes。** 改用 stdout 重導向
  （`> file`）比較穩。

限制：Safari 的 `do JavaScript` 對大 response（>1MB）會截斷，適合 playlist / VTT / JSON，
**不適合抓影片二進位本體**。

### 階梯全敗

明確回報拿不到，並依 Step 4 寫一筆 `status: not_available` 的記錄。這不是失敗，是有價值
的產出 —— 下一個人不必重踩。

## Step 3 — 驗證產出（不可略過）

**下載失敗常常長得像成功。** 站方會回 HTTP 200 的錯誤頁，副檔名照樣是 `.mp4`；只檢查
「檔案存在」或「size > 0」會被騙。

依 `record.yaml` 的 `validity` 逐項檢查：

```bash
file "<下載的檔案>"                        # 須包含 validity.must_produce
stat -f%z "<下載的檔案>"                   # 須 ≥ validity.min_bytes
ffprobe -v error -show_entries format=duration \
  -of default=noprint_wrappers=1 "<檔案>"  # validity.probe 有指定時，duration 須 > 0
```

再對照 `artifacts`：非 `optional` 的產出缺一即為失敗。

**`validity` 掛掉 ≠ 下載失敗。** 兩者要分開報：

| 症狀 | 判定 | 動作 |
|---|---|---|
| 網路中斷、逾時、磁碟滿 | 下載失敗 | 重試即可，**不要動配方** |
| 檔案抓到了但驗不過 | **配方失效** | 回 Step 2 重新探測，並更新記錄 |

混報的代價：把一次網路問題當成配方失效，會無謂地重寫一筆本來好好的記錄。

## Step 4 — 寫回記錄

| 情境 | 動作 |
|---|---|
| 命中且驗證通過 | 更新 `snapshot.last_verified_at` 為今天，`verified_by: download` |
| 命中但配方失效且已修好 | 更新配方內容 + `last_verified_at`；`status` 改回 `active` |
| 命中但修不好 | `status: broken` + `access.checked` |
| 未命中且探測成功 | 新增記錄 → 交給 `add-download-recipe` |
| 未命中且探測全敗 | 新增 `status: not_available` 記錄 → 交給 `add-download-recipe` |

改完跑 `python3 scripts/validate.py`，然後提議開 PR（這是公開語料庫，你的修正對別人有用）。

**語料庫在正常使用中自我驗證** —— 每次成功下載就是一次 verify。這是這個領域比一般文件
語料庫好拿的位置，別浪費：驗證通過卻不回寫 `last_verified_at`，等於白跑一次驗證。

## 誠實邊界

只處理**使用者本來就有權存取**的內容。遇到下列情況一律明講拿不到，不提供繞過方式：

- 站方用 DRM（Widevine / FairPlay 等）
- 內容在付費牆後而使用者沒有訂閱
- 擁有者未開放下載（例如 Zoom 錄影頁沒有下載按鈕）—— 從 MSE buffer 挖是繞過權限控制

這些以 `status: not_available` 入庫，讓下一個人省下重試的工夫。

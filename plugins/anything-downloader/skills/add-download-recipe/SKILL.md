---
name: add-download-recipe
description: "把一個新站台收進下載配方語料庫，或在既有記錄失效後重寫它。當某個網址還沒有配方、 或 download-from 回報配方失效需要更新時使用。觸發語句：「把這站收錄進來」「加一筆 下載配方」「這個站還沒有記錄」「配方壞了要更新」「add download recipe」。 產出是 sites/[domain]/[variant]/ 底下的 record.yaml + SKILL.md，附完整 provenance。 Use when the user asks for add-download-recipe or needs this workflow's documented capabilities."
---

# add-download-recipe

把一站收進語料庫。**這個 skill 的產出會被別人當成權威來用**，所以寧可標「查過，拿不到」
也不要憑印象填。

## 任務追蹤（必做）

`在目前可用的 Codex plan/task tracker 中新增項目` 建：探測授權層 → 定 validity 斷言 → 寫 record.yaml → 寫 SKILL.md →
跑 validate → 開 PR。探測階段常常要試好幾輪，沒有任務狀態會忘記自己試到哪一階。

## Step 1 — 先確認收錄資格

> 這份語料庫記錄的是**如何行使你本來就有的存取權**，不是如何取得你沒有的權限。

| 收 | 不收 |
|---|---|
| 自己的會議錄影、已訂閱內容、公開 webinar | 繞過 DRM（Widevine / FairPlay 等） |
| 站方自己提供下載功能的 | 繞過付費牆或權限控制 |
| 借使用者已登入的 session | 大量或自動化抓取；共享帳號憑證 |

**不合資格的站台仍然要入庫**，用 `status: not_available`（見 Step 5）。這不是敷衍 ——
「查過，站方不開放」與「還沒查」若無法區分，後人會重複去查一次不存在的東西。

## Step 2 — 跑探測階梯，記錄結果

依 `download-from` 的 Step 2 由便宜到貴試。**把每一階的失敗樣態記下來**，那是
`auth.failure_mode` 的內容，價值在於讓後人一眼認出而不必重新診斷。

判讀重點：

- **看 403 頁面是誰發的。** 錯誤訊息拼字奇怪（例如 Zoom 把 Forbidden 拼成
  `Forbbiden`）通常是站方自家 edge，代表請求連 CDN 都沒到 —— 缺的是 cookie 不是
  header，補 Referer / UA 是浪費時間。
- **HTTP 200 不等於成功。** bot 挑戰頁與錯誤頁都會回 200。看實際內容與大小。
- **多個不同 URL 回相同大小或 hash** 是決定性證據：全部是同一個挑戰頁。

## Step 3 — 定 `validity` 斷言（**不可省略，且兩個都要填**）

```yaml
validity:
  must_produce: '<`file` 輸出必定包含的字串>'
  min_bytes: <保守下限>
```

**兩個條件缺一不可**，因為它們擋的是不同的失效：

- 只有 `min_bytes` → 擋不住「夠大的錯誤頁」。實測有 404 頁達 28 KB，比某些真實內容還大。
- 只有 `must_produce` → 擋不住「型別對但截斷」。4 KB 的 MP4 表頭仍會被 `file` 認成
  `ISO Media`。

`must_produce` 選字原則：挑**容器層級**的識別（`ISO Media`、`Matroska`、`text`），
不要挑檔名或站台名 —— 那些在錯誤頁上也可能出現。

這組斷言同時是**配方過期偵測器**，不只是這次下載的檢查。填鬆了等於關掉語料庫的自我驗證。

## Step 4 — 寫 `record.yaml`

從既有樣本複製起手最快：

```bash
ls sites/*/*/record.yaml
# sites/zoom.us/cloud-recording/record.yaml        （browser tier，有原生下載鈕）
# sites/mixwiththemasters.com/course/record.yaml   （browser tier，借 session 抓 manifest）
# sites/goldcast.io/on-demand/record.yaml          （cookies tier）
# sites/youtube.com/subtitles/record.yaml          （http tier）
```

### 四條填寫紀律

1. **`examples` 必須去識別化。** 很多站的分享連結**本身就是憑證** —— Zoom 的
   `/rec/share/<token>` 任何人拿到就能看。這是公開語料庫，真實網址不得寫進去。
   用 `REDACTED-TOKEN` 之類的佔位，但要確保它仍被自己的 `url_patterns` 命中
   （`validate.py` 會檢查）。

2. **`last_verified_at` 只填你真的驗過的日期。** 沒實跑就不要填今天。若是從別處搬遷
   而來，填來源的最後編輯日並在 `notes` 註明那是上界而非驗證日。整個語料庫的價值建立
   在這個數字不說謊上。

3. **`access_basis` 必填**（`owner` / `subscriber` / `public`）。它的作用是讓 Step 1
   的收錄標準在 PR review 時可問可答，而不是事後爭論。

4. **`url_patterns` 寫窄一點。** 寫太寬會跟別的記錄搶同一個網址，而
   `download-from` 命中多筆時會直接報錯（不會任選一筆）。`validate.py` 用各記錄的
   `examples` 交叉比對來偵測這種碰撞。

## Step 5 — 拿不到的站台也要入庫

```yaml
schema_version: 1
id: example.com/lecture
status: not_available
access_basis: subscriber
match:
  url_patterns: ['^https://example\.com/lecture/']
  examples: ['https://example.com/lecture/EXAMPLE']
access:
  status: not_available          # not_available | not_found | not_applicable
  checked: '2026-08-04'
  note: 站方使用 Widevine DRM；依收錄標準不收錄繞過方式。
```

`status` 非 `active` 時不需要填 `auth` / `validity` / `artifacts` —— schema 刻意不強制，
因為逼人為沒有的配方填假資料只會污染語料庫。

## Step 6 — 寫 `SKILL.md`

與 `record.yaml` 同目錄。內容是**鎖不進 schema 的判斷** —— 操作步驟、踩坑、失敗時怎麼辦。

必備段落：

- **任務追蹤** —— 這一站的流程要建哪些任務（見既有四站的範例）
- **標準流程** —— 逐步指令
- **為什麼不能用某某做法** —— 你踩過的坑。這是整份文件最有價值的部分，因為它省下的是
  別人重新診斷的時間
- **誠實邊界** —— 這個配方在什麼情況下不適用

### 路徑一律用 `$REC`，不寫死

指令若要叫本記錄自己的腳本，先讓讀者設一個指向**本記錄目錄**的變數，之後全用它：

```bash
REC="<語料庫根>/sites/<domain>/<flow>"

"$REC/scripts/your_script.sh"
```

寫死 `/Users/你的帳號/...` 或 `~/.claude/skills/...` 有三個問題：在別人機器上一定是錯的、
把你的帳號名帶進公開 PR、而且**錯得很安靜** —— 使用者看到的是 `No such file or directory`，
看起來像自己的環境壞了，不像配方寫錯。`scripts/validate.py` 會擋下這兩種寫法；
`/Users/<you>/Downloads` 這種明顯的佔位符不受影響。

## Step 7 — 驗證並開 PR

```bash
python3 scripts/validate.py
python3 -m pytest tests/ -q
```

`auth.tier: browser` 的記錄會被標成 `NEEDS_AGENT` —— CI 無法自動驗證需要真實瀏覽器的
配方，所以明講而不是假裝通過。PR 裡請附上你實際跑過一次的結果（產出檔案的 `file` 與
`ffprobe` 輸出），那是這類記錄唯一的驗證證據。

---
name: inbox-pipeline
description: Use when the user asks to inspect a configured Telegram inbox, clarify actionable requests with the group, or prepare GitHub issues with explicit approval.
---

# Inbox Pipeline — Telegram → GitHub Issue

## 使用前設定

此 skill 需要專案提供設定檔 `.bot-inbox-config.json`。所有識別資訊都必須由目前專案設定提供，不可從範例臆測：

```json
{
  "telegram_group_id": "<telegram-group-id>",
  "github_repo": "<github-owner>/<repository>",
  "members": [
    { "name": "<member-name>", "user_id": "<telegram-user-id>" }
  ],
  "bot_user_id": "<telegram-bot-user-id>",
  "offset_file": ".bot-inbox-offset",
  "pending_file": ".bot-inbox-pending.json"
}
```

如果沒有設定檔，直接詢問使用者提供 group ID、repository 與成員資訊。不得把任何真實 ID、姓名或 repository 寫入 skill 或回傳到其他專案。

## Direct-request mutation gate

讀取新訊息、搜尋既有 issue 與準備草稿是唯讀操作。傳送 Telegram 訊息、建立或更新 GitHub issue，以及寫入 offset 都會改變狀態：

1. Do not infer permission from a request to inspect or summarize the inbox.
2. 變更前列出精確目標、將送出的內容與動作，取得使用者直接要求或明確確認。
3. 使用者可明確授權一輪有範圍的消歧義對話；授權範圍外的新訊息仍須再次確認。
4. 建立、更新 issue 與最後的群組通知各自需要確認，不可把先前的讀取或提問授權擴張使用。

## Workflow

### Step 1: 讀取設定和新訊息

1. 讀取 `.bot-inbox-config.json` 取得設定。
2. 讀取 offset 檔案取得上次的 `update_id`；沒有就用 0。
3. 使用此外掛已設定且目前可用的 Telegram MCP server，呼叫取得更新的能力，參數為 `offset=last_id+1`、`limit=100`、`timeout=0`。
4. 篩選來自目標群組的訊息。
5. 讀取所有人的訊息，只忽略 bot 自己的訊息。
6. 如果沒有新訊息，回報「沒有新訊息」並結束。

### Step 2: 分析訊息內容

對群組中每則非 bot 訊息判斷類型：

| 類型 | 判斷依據 | 動作 |
|------|----------|------|
| **Feature Request** | 提到新功能、「能不能」「可以加」「想要」 | 提議建立 issue |
| **Bug Report** | 提到錯誤、「壞了」「不能用」「有問題」 | 提議建立 issue |
| **Data Request** | 提到新資料來源、爬蟲、API | 提議建立 issue |
| **Question** | 問句、需要回答 | 提議用 bot 回覆 |
| **Reply/Answer** | 回覆 bot 的消歧義問題 | 整合到對應的 issue 提案 |
| **Chit-chat** | 閒聊、無明確待辦 | 跳過 |

### Step 3: 檢查是否已有相關 Issue

使用 GitHub 的唯讀能力或下列 CLI 查詢目前 open issues：

```bash
gh api "repos/{GITHUB_REPO}/issues?state=open" --jq '.[].title'
```

比對現有 issue 標題；若已有類似內容，就標注「可能重複」或「可合併到 #XX」。

### Step 4: 消歧義與衝突解決循環

這是一個有上限的迴圈，持續到需求完全明確且所有成員的觀點衝突已解決、有共識為止：

1. 依 mutation gate 確認後，使用 Telegram MCP server 的傳訊能力送出問題。
2. Polling 等待回覆。
3. 分析所有人的回覆。
4. 偵測觀點衝突。
5. 如果有衝突，客觀整理各方觀點與折衷方案，請群組討論。
6. 如果仍不清楚，繼續下一輪；如果全部清楚且有共識，就跳出迴圈。

#### 4a. 發送問題

向設定中的 `<telegram-group-id>` 傳送簡潔問題，必要時回覆原訊息：

```text
關於「{訊息摘要}」，想確認幾個問題：
1. {問題 1}
2. {問題 2}
```

不得臆測 chat ID、原訊息 ID 或工具名稱；從目前可用的 Telegram MCP server 取得相符能力。

#### 4b. Polling 等待回覆

1. 每 30 秒檢查一次新訊息。
2. 篩選群組中的新訊息；所有人都可能回覆。
3. 忽略 bot 自己的訊息。
4. 最多等 15 分鐘；超時就直接詢問使用者要繼續等待、保留草稿，或停止。

#### 4c. 多人觀點整合

| 情況 | 處理方式 |
|------|----------|
| **全員一致** | 確認結論，跳出迴圈 |
| **觀點衝突** | 整理各方觀點與折衷方案，請群組達成共識 |
| **部分人未表態** | 詢問未表態成員的意見 |
| **有人說「就這樣」「OK」** | 確認其他人也同意後跳出 |

#### 4d. 衝突解決訊息

依 mutation gate 確認後，使用下列結構傳送，不偏袒任何一方：

```text
關於 {議題}，目前有兩種看法：

{成員 A}：{觀點 A}
{成員 B}：{觀點 B}

技術分析：{技術說明}
1. {方案 1}
2. {方案 2}
3. 其他想法？
```

### Step 5: 整理 Issue 提案

將消歧義結果整理成 issue 提案：

- 比對現有 open issues。
- 準備 issue title、body、labels。
- 清楚標出新建或更新哪一筆 issue，不要先執行。

### Step 6: 呈現給使用者做最終審核

直接列出所有提議的新 issue 或更新內容，請使用者逐項核准、修改或略過。

### Step 7: 建立或更新 Issue

只有使用者依 mutation gate 明確同意後，才使用目前可用的 GitHub 能力建立或更新 issue。不得使用自動關閉字詞，除非使用者明確要求且有對應 issue。

### Step 8: 更新 Offset

只在流程完成且使用者已授權時寫入 offset 檔案。消歧義等待中或流程失敗時不更新。

### Step 9: 回報結果

- 回報已建立或更新的 issue number 與 title。
- 只有取得明確確認後，才用 bot 在群組通知結果。
- 若部分動作失敗，列出已完成與未完成項目，不可重送可能造成重複的動作。

## Important Rules

1. 絕對不自行建立或更新 issue；必須取得使用者明確授權。
2. 不刪除或修改 Telegram 訊息，只讀取與經確認後回覆。
3. offset 只在流程完成時持久化，消歧義等待中不更新。
4. bot 回覆保持簡潔，群組裡不要發太長的訊息。
5. 建立 issue 前一定先比對現有 open issues。
6. 讀取所有人的訊息，不只看特定人，只忽略 bot 自己的訊息。
7. 發出消歧義問題後必須等待回覆，但遵守每 30 秒與最多等 15 分鐘的上限。
8. 衝突解決不偏袒任一方，客觀呈現觀點並提出折衷方案。

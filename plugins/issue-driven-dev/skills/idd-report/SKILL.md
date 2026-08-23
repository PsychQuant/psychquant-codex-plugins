---
name: idd-report
description: "產出進度報告到 GitHub Discussions。 可指定 issue 清單、來源檔案、或 milestone，彙整所有相關 issue 的處理狀態。 Use when: milestone 完成、Sprint review、向客戶/主管匯報進度。 防止的失敗：進度只散落在各 issue 的流水帳裡，要匯報時臨時人工翻一遍，還漏掉幾條。 Use when the user asks for idd-report or needs this workflow's documented capabilities."
---

# /idd-report — 進度報告

從 GitHub Issues 彙整進度，發布到 GitHub Discussions。

## 核心原則

> 報告是給人看的，不是給工程師看的。引用原文，白話解釋，量化成果。

## 參數格式

```
/idd-report #157 #158 #159                    → 指定 issues
/idd-report source:網站調整內容.docx           → 所有來自該檔案的 issues
/idd-report milestone:UX Redesign             → milestone 下所有 issues
/idd-report #157 #158 @Hardy1Yang @che        → 指定 issues + tag 人
/idd-report milestone:UX Redesign @hardy      → milestone + tag
/idd-report --rollup                          → 跨 open issue 的 human rollup（#134，讀 dashboard comments）
```

## Rollup mode（`--rollup`，v2.97.0+，#134）

聚合所有 open issue 的 dashboard comment（[#133 契約](../../references/dashboard-comment.md)）成一份「人這週該看什麼」的視圖。**Pull-only：snapshot-only、不寫回任何 issue、不發任何通知** — 這條 invariant 進 drift-guard（#116 教訓：push 通知的誘惑一律擋在設計層）。

流程：

1. `gh issue list --state open --json number,title,updatedAt,comments`（一次抓，不 N+1）
2. 每個 issue 找 `<!-- idd:dashboard -->` marker comment（#133 格式；≥2 則取最早、印警告）；無 marker → 以 body `**Phase**:` 降級呈現（標 `(no dashboard)`）
3. 依 dashboard 內容 + phase 分四組輸出：

| 分組 | 判準 |
|------|------|
| 🎯 **need attention this week** | `verified`（awaiting merge）或 dashboard「你該做什麼」指名讀者行動（blocked-on-you） |
| 🚧 **in progress** | `diagnosed` / `planning` / `implemented` 且 14 天內有活動 |
| ⏸ **stalled**（>14d） | open 且 `updatedAt` 距今 > 14 天 |
| ✅ **recently closed**（7d） | closed 且 `closedAt` 距今 ≤ 7 天（`--state all` 補抓） |

4. 責任人映射：dashboard「你該做什麼」有指名時，經 config `collaborators` registry（#86）解析 alias → `@login`（僅顯示、**不**真的 @-mention — rollup 是 pull 視圖，通知不是它的事）
5. 輸出到 stdout（預設）或 `--publish` 走既有 Step 6–8 Discussions 流程

**與逐 issue 模式的分工**：逐 issue 模式（上方參數）回答「這批 issue 做了什麼」（narrative 報告）；rollup 回答「我現在該把注意力放哪」（triage 視圖）。rollup 不讀 diagnosis / IC comments 全文 — 只消費 dashboard snapshot（single source = #133 契約），所以成本是 O(1 comment/issue)。

## Configuration

按 [config-protocol](../../references/config-protocol.md) 解析 target repo:

- `--repo owner/repo` flag → per-invocation override
- Walk-up `.claude/issue-driven-dev.local.json`(從 cwd 往上找)
- Path / git predicates 自動匹配

```json
{
  "github_repo": "owner/repo",
  "github_owner": "owner",
  "attachments_release": "attachments"
}
```

**Group/predicate 行為**:`idd-report` 是 read-only 多 issue 報告,只用 path/git 類 predicate。Group config 預設只報 primary repo,加 `--all-tracked` 可同時報所有 tracking repos。

## Execution

### Step 0: Bootstrap Stage Task List（強制)

**在動任何事之前**先用 `在目前可用的 Codex plan/task tracker 中新增項目` 為這個 stage 建 todo list,確保每個 sub-step 都被追蹤:

```
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="parse_args", description="Parse #NNN list / source:file / milestone:name / @user tags")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="gather_issues", description="依方式 A/B/C 用 gh issue list 蒐集目標 issue set")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="validate_completeness", description="對每個 issue 找對應 commits 與 PR，產出驗證表（issue / PR / 變更量 / 狀態）")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="read_issue_details", description="對每個 CLOSED issue 展開 body / closing comment / PR diff stats")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="generate_report", description="按報告模板組 markdown（標題 / 統計 / 每個 issue 的 section / 量化成果）")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="check_existing_discussion", description="gh api 查既有同標題 Discussion 決定 CREATE vs UPDATE")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="confirm_category", description="ask the user directly and wait for the answer 確認 Discussion category（避免 post 到錯類別）")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="publish_discussion", description="gh api 建立 / 更新 GitHub Discussion")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="report_result", description="輸出 Discussion URL 與 issue 涵蓋統計")
```

完成每一步立即 `在目前可用的 Codex plan/task tracker 中更新對應項目 → completed`。**靜默完成 = 違規**。**在目前可用的 Codex plan/task tracker 中新增項目 清單 = 真實的步驟清單；任何寫在 skill 裡但沒列進 在目前可用的 Codex plan/task tracker 中新增項目 的步驟，都視為 skill 的 bug，必須補進 Task 清單。**

特別提醒：`idd-report` 是 9 步流程，最容易在中段（validate_completeness / read_issue_details / check_existing_discussion）失去追蹤。每完成一步 `在目前可用的 Codex plan/task tracker 中更新對應項目 → completed`，避免 9 個步驟混在 reasoning 裡看不清進度。

---

### Step 1: Parse Arguments

從 `the arguments supplied with the skill invocation` 解析：

1. **Issues**：所有 `#NNN` → issue number 清單
2. **Source file**：`source:檔案名` → 搜尋 issue body 含該檔案名的 issues
3. **Milestone**：`milestone:名稱` → 該 milestone 下所有 issues
4. **Tags**：所有 `@username` → 報告末尾 mention

如果沒有任何指定，提示使用者。

### Step 2: 收集 Issue 資料

```bash
# 方式 A: 指定 issues
for n in $ISSUE_NUMBERS; do
  gh issue view $n --repo $GITHUB_REPO \
    --json number,title,state,body,labels,comments,closedAt,createdAt
done

# 方式 B: 來源檔案
gh issue list --repo $GITHUB_REPO --state all --limit 100 \
  --json number,title,state,body,labels,closedAt \
  | jq '[.[] | select(.body | contains("'$SOURCE_FILE'"))]'

# 方式 C: Milestone
gh issue list --repo $GITHUB_REPO --state all --milestone "$MILESTONE_NAME" \
  --json number,title,state,body,labels,closedAt
```

### Step 3: 驗證完整性

對每個 issue 檢查：

```bash
# 找對應 commits
git log --all --oneline --grep="#$NUMBER" | head -5

# 找對應 PR
gh pr list --repo $GITHUB_REPO --state merged --search "#$NUMBER" \
  --json number,title,mergedAt,additions,deletions
```

產出驗證表：

```markdown
| # | Issue | 狀態 | PR | 變更量 | 驗證 |
|---|-------|------|----|--------|------|
| 1 | #157 首頁架構 | CLOSED | #165 | +314/-496 | ✅ |
| 2 | #158 Hero F型 | CLOSED | #167 | +82/-65 | ✅ |
| 3 | #260 某功能 | OPEN | — | — | 🔴 尚未完成 |
```

### Step 4: 讀取每個 Issue 的細節

對每個 CLOSED issue：

1. **讀 issue body** — 擷取 `Problem` 段落中的原文引用（blockquote）
2. **讀 closing comment**（如果有）— 擷取 Solution 和 Verification
3. **讀 PR diff stats** — 量化改動規模

### Step 5: 產出報告

#### 報告模板

```markdown
# {Project} 進度報告

> **報告日期**：{YYYY-MM-DD}
> **來源**：{source_file / milestone_name / 手動指定}
> **處理狀態**：{closed_count} / {total_count} 個問題已解決

---

## 總覽

{來源描述}共包含 {total_count} 個工作項目。
目前 {closed_count} 個已完成，{open_count} 個處理中。

### 變更統計

| 指標 | 數值 |
|------|------|
| Issues 總數 | {total_count} |
| 已關閉 | {closed_count} |
| PRs 合併 | {pr_count} |
| 新增行數 | +{additions} |
| 刪除行數 | -{deletions} |
| 測試數量 | {test_count} |

---

## 已完成的工作

### {N}. {plain_language_title}

**需求**：
> {引用 issue body 的原文，blockquote 格式}
> — 來源：{source}

**做了什麼**：{白話描述解決方式，不用技術術語}

**驗證方式**：{怎麼確認做對了}

**狀態**：✅ 已完成（[#{number}]({issue_url}) → [PR #{pr}]({pr_url})）

---

（重複每個 issue...）

## 處理中的工作

（列出 OPEN issues，說明目前進度和阻礙）

---

## 下一步

{建議的後續行動}

---

{@tag1 @tag2 請查閱}
```

### Step 6: 檢查既有報告（CREATE vs UPDATE）

```bash
# 搜尋 Discussions 中是否已有同主題報告
gh api graphql -f query='
query($query: String!) {
  search(query: $query, type: DISCUSSION, first: 5) {
    nodes {
      ... on Discussion {
        id
        number
        title
        url
        updatedAt
      }
    }
  }
}' -f query="repo:$GITHUB_REPO {report_title}"
```

- **找到** → 問使用者要更新還是新建
- **沒找到** → 新建

### Step 7: 確認 Discussion Category

```bash
# 列出可用的 Discussion categories
gh api graphql -f query='
query($owner: String!, $name: String!) {
  repository(owner: $owner, name: $name) {
    discussionCategories(first: 20) {
      nodes {
        id
        name
      }
    }
  }
}' -f owner="$GITHUB_OWNER" -f name="$REPO_NAME"
```

優先使用 `Reports` category。不存在則讓使用者選擇。

### Step 8: 發布到 Discussions

先顯示報告預覽給使用者確認，確認後發布：

```bash
# CREATE
gh api graphql -f query='
mutation($repoId: ID!, $catId: ID!, $title: String!, $body: String!) {
  createDiscussion(input: {
    repositoryId: $repoId,
    categoryId: $catId,
    title: $title,
    body: $body
  }) {
    discussion { url }
  }
}'

# UPDATE
gh api graphql -f query='
mutation($id: ID!, $body: String!) {
  updateDiscussion(input: {
    discussionId: $id,
    body: $body
  }) {
    discussion { url }
  }
}'
```

### Step 9: 回報

```
✓ 報告已發布：{discussion_url}
  涵蓋 {total_count} 個 issues（{closed_count} 已完成）
  Tagged: @user1, @user2
```

## 寫作原則

1. **讀者是非技術人員** — 不要出現程式碼、檔案路徑、函數名稱
2. **引用原文** — 每個問題的「需求」用 blockquote 引用 issue 原文
3. **三段式** — 需求 → 做了什麼 → 驗證方式
4. **量化成果** — 「修復了 7 個問題」「新增 1200 行程式碼」「111 個測試全部通過」
5. **Issue 超連結** — 每個 issue 編號都要有 GitHub 連結
6. **PR 超連結** — 每個 PR 編號都要有 GitHub 連結
7. **Tag 放最後** — `@username 請查閱` 放在報告最末

## 與其他 IDD skills 的關係

```
idd-issue → idd-diagnose → idd-implement → idd-verify → idd-close
                                                              ↓
                                                         idd-report
                                                    （多個 close 後彙整）
```

`idd-report` 是在多個 issues 完成後，把成果打包成一份可讀的報告。

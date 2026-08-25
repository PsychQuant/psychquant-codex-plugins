---
name: idd-plan
description: "Plan-tier 實作。在 idd-implement 的 TDD loop 之前，先把 Implementation Plan 呈現給使用者審查，明確核准後才動手。介於 Simple（直接 implement）和 Spectra（完整 spec/proposal/tasks artifacts）之間的中間層。Use when: 已跑過 `/idd-diagnose #N`、且該 diagnosis 的 Complexity 判為 Plan tier 之後。本 skill 不做診斷 —— issue 上沒有 Diagnosis comment 會直接 abort，此時該跑的是 `/idd-diagnose #N` 而不是本 skill。防止的失敗：跳過 diagnose 直接 plan —— 還沒查出 root cause 就開始寫實作計畫，等於為錯的問題做規劃。Use when the user asks for idd-plan or needs this workflow's documented capabilities."
---

# /idd-plan — Plan-mode 實作

「**Think before leap, but no spec contract**」的 IDD 路徑。在 TDD execution 之前插入可審查的 Implementation Plan approval gate；使用者在對話中看完整計畫，明確核准後才執行任何 stateful operation。

## 核心原則

> Plan tier 的價值 = approval checkpoint。只多花 30 秒 review，省下 30 分鐘的「diagnosis 漏了 edge case → 6-AI verify 才抓到 P1 → 補 commit」迴圈。
>
> Planning checkpoint 不是形式上的 confirmation 按鈕。呈現計畫後，agent 必須自我約束為 read-only；使用者明確選擇 approve、revise 或 abort 前，不得執行任何 stateful operation。

## 何時用 idd-plan vs idd-implement vs spectra-discuss

由 `idd-diagnose` Step 3.5 的 Complexity verdict 決定（見 [`rules/sdd-integration.md`](../../rules/sdd-integration.md)）：

| Verdict | Skill | 場景 |
|---------|-------|------|
| `Simple` | `/idd-implement #NNN` | clear root cause、單檔 fix、follow existing pattern |
| `Plan` | `/idd-plan #NNN` (本 skill) | 2+ 互依檔案 / 5+ ordered steps / decision-heavy / risk-sensitive boundary，**但無 published API contract** |
| `Spectra` | `/spectra-discuss` then `/spectra-propose` | 對外 API/protocol/skill/tool 給 future callers + spec contract 需要 frozen |

如果 user 直接 `/idd-plan` 而 issue 的 Complexity 是 Simple → 仍允許執行（user 主動要 deliberate 沒問題）。如果 Complexity 是 Spectra → 提示「Spectra 應該走 `/spectra-discuss`，Plan tier 不會產出 spec/proposal/tasks artifacts，可能不是你要的；繼續嗎？」並 ask the user directly and wait for the answer 確認。

## Configuration

按 [config-protocol](../../references/config-protocol.md) 解析 target repo。同 idd-implement 的 config protocol。

## Execution

### Step 0: Bootstrap Stage Task List（強制）

```
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="resolve_pr_path", description="Phase 0.5: --pr/--no-pr flag → fork detection → pr_policy config → ask. 若 PR path: 建 feature branch")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="read_issue_and_diagnosis", description="gh issue view + 確認最新 diagnosis comment 的 Strategy + Complexity == Plan/Simple")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="draft_implementation_plan", description="依 Strategy 起草 Implementation Plan（5 段：files + reasoning + tests + risks + sequence）並 comment 到 issue")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="tangential_sweep", description="Step 2.5: review session log from Step 1 to here, identify mid-plan tangential discoveries (sister bugs / unrelated quality issues / user-mentioned sub-concerns); ask the user directly and wait for the answer to file as follow-up issues; append filed list to plan body before ask the user to approve, revise, or abort the implementation plan (per IC_R011 #524)")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="request_plan_approval", description="Step 4: 呈現 full Implementation Plan，直接請 user 選 approve / revise / abort；回覆前只做 read-only planning")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="handle_plan_response", description="Step 5: Approved → 進 Step 6 chain to idd-implement / Revised → 修改 Implementation Plan comment後重新呈現 / Aborted → idd-update phase=needs-fix 並結束")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="chain_to_idd_implement", description="Step 6: 呼叫 /idd-implement #NNN，pass 已 approved 的 Implementation Plan via context（idd-implement 跳過 Step 2 自動偵測現有 plan）")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="auto_update_body", description="Step 7: idd-update phase → planning（v2.36+ 新 phase 介於 diagnosed 和 implemented 之間）")
```

完成每一步立即 `在目前可用的 Codex plan/task tracker 中更新對應項目 → completed`。**靜默完成 = 違規**。

### Step 1: 讀取 Issue + Diagnosis + Confirm Complexity

```bash
gh issue view $NUMBER --repo $GITHUB_REPO --json title,body,labels,comments
```

確認最新的 `## Diagnosis` comment 存在且 `### Complexity` 是 `Plan`（或 `Simple`，user 主動 deliberate）。

| Complexity | 行為 |
|-----------|------|
| `Plan` | ✅ 預期 — 繼續 |
| `Simple` | ⚠️ 詢問 user：「Complexity 判定為 Simple，確定要走 Plan tier 多一道 approval gate 嗎？」 |
| `Spectra` (含 alias `SDD-warranted`) | ⛔ 提示「Spectra 應走 `/spectra-discuss`，Plan tier 不會產出 spec/proposal/tasks artifacts」，ask the user directly and wait for the answer abort 或 continue（continue 等於 user 自願降級到 Plan tier） |
| _(missing)_ | ⛔ 提示「找不到 diagnosis，先跑 `/idd-diagnose #NNN`」並 abort |

### Step 2: Draft Implementation Plan

依 Strategy 起草詳細的 Implementation Plan。**比 idd-implement Step 2 的 plan 更詳盡**，因為這份 plan 要由 user 在對話中審查，是 deliberation tier 的核心 artifact。

格式：

```markdown
## Implementation Plan (Plan tier)

### Files & Changes
- [ ] `path/to/file1.ext` — {改什麼 + 為什麼這樣改}
- [ ] `path/to/file2.ext` — {改什麼 + 與 file1 的依賴關係}
- [ ] `tests/path/to/test_file.ext` — {測什麼 invariant，RED→GREEN expectation}

### Family-wide scope (shared-abstraction hard-gate trigger only)
{僅當 #129 硬閘因 **shared abstraction** 命中時填：列舉該抽象的**所有已知 call site / family member** 為 in-scope，而非只覆蓋 issue 標題點名的觸發檔。例：scoring helper 被 CR + PTSR + PCQ 三個 sibling 量表共用 → 三個 sibling 全列入 Files & Changes。這是硬閘的產出契約（#44 教訓：Plan 只覆蓋一個量表、漏了同 family 的 sibling，兩次 close 才補齊）。非 shared-abstraction 觸發時填 `n/a`。}

### Sequencing & Dependencies
{file A 的改動先 land，因為 file B 的測試會 import file A 的新 helper / file B 改完才能測 end-to-end / 等等}

### Decision Points
{若 diagnosis 的 Strategy 提到 2+ approaches，本 plan 明確 pick 哪一個 + 為什麼。例：選 regex splice 而非 DOM walker，因為 cached run 的 rawXML 是已知 shape, regex 更輕量且不引入新依賴}

### Risks & Mitigations
{列出 risk-sensitive boundary 怎麼 mitigate。例：concurrency → serial execution / migration → idempotent / save-durability → atomic rename / etc.}

### Test Plan
{每個 test 對應哪個 file 改動的哪個 invariant。RED test 預期失敗訊息、GREEN 預期通過行為}

### Out-of-scope (will NOT be touched)
{明確列出 diagnosis 提過但本 PR 不做的，避免 scope creep}

### Tangential Observations (filed mid-plan, v2.42.0+ #524)
{由 Step 2.5 填入：filed issue numbers list / `none surfaced` / `skipped per user choice` / `skipped (AI_LOW_BAR_ISSUE_FILING=false)`}
```

post 到 issue：

```bash
gh issue comment $NUMBER --repo $GITHUB_REPO --body "$IMPLEMENTATION_PLAN"
```

> **為什麼比 idd-implement 的 plan 詳盡？** Plan tier 的 user 審查是事前 deliberation 的 core moment — plan 越具體，user 越容易抓出 missing case / wrong assumption / better alternative。idd-implement 的 plan 是「執行清單」，本 plan 是「decision artifact」。

> **`type=meeting` 用 meeting-adapted Plan body schema（#57）**：上面的 code-centric 模板（Files & Changes / Sequencing / Test Plan）**不適用** meeting。`type=meeting` 改用審議 Plan body：
>
> ```markdown
> ## Meeting Plan: Issue #NNN
> ### Phase A — 議程（本次要談的議題）
> - {議題 1} …
> ### Phase B — 決策點（需拍板 + 候選選項）
> - {決策點 1：候選 A / B / C} …
> ### Phase C — 行動項（decision → follow-up action + owner）
> - [ ] {action} …
> ```
>
> meeting plan 過 user approve 後 **不 chain 到 /idd-implement**（見 Step 6 skip-chain）。

### Step 2.5: Tangential Observations Sweep

**Per IC_R011 follow-up filing checkpoint** (see [`references/ic-r011-checkpoint.md`](../../references/ic-r011-checkpoint.md))。

**Trigger condition**: 在 ask the user to approve, revise, or abort the implementation plan 前（Step 4 前），review session log from Step 1（Read Issue + Diagnosis）起到本 step 為止，identify mid-plan tangential discoveries — Phase 1 scouting / Phase 2 design / Phase 3 review 期間 surface 但 **沒 categorization** 的項目（既沒進 In-scope 也沒進 Out-of-scope，會隨 conversation 流失）。empty list 是合法結果，但 step 本身不可省略。

**Per-step deviation**:

- **Mid-plan deliberation window**：本 step 的 surface 來源是 Plan-tier deliberation 三個 phase（Phase 1 Explore agents return summary 提到 unrelated file/function quality issue / Phase 2 Design 起草時 grep / file read 撞到 sister bug / drift / misleading TODO / Phase 3 Review 期間 user inline-mention 的 sub-concern beyond plan focus）。
- **Out-of-scope 區塊互補**：surface 對象特別包括 Plan 結尾 Out-of-scope 區塊**沒**列出但 user 後續 close 時可能忘的「曾提到但無 categorization」項目。
- **Plan body PATCH**：當 default file path 完成或 skip 結果出爐後，必須 PATCH Step 2 已 post 的 Implementation Plan comment 的 `### Tangential Observations` section（不是新 comment），保持 plan artifact single source of truth。
- **Chain context manifest write**：filing 時若 `IDD_CHAIN_CURRENT_ROOT_ID` env var set（fallback `$NNN`），呼叫 `scripts/manifest-append.sh` 以 `spawn_kind=tangential` + `same_file` / `same_skill` evidence 寫入 spawn manifest（per [`references/spawn-manifest.md`](../../references/spawn-manifest.md) v2.60+ #46 schema v2）。無 chain context 時 helper 靜默 exit 0，baseline behavior 不變。

**Audit trail target**: `### Tangential Observations (filed mid-plan, v2.42.0+ #524)` in Implementation Plan comment

**Default behavior (v2.72.0+)**: File by default per canonical Section 1.1。Skip requires 3-category taxonomy per Section 1.4。Source footer per Section 7.2：`**Source**: surfaced during /idd-plan #N tangential sweep (Step 2.5)`。Escape hatches (`AI_LOW_BAR_ISSUE_FILING=false` env var / `# Disable IC_R011` repo flag) per Section 5。

> **為什麼是 SHALL 而非 SHOULD？** Plan-tier issues 走完整 deliberation cycle，30 秒 file 一個 follow-up vs. 30 分鐘將來重新 reconstruct（per IC_R011 cost ratio）；audit trail 缺漏的代價 vs. 多 file 一個 issue 的代價，後者大幅低。SHALL 起來，empty list 是合法結果，no friction added。

### Step 3: 確認 plan post 成功

確認 comment URL 已拿到（capture-then-write SOP）。Plan 必須 post 到 issue 後才進 Step 4，否則 plan-mode UI 呈現的內容沒留 audit trail。

### Step 4: Present Plan and Request Explicit Approval

在對話中呈現完整 Implementation Plan markdown，直接請 user 選擇 approve、revise 或 abort。等待回覆期間只做 read-only planning，不執行寫檔、shell mutation 或遠端寫入。

> **重要**：此 read-only 約束是 workflow contract，不假設 runtime 會自動阻擋。Implementation Plan comment 必須在 Step 2 就 post 完；Step 4 只呈現計畫並等待 user 回覆。

呈現給 user 的 plan 內容：

```markdown
# Implementation Plan: Issue #NNN

(貼上 Step 2 起草的完整 Implementation Plan markdown)

---

**Approval semantics**:
- ✅ Approve → chain to /idd-implement，TDD loop 開始執行
- 📝 Revise → 根據 feedback 修改 Plan comment，再次呈現並等待 approve
- ❌ Reject / abort → idd-update phase 改為 needs-fix，結束本次 idd-plan 執行；user 後續可手動修 diagnosis 或重新評估 Complexity
```

### Step 5: Handle Plan Response

依 user 的明確回覆處理：

| User response | 行為 |
|---------------|------|
| Approved | 進 Step 6 — chain to `/idd-implement` |
| Revised (with feedback) | 修改 Implementation Plan comment（用 `gh api PATCH` 更新原 comment 而非新 comment 避免散亂），再次呈現新版並等待回覆 |
| Aborted | 跑 `/idd-update #NNN` 改 phase 為 `needs-fix`，並 post 一個 comment 說明「Plan tier deliberation 中止：{reason}；建議重新 `/idd-diagnose #NNN` 或調整 Complexity」 |

### Step 6: Chain to /idd-implement

> **`type=meeting` → 跳過本步（skip-chain，#57）**：meeting 是 user-driven deliberation，不是 TDD loop。`type=meeting` 的 plan 用 **meeting-adapted Plan body** schema（Phase A/B/C 審議計畫：議程 → 決策點 → 行動項，非 code-centric 的 Files & Changes），且 **不 chain 到 /idd-implement**（輸出不含對 `/idd-implement` 的邀請 / 呼叫）。plan 過 user approve 後即結束於 deliberation artifact；closing 走 decision→action mapping、無 `/idd-verify` TDD pass（見 idd-close）。以下 chain 僅適用於 code-centric（bug / feature / refactor）plan。

User approved → invoke idd-implement skill 繼續 TDD loop：

```
透過目前 runtime 可用的 skill invocation 能力執行 `issue-driven-dev:idd-implement`，參數為 `#NNN`。
```

idd-implement 會偵測到 issue 已有 `## Implementation Plan` comment（Step 2 post 的），跳過自己 Step 2 的 plan drafting，直接進 Step 2.5 bootstrap TaskList + Step 3 TDD loop。

> **為什麼 chain 而不是把 idd-implement 的內容 inline？** 保持 single source of truth — idd-implement 的 TDD discipline / scope guard / commit conventions / PR flow 全部由 idd-implement 定義，idd-plan 只在前面加 approval gate。Inline 會 drift。

### Step 7: Auto-Update Issue Body

idd-implement 結束後，已自帶 idd-update 同步（phase → `implemented`）。但 idd-plan 自己也要在 Step 4 之後立刻跑一次 idd-update（phase → `planning`）標記「plan awaiting approval」這個中間狀態：

```
透過目前 runtime 可用的 skill invocation 能力執行 `issue-driven-dev:idd-update`，參數為 `#NNN`。
```

phase 流程：`diagnosed` → (idd-plan Step 4 completed) `planning` → (idd-implement done) `implemented` → (verify) `verified` → (close) `closed`

## 鐵律

- **不跳過完整 plan review**。必須把具體計畫呈現給 user，直接詢問 approve、revise 或 abort，並在收到明確 approve 前維持 read-only。
- **Implementation Plan 必須先 post 到 issue 才進 approval checkpoint**。沒先 post 就沒有 audit trail。
- **approval checkpoint 期間不執行 stateful operations**。這是 skill 的明確 workflow contract，不依賴 runtime 自動強制。
- **Aborted 不直接 close issue**。User 可能只是「現在不想做」，不是「永遠不做」。phase 改 `needs-fix` 而非 `closed`，留 escape hatch。
- **Revise 用 PATCH 更新原 comment 而非新 comment**。多個 plan 版本散在 issue timeline 會干擾 idd-close 的 checklist gate（gate 只看最後一個 `## Implementation Plan`，但 user 看 issue 會困惑哪個是 final）。

## Auto-Update

- Step 4 completed → `idd-update` phase → `planning`
- 整個 idd-plan 結束（含 chain to idd-implement 完成）→ idd-implement 自帶的 auto-update 把 phase 推到 `implemented`

## Next Step

idd-plan 結束 = idd-implement 結束。所以 next step 沿用 idd-implement 的 next step：

```
/issue-driven-dev:idd-verify #NNN
```

## 與 idd-implement 的關係

idd-plan 不取代 idd-implement，它是 idd-implement 的 superset：

```
idd-plan #NNN
  ├─ Step 1-3: read + draft + post Implementation Plan
  ├─ Step 4: present the reviewable plan → user chooses approve / revise / abort
  └─ Step 6: → idd-implement #NNN
              ├─ Step 0-1: bootstrap + read (re-read same issue, plan already posted)
              ├─ Step 2: SKIP (existing plan detected)
              ├─ Step 2.5: bootstrap TaskList
              ├─ Step 3: TDD loop
              ├─ Step 4: scope guard
              ├─ Step 5: checklist sync + Implementation Complete comment
              └─ Step 5.5: PR (if PR path) / Step 6: idd-update phase=implemented
```

idd-implement 偵測「已有 `## Implementation Plan` comment 在 issue 上」就跳過自己的 Step 2，避免 plan duplication。

## 與 idd-all 的整合

`idd-all` Phase 3 的 routing 也會新增 Plan path（v2.36.0+）：

```
| Complexity 值 | Phase 3 行為 |
|--------------|-------------|
| Simple       | Phase 3a: idd-implement --pr |
| Plan         | Phase 3p: idd-plan --pr (chains to idd-implement --pr internally) |
| Spectra      | Phase 3b: spectra-discuss → spectra-propose → spectra-apply (unattended chain) |
```

unattended idd-all 模式下，idd-plan 的 maintain a reviewable implementation plan 會被怎麼處理？— **idd-all 不該走 Plan path**。Plan tier 的核心價值是 user approval，unattended 直接跳過 = 退化成 Simple。idd-all Phase 3 看到 Complexity=Plan 應該 fallback 走 Simple path（idd-implement 直接），並在 final report 標記「Plan tier deliberation skipped under unattended mode」。

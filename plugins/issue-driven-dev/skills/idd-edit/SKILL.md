---
name: idd-edit
description: "編輯既有 GitHub issue comment。支援 append/replace/prepend-note 三種 mode。 必 show 原 body + preview 新 body 讓 user confirm。用 `gh api -F body=@file` 避免 backtick escape bug。 支援 batch mode（v2.34.0+）：多個 comment 套同一段 edit（如 `comment:NNN comment:MMM --replace --body '...'`），每個 comment 仍 per-confirm。 Use when: 補既有 comment 說明（如圖片下方解釋）、修 typo、標示「此 comment 已被後續 errata 修正」。 防止的失敗：手動 `gh api PATCH` 字串 escape 錯誤、誤覆蓋未 backup 的原內容。 Use when the user asks for idd-edit or needs this workflow's documented capabilities."
---

# /idd-edit — Edit existing issue comment

解決手動 `gh api PATCH` 的痛點：字串 escape（backtick 常炸）、容易誤覆蓋、沒 audit trail。

## 核心原則

> Edit 是破壞性動作。**原 body 必 backup，新 body 必 preview，修改必留 metadata**。

## Batch mode（v2.34.0+）

`idd-edit comment:NNN comment:MMM --replace --scope whole-comment --body '...'` 把同一段內容套到多個 comment。Edit 是破壞性動作，batch 把破壞範圍放大 N 倍 — preview + per-comment confirm 仍照舊（不允許 `--yes-to-all`），但每個 confirm 後就推進，不需要 N 次重打命令。

**v2.81.0+ R4/R5 在 batch mode 下 per-target 評估**:
- R4 (`--replace` 必要 scope) 一次套用全 batch
- R5 (author check) **per-target**:mixed OWNER + non-OWNER 批次採**語意 (i) per-comment refuse + 繼續**（#158 拍板 2026-07-11）— OWNER 的照做、non-OWNER 的逐條 refuse 記錄後 `continue`,絕不因單一 refuse 殺整批;`--override-user-content` 語意為 **all-targets + reason 共用**（全 batch 啟用 override,一個 reason 進所有 audit markers）
- 批次結束輸出 outcome report（`edited / refused` + 顯著標記,見 Step 7.5）;exit contract:全數成功 → 0,任一 refused（M>0 → exit 4,單 target 退化等價 — 契約鎖於 tests/idd-edit fixture 14）

完整契約見 [batch-and-cluster.md](../../references/batch-and-cluster.md)。罕見場景：跨 issue 的 typo 統一修、補同一段 errata note、把多個 stale comment 統一標 deprecated。

## When to use `idd-issue` multi-finding mode instead（v2.55.0+）

如果你要做的是「**從一個 source 文件抽多個 findings,部分 edit 既存 issue body**」(典型場景:transcript 含 5 個對既存 issues body 的修正,e.g. 「H4 hypothesis 重新表述」「reputation 變 core IV 改 framing」),**不要**手動跑 `idd-edit` 多次,改用 `idd-issue` multi-finding mode:

```bash
idd-issue source.docx       # auto-trigger when source contains ≥2 findings
```

差別:

| 情境 | 用 idd-edit | 用 idd-issue multi-finding mode |
|------|------------|-------------------------------|
| 已知 N 個 comment 套同一段 edit | ✅ batch mode | overkill |
| 從 source 文件分流多 finding,部分 edit body / 部分 comment / 部分 new | 5+ 次 invoke + 失 audit trail | ✅ 一次 invoke + Stage 2 picker 對每筆選 routing intent(`comment` / `edit body` / `update status`) |
| 需要 per-action footer 連結回 source | 手動加 | ✅ 自動加 |

完整 multi-finding mode 契約見 `idd-issue` SKILL.md `## Multi-finding source mode` 段落。

## 三種 Edit Mode

| Mode | 動作 | 原 body | 適用 | 強制 flags |
|------|------|--------|------|-----------|
| `--append` | 在末尾加 `---\n**Edit YYYY-MM-DD**: {reason}\n\n{body}` | 保留 | 補充 / 更正（保留歷史） | `--reason` |
| `--replace` | 完全替換 body 或指定 section | 寫入 backup 檔 | 大幅改寫（如補圖說明） | `--reason` + **`--scope whole-comment` OR `--section <heading>`**（R4 enforced）|
| `--prepend-note` | 在最上方加 `> ⚠️ {reason}\n\n---\n\n` | 保留 | 標示「此 comment 已過時」（errata flow 用） | `--reason` |

## 動作分類 (per [`#150` action-scoped modify discipline](../../rules/append-vs-modify.md))

| Mode | Category | Scope contract |
|------|----------|---------------|
| `--append` | `audit-block-append` | trailing block,inherently bounded — no `--scope` needed |
| `--replace --scope whole-comment` | `bounded-section-replace` | scope = whole comment(explicit acknowledgment of full overwrite）|
| `--replace --section <heading>` | `bounded-section-replace` | scope = named markdown subsection only |
| `--prepend-note` | `audit-block-append` | leading errata marker,inherently bounded — no `--scope` needed |

## Runtime gates (#154, v2.81.0+)

`/idd-edit` enforces 2 SHALL requirements at runtime via the **Python helper** `plugins/issue-driven-dev/scripts/idd-edit-helper.py` (#155 — replaces inline bash that was non-convergent over 3 verify rounds; the Python layer eliminates the R1/R2/R3 bug classes by-construction). Call `python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" <subcmd> ...` and branch on its exit code:

| Requirement | Gate | Refuse code |
|-------------|------|-------------|
| **R4** (spec) | `--replace` without `--scope`/`--section` → refuse | exit 3 |
| **R5** (spec) | Comment author non-OWNER non-bot,無 `--override-user-content --reason="..."` → refuse | exit 4 |

Override pathway:`--override-user-content --reason="<rationale>"` 顯式同意修改 user content。 Audit marker `<!-- idd:edit override-user-content date=... reason="..." -->` 自動 append。

## Configuration

按 [config-protocol](../../references/config-protocol.md) 解析 target repo:

- `--repo owner/repo` flag → per-invocation override
- Walk-up `.claude/issue-driven-dev.local.json`(從 cwd 往上找)
- Path / git predicates 自動匹配

**Group/predicate 行為**:`idd-edit` 操作既存 comment,只用 path/git 類 predicate。Group config 會 fall through 到 primary repo。

## Target Comment 指定方式

兩種都支援（方便 AI 編輯）：

| 語法 | 意義 |
|------|------|
| `comment:<numeric-id>` | 直接用 GitHub comment ID（從 URL 尾部 `#issuecomment-<id>` 取） |
| `#NNN --last` | issue #NNN 的**最後一個** comment |
| `#NNN` | issue #NNN → 列出所有 comments 讓使用者選（ask the user directly and wait for the answer） |

## Execution

### Step 0: Bootstrap Stage Task List（強制)

**在動任何事之前**先用 `在目前可用的 Codex plan/task tracker 中新增項目` 為這個 stage 建 todo list,確保每個 sub-step 都被追蹤:

```
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="parse_and_resolve_target", description="Parse comment:<id> 或 #NNN [--last] 並解析出實際 COMMENT_ID")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="fetch_body_and_backup", description="gh api 取現 body 並寫入 /tmp/idd-edit-backup/comment-<id>-<ts>.md")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="show_original", description="顯示原 comment 前 30 行讓使用者看清楚要動什麼")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="build_new_body", description="按 mode（append / replace / prepend-note）組新 body 字串")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="preview_and_confirm", description="顯示新 body 並用 ask the user directly and wait for the answer 確認；--replace 模式必須通過")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="execute_patch", description="經 gh-egress.sh edit-comment 派送 PATCH（#273 — 全網套用；rc>=10 → EGRESS_REFUSED 桶 warn-continue）；-F body=@file 避免 escape")
在目前可用的 Codex plan/task tracker 中新增項目，欄位如下 (name="verify_and_report", description="re-fetch comment 比對寫入結果，輸出 ✓ Edit applied + diff summary")
```

完成每一步立即 `在目前可用的 Codex plan/task tracker 中更新對應項目 → completed`。**靜默完成 = 違規**。**在目前可用的 Codex plan/task tracker 中新增項目 清單 = 真實的步驟清單；任何寫在 skill 裡但沒列進 在目前可用的 Codex plan/task tracker 中新增項目 的步驟，都視為 skill 的 bug，必須補進 Task 清單。**

特別提醒：**idd-edit 是破壞性動作**，每一步都必須在 task list 留痕。`fetch_body_and_backup` 跳過 = 沒有 backup，誤改後無法復原；`preview_and_confirm` 跳過 = 跳過使用者把關。

---

### Step 1: Parse arguments via helper (R4 gate enforced)

**#155 Python layer**: parsing + enforcement live in `plugins/issue-driven-dev/scripts/idd-edit-helper.py parse-args` (per [`#154`](https://github.com/PsychQuant/issue-driven-development/issues/154) → [`#155`](https://github.com/PsychQuant/issue-driven-development/issues/155): R1/R2/R3 bash-inline failure on PR #159 — 3 verify rounds, fix-velocity 91%→55%→40%, each pass introduced new parser bugs → bash ruled empirically non-convergent → ratified Python). The helper is a stdlib-only argparse-style parser with missing-value / next-`--`-eats-value / eq-form guards, **`--body-file` path safety via `os.path.realpath` canonicalize-first** (refuses `/etc`, credential dirs, and the `//etc` / `/tmp/../etc` / symlink bypass vectors), the R4 gate, and the R5 override-reason guard — all by-construction, covered by `plugins/issue-driven-dev/scripts/tests/idd-edit/` 23 adversarial fixtures.

```bash
# Parse + R4 gate (refuse if --replace lacks --scope/--section)
# CRITICAL: split stdout (eval-safe assignments) from stderr (diagnostic text).
# Closes #154 verify Round 1 H2 — previously used `2>&1` which mixed
# stderr (potentially containing $() from cat-on-directory failure etc.)
# into the eval input, defeating printf %q quoting safety.
PARSE_ERR_FILE="/tmp/idd-edit-parse-err-$$"
PARSE_OUT=$(python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" parse-args "$@" 2>"$PARSE_ERR_FILE")
PARSE_EXIT=$?
PARSE_ERR=$(cat "$PARSE_ERR_FILE")
rm -f "$PARSE_ERR_FILE"

case $PARSE_EXIT in
  0) eval "$PARSE_OUT" ;;   # imports MODE/SCOPE_FLAG/SECTION_FLAG/BODY_INPUT/etc.
  3) echo "$PARSE_ERR" >&2; exit 3 ;;   # R4 refuse — actionable message
  *) echo "$PARSE_ERR" >&2; exit $PARSE_EXIT ;;
esac

# Resolve TARGETS array → RESOLVED_COMMENT_IDS array (one entry per comment to edit).
# Closes R2 H7 (#154 Round 2): previously this loop closed BEFORE Steps 1.5-7,
# so batch mode `comment:NNN comment:MMM` silently only processed the LAST target.
# Fix: resolution loop accumulates; per-target processing happens in OUTER loop
# wrapping Steps 1.5 through 7 (see "Per-target outer loop" note below).
RESOLVED_COMMENT_IDS=()
for target in "${TARGETS[@]}"; do
    local id=""
    case "$target" in
        comment:*)
            id="${target#comment:}"
            ;;
        \#*)
            ISSUE_NUMBER="${target#\#}"
            # Validate issue number is numeric before substitution into gh api URL
            [[ "$ISSUE_NUMBER" =~ ^[0-9]+$ ]] || { echo "ERROR: invalid issue number: $ISSUE_NUMBER" >&2; exit 2; }
            if [ "$LAST" = "true" ]; then
                id=$(gh api repos/$REPO/issues/$ISSUE_NUMBER/comments --jq '.[-1].id')
            else
                gh api repos/$REPO/issues/$ISSUE_NUMBER/comments \
                  --jq '.[] | "\(.id) | \(.created_at) | \(.body | .[0:80])"'
                # Use ask the user directly and wait for the answer to select → id="<selected-id>"
            fi
            ;;
    esac

    # R4/R5 security gate: id MUST be numeric before any URL / filename substitution.
    # Closes #154 verify finding C2 — unsanitized id flows into:
    #   - gh api repos/.../comments/$id (REST path traversal)
    #   - /tmp/idd-edit-repl-${id}.md (arbitrary local file write via embedded `/` + `..`)
    [[ "$id" =~ ^[0-9]+$ ]] || { echo "ERROR: invalid comment ID (must be numeric): $id" >&2; exit 2; }

    RESOLVED_COMMENT_IDS+=("$id")
done
```

#### Per-target outer loop (wraps Steps 1.5 — 7)

**v2.81.0+ (#154 R3 fix for H7)**: Each resolved comment ID runs through the full pipeline (validate → fetch → preview → confirm → PATCH → verify) independently. Batch mode = N iterations of the same sequence, per-comment confirmation discipline preserved.

```bash
EDITED_COUNT=0        # incremented after each successful per-target Step 7 verify
REFUSED_TARGETS=()    # R5-refused comment ids (#158 semantics (i) — recorded, not fatal)
EGRESS_REFUSED_TARGETS=()   # egress-band refusals rc>=10（#273 — tier-floor/privacy/mention/empty-body），warn-continue
for COMMENT_ID in "${RESOLVED_COMMENT_IDS[@]}"; do
    # === Steps 1.5 through 7 run here, per-target ===
    # The bash blocks below show single-target templates; in batch mode
    # they execute N times, once per resolved COMMENT_ID.
    # ...
done
```

#### Step 7.5: Batch outcome report（#158，語意 (i) 落地）

批次（含退化的單 target）跑完後**必須**輸出 outcome report — 部分成功絕不偽裝成全成功：

```bash
echo "── idd-edit batch outcome ──"
REFUSED_TOTAL=$(( ${#REFUSED_TARGETS[@]} + ${#EGRESS_REFUSED_TARGETS[@]} ))
echo "edited: $EDITED_COUNT / refused: $REFUSED_TOTAL"
for rid in ${REFUSED_TARGETS[@]+"${REFUSED_TARGETS[@]}"}; do
  echo "  ✗ REFUSED(R5) comment:$rid — non-OWNER（override: --override-user-content --reason='...'）"
done
for rid in ${EGRESS_REFUSED_TARGETS[@]+"${EGRESS_REFUSED_TARGETS[@]}"}; do
  echo "  ✗ REFUSED(egress) $rid — band 語意見 #227（10 privacy / 11 mention / 13 tier-floor #272 / 15 empty-body #275）"
done
# Exit contract（fixture 14/15；M = REFUSED_TOTAL；M>0 → exit 4，單 target 退化等價）：
# final exit 仍不套 #227 碼帶 — batch 的聚合碼是 idd-edit 自身空間（任一 refusal = 4）；
# per-comment 分類消費 band（10–15）— 這正是 band 存在的目的（#273）。
[ "$REFUSED_TOTAL" -gt 0 ] && exit 4
exit 0
```
```

### Step 1.5: Validate target (R5 author gate)

**v2.81.0+ (#154)**: R5 gate refuses modifications to user-authored comments (non-OWNER non-bot) unless `--override-user-content --reason="..."` provided。 Helper does single `gh api` call,checks `author_association` + `user.login`,applies bot allowlist (`*[bot]` pattern + `OWNER` passthrough)。

```bash
python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" \
    validate-target "$COMMENT_ID" "$REPO" "$OVERRIDE_USER_CONTENT"
VALIDATE_EXIT=$?
case $VALIDATE_EXIT in
  0) ;;   # proceed (OWNER, bot, or override active)
  4)
    # R5 refuse — actionable message already on stderr
    # If called from /idd-comment errata flow: print additional helpful hint
    if [ "${IDD_CALLER:-}" = "idd-comment-errata" ]; then
      echo "" >&2
      echo "Hint: errata target was user-authored; manually run:" >&2
      echo "  /idd-edit comment:$COMMENT_ID --prepend-note --override-user-content --reason='errata clarification per IDD discipline'" >&2
    fi
    # #158 語意 (i)：記錄後 continue,不中斷 batch（#158 語意 (i)）— 本 target 跳過
    # Steps 2-7,其餘 targets 照常;單 target 退化等價（記錄 → loop 自然結束 → report → exit 4）。
    REFUSED_TARGETS+=("$COMMENT_ID")
    continue
    ;;
  *) exit $VALIDATE_EXIT ;;
esac
```

### Step 2: Fetch current body + backup

```bash
mkdir -p /tmp/idd-edit-backup
BACKUP_FILE="/tmp/idd-edit-backup/comment-${COMMENT_ID}-$(date +%s).md"

gh api repos/$REPO/issues/comments/$COMMENT_ID --jq '.body' > "$BACKUP_FILE"

echo "✓ Backup: $BACKUP_FILE"
```

### Step 3: Show original body

```
=== Original comment (ID: $COMMENT_ID) ===
{首 30 行 + "..."}
===
```

### Step 4: Build new body per mode

> **v2.81.0+ (#154)**: audit markers are built via `python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" emit-audit-marker` — centralizes HTML-comment-escape (`-->` stripping) so attacker-controlled `$REASON` / `$SECTION_FLAG` cannot forge audit trail (closes #154 verify finding C3).

#### Mode: `--append`

```bash
EDIT_MARKER=$(python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" emit-audit-marker edit mode=append)
NEW_BODY="$(cat $BACKUP_FILE)

---

**Edit $(date +%Y-%m-%d)**: $REASON

$BODY_INPUT

$EDIT_MARKER"

# Append R5 override audit marker if applicable
if [ "$OVERRIDE_USER_CONTENT" = "true" ]; then
    OVERRIDE_MARKER=$(python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" emit-audit-marker override mode=append reason="$REASON")
    NEW_BODY="$NEW_BODY

$OVERRIDE_MARKER"
fi
```

#### Mode: `--replace`

R4 gate already enforced in Step 1 — `SCOPE_FLAG` or `SECTION_FLAG` is guaranteed non-empty here.

```bash
if [ "$SCOPE_FLAG" = "whole-comment" ]; then
    # Whole-comment replacement
    EDIT_MARKER=$(python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" emit-audit-marker edit mode=replace scope=whole-comment backup="$BACKUP_FILE")
    NEW_BODY="$BODY_INPUT

$EDIT_MARKER"
elif [ -n "$SECTION_FLAG" ]; then
    # Named section replacement via getline pattern (closes R3 C3 BSD awk newline reject)
    REPL_FILE="/tmp/idd-edit-repl-${COMMENT_ID}.md"
    echo "$BODY_INPUT" > "$REPL_FILE"
    NEW_BODY=$(python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" \
                  section-replace "$BACKUP_FILE" "$SECTION_FLAG" "$REPL_FILE")
    rm -f "$REPL_FILE"
    EDIT_MARKER=$(python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" emit-audit-marker edit mode=replace section="$SECTION_FLAG" backup="$BACKUP_FILE")
    NEW_BODY="$NEW_BODY

$EDIT_MARKER"
fi

# Append R5 override audit marker if applicable
if [ "$OVERRIDE_USER_CONTENT" = "true" ]; then
    OVERRIDE_MARKER=$(python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" emit-audit-marker override mode=replace reason="$REASON")
    NEW_BODY="$NEW_BODY

$OVERRIDE_MARKER"
fi
```

**警告**：`--replace` 是 `bounded-section-replace` 動作（per [#150 rule](../../rules/append-vs-modify.md)）。必顯示 diff preview，使用者確認後才 PATCH。 R4 強制 `--scope`/`--section` 避免「忘記講動作範圍 = 全 comment overwrite」silent footgun。

#### Mode: `--prepend-note`

```bash
EDIT_MARKER=$(python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" emit-audit-marker edit mode=prepend-note)
NEW_BODY="> ⚠️ **Edit $(date +%Y-%m-%d)**: $REASON

---

$(cat $BACKUP_FILE)

$EDIT_MARKER"

# Append R5 override audit marker if applicable
if [ "$OVERRIDE_USER_CONTENT" = "true" ]; then
    OVERRIDE_MARKER=$(python3 "$PLUGIN_ROOT/scripts/idd-edit-helper.py" emit-audit-marker override mode=prepend-note reason="$REASON")
    NEW_BODY="$NEW_BODY

$OVERRIDE_MARKER"
fi
```

### Step 5: Preview + confirm

```
=== Preview (new body, mode: $MODE) ===
{首 40 行 + "..."}
===

Confirm edit? (y/n)
```

使用 ask the user directly and wait for the answer。預設 NO（破壞性動作）。

### Step 6: Execute PATCH

> **Scrub level**：`$SCRUB_LEVEL` 依 [`rules/privacy-scrubbing.md`](../../rules/privacy-scrubbing.md) 解析（repo visibility → tier；#226 rollout 慣例），互動情境預設 `warn`。

**關鍵**：用 `-F body=@file`（不是 `-f body=""`）避免 backtick / 多行字串的 escape bug。

```bash
TMP_BODY_FILE="/tmp/idd-edit-new-${COMMENT_ID}.md"
echo "$NEW_BODY" > "$TMP_BODY_FILE"

# #273：comment surgery 進 egress 網 — 原 raw `gh api` PATCH 完全繞過所有網
# （#226 rollout 的 tracked-separately 欠帳，於此結清）。
SCRUB_LEVEL="${SCRUB_LEVEL:-warn}"   # 依 rules/privacy-scrubbing.md 解析（repo tier；互動預設 warn，#226 慣例）
bash "$PLUGIN_ROOT/scripts/gh-egress.sh" edit-comment "$COMMENT_ID" \
    --repo "$REPO" --body-file "$TMP_BODY_FILE" --scrub-attested "$SCRUB_LEVEL"
EGRESS_RC=$?
rm "$TMP_BODY_FILE"
if [ "$EGRESS_RC" -ge 10 ]; then
    # wrapper refusal band（#227）— per-comment 分類消費 band（10–15）：
    # 記錄 + warn-continue（#158 語意 (i) 同款）。wrapper 已對本 target 印明確 stderr。
    EGRESS_REFUSED_TARGETS+=("comment:$COMMENT_ID rc=$EGRESS_RC")
    continue
elif [ "$EGRESS_RC" -ne 0 ]; then
    # 0 < rc < 10 = gh 自身錯誤（auth / network），非 refusal — 誠實分流，不進 refused 桶
    echo "✗ gh api PATCH failed for comment:$COMMENT_ID (rc=$EGRESS_RC, gh 自身碼) — skip this target" >&2
    continue
fi
```

### Step 7: Verify edit + report

```bash
# Re-fetch 確認
UPDATED=$(gh api repos/$REPO/issues/comments/$COMMENT_ID --jq '.body' | head -5)
echo "✓ Comment updated"
echo "  URL: $(gh api repos/$REPO/issues/comments/$COMMENT_ID --jq '.html_url')"
echo "  Backup: $BACKUP_FILE"
echo "  First 5 lines of new body: $UPDATED"
```

## Metadata Marker

每次 edit 在 body 加 HTML comment：

```html
<!-- idd:edit mode=<mode> date=<date> [backup=<path>] -->
```

多次 edit 會 **append 多個 marker**（不覆蓋前次），形成 edit history。

## 使用範例

### 補既有 comment 的圖片說明（自己發的 comment,whole-comment scope）

```
/idd-edit comment:4241327867 --replace \
  --scope whole-comment \
  --body-file=/tmp/new-implementation-summary.md \
  --reason="依新 skill 規則補圖下方資料/統計/結論說明"
```

### 修 typo（單 section replace）

```
/idd-edit #18 --last --append \
  --body="修正：上一段 frac_p<.05=57.5% 應為 56.3%（重跑後更新）" \
  --reason="p-value 計算誤差"
```

### 修 Diagnosis comment 內某 ### 區段（自己發的 comment）

```
/idd-edit comment:4530594011 --replace \
  --section="### Strategy" \
  --body-file=/tmp/new-strategy.md \
  --reason="重新拆 Block A → B 依賴順序"
```

### 標記 comment 已過時（errata flow,自己發的 comment）

```
/idd-edit comment:4241327867 --prepend-note \
  --reason="See errata at https://github.com/.../issuecomment-4241609713 — Holm 校正後結論不同"
```

### Errata 修別人發的 comment（需顯式 override）

R5 強制非 OWNER 非 bot comment 必須 explicit consent。 `/idd-comment --type=errata` auto-call 在 R5 refuse 時印 helpful message,指引你手動加 flag:

```
/idd-edit comment:9999999 --prepend-note \
  --override-user-content \
  --reason="errata clarification per IDD discipline — see new errata at <URL>"
```

Audit marker `<!-- idd:edit override-user-content date=... reason="..." -->` 自動 append 到 body 留 audit trail。

## 鐵律

- **原 body 必 backup**：存到 `/tmp/idd-edit-backup/` 保留 7 天（或 session 結束）
- **Preview 必 show**：即使是 `--append` 也要 show 最終 body 讓使用者確認
- **`-F body=@file` 不是 `-f body=""`**：避免 backtick escape（`gh api` 會把 heredoc 裡的 backtick escape 成 `\`）
- **Metadata marker 不覆蓋**：每次 edit 加新 marker，保留 history
- **`--replace` 預設 confirm = NO**：破壞性動作不自動 yes
- **Log 每次 edit**：顯示 URL 讓使用者能立即 verify
- **`--body-file` path safety（#155）**：helper **canonicalize（`os.path.realpath`）後拒絕** sensitive system paths（`/etc` `/var` `/sys` `/proc` `/private/etc|var`）+ credential dirs（`.ssh` `.aws` `.gnupg` `.kube` `.docker`），含 `//etc` / `/tmp/../etc` / symlink / relative-traversal bypass vectors → exit 5 refuse。Escape hatch：`IDD_EDIT_HELPER_ALLOW_UNSAFE_BODY_FILE=1`（須自審 reason）。合法 repo / `/tmp` / `$HOME/Developer` 路徑照常讀。Preview gate 仍是最後一道防線。

## 與 idd-comment 的配合

**errata flow**（idd-comment --type=errata 會自動 trigger 這裡）：

```
使用者 /idd-comment #NNN --type=errata --target-comment=XXX --body="..."
  ↓
idd-comment 建立 errata comment
  ↓
idd-comment 自動 call: /idd-edit comment:XXX --prepend-note --reason="See errata at <URL>"
  ↓
Target comment 頂部加警示「⚠️ See errata below」
```

## Backup 管理

```bash
# 列出所有 backup
ls -la /tmp/idd-edit-backup/

# 回復某次 edit (set REPO=owner/repo first)
# （災難復原配方**刻意**走 raw gh api、不經 egress 網 — 還原的是先前已公開發佈
#   的內容，wrapper refusal 不應阻擋緊急回復；#273 接線範圍是 Step 6 正常路徑）
gh api "repos/$REPO/issues/comments/<id>" \
    -X PATCH \
    -F body=@/tmp/idd-edit-backup/comment-<id>-<timestamp>.md
```

backup 檔案命名：`comment-<id>-<unix-timestamp>.md`，方便 time-series 追溯。

## Next Step

Edit 後通常不需要後續 skill。如果是修 diagnosis comment，可能要重跑 `/idd-verify`。
如果是 errata flow，由 `/idd-comment` 統一 orchestrate。

## SKILL↔helper Contract（#163）

本 SKILL 的 bash 與 `scripts/idd-edit-helper.py` 之間的變數契約由 **`scripts/tests/idd-edit-contract/`** 靜態鎖定：SKILL fenced bash 內消費的每個大寫 `$VAR` 必有出處 —（a）SKILL block 內賦值、（b）helper `emit_assignment` / `TARGETS` emit（**helper 源碼即 source of truth**，本節不重列變數清單）、（c）環境 allowlist（`PLUGIN_ROOT`、`IDD_CALLER` #161 等，明文列於 checker）。此層封殺 #154 R1 B1（`$APPEND_BODY`）/ B2（`$GITHUB_REPO`）的「fixtures 全綠、production 壞掉」class。

**掃描邊界**：只掃 fenced bash blocks（heredoc 在內 — B1 就住在 heredoc）；single-quote 不展開造成的 false positive 由 allowlist 消化；loop 結構 class（R2 H7）不在此層 — 由 `scripts/tests/idd-edit/` fixture 14 的 prose 契約覆蓋。編輯本 SKILL 引入新變數時：在 block 內賦值、或經 helper emit、或（僅環境變數）進 checker allowlist — 三者皆非會被 suite 擋下。

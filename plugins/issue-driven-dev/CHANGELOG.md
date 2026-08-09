# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.102.2] - 2026-08-01

### Added

- **Deep Research light integration (#277, ruling b, PR #283)** — users were inventing their own ordering (research after plan) and treating research vs implement as substitutes; zero docs existed. idd-diagnose gains a non-binding pointer (the #111 superpowers hand-off shape: pure suggestion, no presence check, no dependency) when the diagnosis's quality depends on facts outside the repo, with trigger examples and counter-examples; output flows back via `/idd-comment --type note` (summary + link, never full text — #116) so external research enters the audit trail. Canonical order stated where both misconceptions lived: research attaches AT diagnose, and research/implement are different phases' work. usecase-routing scenario 32 + internal-corpus vs external-world boundary table (`idd-find` / `idd-ask` / Deep Research). Deep integration stays a recorded residue until a plugin-dependable primitive exists. Verify on substitute basis (disclosed).

## [2.102.1] - 2026-08-01

### Added

- **Reopen / resume path (#278, PR #282)** — the lifecycle docs only described the one-way street; the legitimate change-of-mind case ("judged not-worth-doing at close time, later matters") had no canonical path. idd-close gains close's dual operation: reopen-vs-new-issue criteria table (same Expected → reopen; morphed need → new issue `Refs` old; broken upstream artifact → #200's re-baseline, explicitly out of path), resume point decided by the closing summary's WHY (premise changed → re-diagnose; pure deferral → implement), old summary untouched (append-only; reopen = note + `idd-update` rollback + optional prepend-note marker), cross-reference against auto-close-trap recovery. usecase-routing scenario 31. From a real user exchange (verbatim preserved, third party pseudonymized). Verify on substitute basis (Fable session; disclosed in the verify comment).

## [2.102.0] - 2026-07-27

### Added

- **Path Map (#276 Phase 2, PR #280)** — `docs/workflows.md` gains `## Path Flowchart`: a mermaid graph whose spine mirrors the Path Selection Decision Tree and whose legend subgraphs carry every off-spine family (all 36 catalog paths). `scripts/generate-path-map.py` renders it deterministically to the wiki [Path-Map](https://github.com/PsychQuant/issue-driven-development/wiki/Path-Map) page; drift-guard `path-map-sync` locks freshness (byte-diff), coverage (a new path missing from the map goes red), and discovery (README pointer). The maintainer's daily-reference navigation ruling ("不然我也會搞不清楚") realized.
- **`edit-comment` egress verb (#273, PR #281)** — comment-PATCH surgery enters the nets. idd-edit's Step-6 raw `gh api` PATCH was the #226 rollout's "tracked separately" whitelist debt and bypassed EVERY net; the new verb dispatches the PATCH with the full scan pipeline applied, idd-edit's batch loop classifies wrapper rc>=10 into an `EGRESS_REFUSED` bucket (warn-continue; dual-bucket outcome report; final exit stays 4 — per-comment classification consumes the band, the aggregate exit does not adopt it). Diagnosis correction recorded on the issue: the filed symptom (unobservable exit 13) sat on top of the deeper bypass.

### Fixed

- **Empty-body guard (#275, PR #281)** — a provided-but-empty body sailed through every net (they all inspect content, none inspected existence) and, on edit's overwrite semantics, wiped the target body (live incident 2026-07-22). New guard: stripped-empty refuses on all verbs, edit/edit-comment floor at 10 stripped chars; wrapper-origin exit **15** (the issue's suggested exit 5 would break the #227 rc<10-is-gh invariant); `--allow-empty-body` explicit-intent escape.
- **Skill-description contract (#276 Phase 1, PR #279)** — `idd-plan`'s frontmatter description (the only surface read at skill-selection time) now names its diagnosis precondition; 4 sibling skills gain the house pattern; drift-guard `skill-description-contract` (RED 8 → GREEN).

### Tests

- 2 new suites (`skill-description-contract`, `path-map-sync`) + extensions (gh-egress 84, idd-edit 37, rollout 28); aggregator 42 suites, 0 fail. The #163 contract layer caught this release's own `$SCRUB_LEVEL` provenance gap on first sweep — shipped-then-immediately-useful.

## [Unreleased]

## [2.103.0] - 2026-08-07

### Fixed

- **`idd-comment --type=reply` 不再自行拼 perspective-writer 的規則路徑。** R4 段原本
  寫死 `.claude/rules/correspondence-<person>.md` 並做存在性檢查，只有存在才轉交。
  上游在 3.0.0 之後把規則位置改成有三個來源的解析順序（subject 目錄 / skill-packaged /
  legacy 單檔）＋ redirect placeholder 跟隨，該寫死路徑因此在多數新式 workspace 都找不到
  ——什麼都不傳、上游回 `status=generic`、產出未校準的 reply，**而規則就在旁邊**。
  實測於一個改用 skill-packaged 規則的 workspace：該路徑不存在，校準完全失效。
- 現在只轉交 `recipient`，由上游的 resolve 決定位置（需 perspective-writer ≥ 4.2.0）。
  **本 repo 不複述解析順序** —— 那會在第二個地方養一份會漂移的副本，而跨 repo 的漂移
  沒有任何檢查抓得到。

### Added

- **`MIN_PW_CONTRACT=4.2.0` 版本地板**，比較走 `sort -V`（semver-aware）。契約明令不可
  字面比較：`2.11.0` 在字串序裡排在 `2.9.2` 之前，`4.10.0` 排在 `4.2.0` 之前。
- **讀回 status header 並揭露**（上游 3.1.0 起為 SHALL）。`status=generic` 時必須告訴
  使用者「本次未套用對象規則」。該草稿讀起來完全正常、與已校準的無法用檢視分辨，
  header 是唯一訊號；不消費它等於這個失敗模式不存在。

### Notes

- **版本不足時 degrade 而非拒絕。** soft integration 的既有姿態是「缺席也能用」；把它
  變硬會讓沒升級的使用者連 reply 都發不出來，而現況只是少了校準。
- **誠實邊界**：`status=generic` 無法區分「該對象本來就沒有規則」（首次通信，正常）與
  「有規則但沒拿到」（真問題）——上游回傳同一個值，是其 #6 明列的 known residual。
  揭露文字因此只能中性陳述，不暗示出錯。


### Fixed

- **`idd-plan` advertised no diagnosis precondition, so AIs routed users around `idd-diagnose` (#276, Phase 1)** — a user's AI told them to skip `/idd-diagnose` and run `/idd-plan` directly; following that advice hits `idd-plan`'s hard abort. The advice was *correct on the information the AI could see*. The plan↔diagnose ordering lived on three surfaces, and the only one readable at routing time was silent about it: `docs/workflows.md` `P-plan-gated` (never auto-loaded), `skills/idd-plan/SKILL.md` Step 0 hard abort (loads only *after* the skill is already chosen), and the frontmatter `description` — the sole input to the choice — which named no precondition and positioned the skill purely relative to `idd-implement`. Combined with an effort-minimizing read of "plan" as a superset of "diagnose", the mis-route was structural, not incidental. `idd-plan`'s description now states the precondition **and the remedy** (`run /idd-diagnose #N first`), so a mis-routing AI is handed the correct next step rather than merely a warning it will learn to avoid. `README.md`'s skill row was reworded off the tier-spectrum vocabulary ("sits between Simple and Spectra") onto user vocabulary (when you reach it, what happens if you don't). The hard abort itself is unchanged — implementation stays the source of truth; this closes the docs/metadata gap around it.
- **Four sibling skills off the frontmatter house pattern** — measurement during planning found the defect was family-wide, not a one-file slip (diagnosis had predicted one): `idd-clarify` (no `Use when` / `防止的失敗`), `idd-comment` (no `Use when` — it had the semantic equivalent, "用於…時", but not at the position an AI scans), `idd-all-chain` and `idd-report` (no `防止的失敗`). All five are fixed together per the #129 shared-abstraction contract and the #44 lesson that fixing only the triggering member costs a second close.

### Added

- **`skill-description-contract` drift-guard suite** — the forcing function the convention never had. Iterates every `skills/*/` and asserts, per skill: the frontmatter carries a non-empty `description` (A1), which states when to reach for the skill (A2, `Use when`) and what failure it prevents (A3, `防止的失敗`); skills in an explicit `DIAGNOSIS_DEPENDENT` allowlist must additionally name the diagnosis precondition (A4). New skills are covered by construction — the glob picks them up, so shipping one without the house pattern is immediately RED. Two limits are documented in the suite header rather than papered over: it asserts **presence, not quality** (`Use when: 需要時` would pass — prose depth stays review's job, same stance as `docs-catalog-sync`), and A4 is an explicit list rather than derived, because the obvious derivation ("any skill whose body tells the user to run `/idd-diagnose` first") false-positives on `idd-close`, where that string is a meeting-deliverable fallback and not close's own precondition (close gates on verify).

### Tests

- New suite `skill-description-contract`, 56 assertions. TDD-verified both directions: RED at exactly 8 failures against the pre-fix tree (`idd-plan`×3, `idd-clarify`×2, `idd-comment`/`idd-all-chain`/`idd-report`×1 each), GREEN 56/0 after; anti-placebo pass reverted `idd-plan` alone and confirmed exactly its 3 assertions flip back while the other 53 hold (the #119 placebo-gate failure class). The allowlist also self-guards — a renamed or deleted `DIAGNOSIS_DEPENDENT` entry fails loudly instead of silently asserting nothing. Aggregator 41 suites, 0 fail.

### Notes

- #276 stays **open**: this is Phase 1 only. Phase 2 — generating a wiki workflow flowchart from `docs/workflows.md` so the 31 paths are legible without reading the catalog — is deliberately unbundled. It has three open design questions (parse contract, push mechanism, how to render 31 paths) and writes to a second git repo, so binding the root-cause fix to it would leave the mis-routing shipping meanwhile.

## [2.101.0] - 2026-07-19

### Added

- **Reply layer-3 third-party payload tier floor (#272, Spectra `add-reply-thirdparty-tier-floor`)** — closes the #269 verify DA-3 gap: `--type=reply` is the only type mandating third-party verbatim reproduction, yet `SCRUB_LEVEL` is repo-visibility-keyed, so the characteristic case (third-party words posted to the user's OWN repo) resolves to WARN/LIGHT and never ENFORCE. Proportionality analysis: layers 1–2 (comment URL / issue-body) re-quote content already on this repo's remote — zero new exposure, tier default kept; **layer 3 (user-pasted external text) is the one channel where NEW third-party verbatim content first reaches the remote** — so the floor binds layer 3 only. Three-piece contract: (1) `rules/privacy-scrubbing.md` new normative section — LIGHT does not apply to `points-from=user-pasted` replies regardless of visibility; minimum WARN + explicit user confirmation; unattended contexts refuse to post (no human present to confirm); (2) SKILL R1 — attended AskUserQuestion confirm (with redact option) / unattended refuse, replacing v2.100.0's necessary-but-insufficient "heightened self-review" prose; (3) `gh-egress.sh` mechanical net item 4 (3→4, the separate change the rules file requires): body carrying both `type=reply` and `points-from=user-pasted` marker tokens at attested `light` → exit 13 (attestation band — the level is invalid for this payload, the body needs no redaction). Matches IDD's OWN structured metadata marker tokens only — zero semantic content matching, net boundary discipline unchanged. Marker-less bodies bypass by construction: the SKILL confirm is the primary gate, the wrapper is belt-and-suspenders.

### Tests

- gh-egress suite +3 (tier-floor refuse at light / dispatch at warn / layer-1-2 unaffected — 60 assertions); idd-comment-reply suite +6 (SKILL floor clauses + rules section anchors — 33 assertions). Aggregator 40 suites, 0 fail.

## [2.100.0] - 2026-07-18

### Added

- **`/idd-comment --type=reply` — human-facing point-by-point reply (#269, Spectra `add-idd-comment-reply-type`)** — a seventh comment type for correspondence written *to a human collaborator* (a review author, an advisor), not for the audit trail. Every prior type is audit-facing; `reply` is the recipient-facing one. Structure: each of the counterpart's points quoted **verbatim** as a blockquote → what changed and where (file / section / theorem) → an anchor to the evidencing commit / PR / merge SHA → an honest per-point status, closing with an overall state line. Required flag `--points-from` resolves through a three-layer chain (explicit comment URL → default issue-body Original-text blockquote → user-pasted fallback); paraphrasing the counterpart's own words is forbidden. A **verify-before-claim** gate (same family as `idd-close`'s Step 1.6 semantic gate) refuses to mark a point resolved without evidence found via `git log --grep "#N"` / merged-PR state — unevidenced points stay `open`/`pending`. **perspective-writer soft integration**: `check-plugin-presence.sh perspective-writer perspective-writer` present → the anchored draft is calibrated through `perspective-writer:perspective-writer` for voice / recipient tone; absent → a one-line notice with the two install commands is printed and the structurally-complete draft is posted anyway (graceful degrade, NO install-time dependency — the deliberate opposite of the superpowers hard-dependency, because calibration is an enhancement, not a canonical-process substitute). Ordering invariant: referent anchoring (verbatim quotes, verify-before-claim, SHAs/refs) completes **before** calibration, and calibration must not alter anchored facts. `reply` is additive to closing summaries — it never substitutes for one. Egress unchanged (gh-egress choke-point + scrub/mention attestation). Motivated by the #141 6-point review-reply that took two rounds of verbal steering to shape.

### Tests

- New drift-guard suite `idd-comment-reply` (19 assertions locking the SKILL contract: type-table + Step-2 required-field row, reply template + metadata marker, three-layer points source + verbatim ban, verify-before-claim gate, presence-check coordinates + both degrade install literals + no-install-dependency clause, anchoring-precedes-calibration invariant, additive-audit posture, and the docs-catalog `reply` entry). Aggregator 40 suites, 0 fail.

### Related

- Depends on the standalone perspective-writer marketplace extraction (PsychQuant/psychquant-claude-plugins#116 — `PsychQuant/perspective-writer` v2.10.0) so the degrade notice's install command is meaningful to public IDD users. The perspective-writer-side EXTERNAL-CONSUMER CONTRACT for a programmatic calibrate-draft entry is tracked separately (PsychQuant/perspective-writer#1); this change depends only on presence-check + graceful degrade.

## [2.99.1] - 2026-07-18

### Fixed

- **README stale pins + docs catalog drift (#267)** — README carried three `gpt-5.5` pins (skill / dependency / prerequisites tables) plus a stale "vendored codex-call, three-tier degrade" claim, all invisible to the drift-guards; docs/workflows.md + skill-dimensions.md lacked idd-find / idd-ask (and idd-config, a pre-#122 legacy gap). Backfilled to v2.99 reality: five new path entries, three matrix rows, D12 4th member. Via PR #268.

### Tests

- **Guard-net expansion (systemic prevention, both directions)** — `model-generation-sync` refutes now cover README + both catalog docs (31 assertions; the widened net immediately caught two pins the manual pass missed), and the new `docs-catalog-sync` suite requires every `skills/*/` directory name to appear in a catalog doc — the #122 root cause (no forcing function for backfill) is now test-detectable. 38 suites, 0 fail.

## [2.99.0] - 2026-07-18

### Added

- **`/idd-ask` — grounded QA over the issue corpus (#72, Spectra `idd-ask-skill`)** — the surfacing family's 4th member, mirroring `/spectra-ask`: question → decide-to-search gate (greetings/meta skip; bug-shaped questions NEVER trigger diagnose — at most a one-line `/idd-issue` pointer) → retrieval delegating `idd-find`'s search backend (the family's never-rebuild-a-read-only-query rule, first applied between primitives) → full-text read of top-N hits (default 5, `--limit` capped at 10 — the honest token-cost boundary) → grounded synthesis: first line blockquotes the question, every claim carries an issue/comment citation, source priority closed-with-PR > open > orphaned comment with conflicts surfaced not silently resolved, ending with `### Referenced Issues`. Corpus silence is reported honestly — training memory is not corpus. Read-only allowed-tools locked. First live run of the #140 fourth-member procedure: the Q3 (delegating-consumer) weak hit is recorded in `surfacing-primitives.md` with the spectra-ask isomorph judgment, as precedent for future weak-Q3 candidates. Via PR #266.

### Tests

- New drift-guard suite `idd-ask` (17 assertions: grounding contract verbatim + family obligations + discoverability surfaces); aggregator 37 suites, 0 fail.

## [2.98.0] - 2026-07-18

### Changed

- **Codex channel goes full-dependency (#264, Spectra `codex-channel-dependency`)** — user ruling: "完全依賴，跟 superpowers 一樣". The vendored `bin/codex-call` is **deleted** (divergence audit: it trailed pai 2.18.0 by four security/correctness fixes — token-exp NSNumber parse, OAuth-file umask 0o077, RFC-3986 form-encoding, post-flock re-read — so the switch is a net upgrade). Executable resolves from the pai plugin cache (`PAI_CODEX_CALL`; `MIN_PAI` bumped to **2.19.0**, the pai#22 `codexModel`/`codexEffort` contract floor — 2.18.0 would silently ignore the args). Governance resolves from codex-pro's newly-officialized EXTERNAL-CONSUMER CONTRACT (`MIN_CODEX_PRO=0.7.0`: machine-readable `defaults.json` base + global/project `profile.yaml` overlay, codex-pro#7) and is passed explicitly on all three call paths. IDD's tree now contains **zero model pins**. Dependency wiring mirrors the superpowers shape (#209): install-time `dependencies` entry, `allowCrossMarketplaceDependenciesOn`, `check-plugin-presence` pre-flight, fail-fast with a one-step install instruction, no soft fallback. Upstream shipped first: codex-pro 0.7.0 + pai 2.19.0 (both marketplaces synced).

### Tests

- `model-generation-sync` reshaped to the v2 contract: a re-vendored `bin/codex-call` is itself a failing assertion; SKILL must carry both version gates + the install instruction. RED 17/8 → GREEN 25/0; aggregator 36 suites 0 fail.

## [2.97.0] - 2026-07-17

### Added

- **Composable verification profiles (#258, Spectra `verify-profiles`)** — `idd-verify --profile <name>` (`code` default / `prose` / `academic` / config-registered custom) switches the (lens set, DA focus, input-source default, freshness) four-tuple; new canonical `references/verify-profiles.md` is the single source both ensemble backends consume. New input sources `--file <path>` / `--dir <path>` (mutually exclusive with git sources; git worktree optional — posting target still config-resolved). File-mode freshness gate: SHA-256 snapshot before dispatch, re-hash before verdict, mismatch refuses (the #228 gate's non-git equivalent, never silently exempted). Custom profiles via config `verify_profiles` (built-in wins on collision; unknown `--profile` fails loud). `code` stays byte-identical (verbatim drift-guard lock). Via cluster PR #261.
- **`/idd-find` — surfacing-only semantic lookup (#139, Spectra `idd-find-skill`)** — free-text query → GitHub search relevance over the **open+closed** corpus; hits overlaid with IDD phase, open-PR ref, and Closing-Summary presence (archaeology signal). Read-only (allowed-tools locked), filter flags rejected with an idd-list redirect, v1 honesty line (lexical relevance disclosed every run; embedding stays residue), empty results degrade honestly. Usecase-routing scenario 29. Via cluster PR #263.
- **Dashboard comment contract (#133)** — new `references/dashboard-comment.md`: one human-facing narrative snapshot per issue (`<!-- idd:dashboard -->` marker + current-state/Blocking/what-you-should-do/last-updated-by template), updates bound to **phase transitions only** (≤5 per lifecycle — the #116 fatigue class is the design constraint), explicit division of labor vs body Current Status. All four lifecycle SKILLs wired at their transition point. Via cluster PR #262.
- **`idd-report --rollup` (#134)** — cross-issue human triage view consuming the dashboard contract (marker-located, O(1) comment per issue): need-attention-this-week / in-progress / stalled >14d / recently-closed 7d, with #86 registry owner mapping (display-only). **Pull-only invariant**: snapshot-only, never writes back, never notifies (locked into the drift-guard). Via cluster PR #262.
- **`sdd_bias` config switch (#252, Spectra `sdd-bias-switch`)** — opt-in `"high"` reroutes a complexity hard-gate hit from Plan to `Spectra via hard-gate (sdd_bias)` (v2.50 ` via ` suffix convention); absent/default/invalid stay byte-identical Plan (absent-safe silent degrade). Acts only at the hard-gate exit — Layer 2 qualification, Layer P, and the Simple default untouched. Via cluster PR #260.
- **Layer V unattended deferred-record (#120)** — registry literal `unattended-auto-Step-3.4-layerV-deferred`; when Layer V triggers under unattended mode the auto-proceed now appends a structured `#### Layer V Deferred Record` (V1/V4 + catch-up command) to the Diagnosis comment, and idd-all Phase 6 Action-items aggregates it (second scan source: comments; #137 isomorph). Attended paths unchanged. Via cluster PR #260.
- **Surfacing-primitives family doc (#140)** — new `references/surfacing-primitives.md`: D12 axis (Surfacing vs Lifecycle), the two-way iron rule (primitives never smuggle state writes; lifecycle skills delegate read-only queries), 4th-member boilerplate checklist and three-question review gate. Via cluster PR #263.

### Changed

- **Model-generation sync (#251)** — live probe confirmed `gpt-5.6-sol` xhigh; the codex generation is now pinned in exactly ONE place (`bin/codex-call` default, `gpt-5.5` → `gpt-5.6-sol`). idd-verify's codex invocations inherit the default (explicit `--model` dropped); all SKILL/reference prose generation-neutral (`gpt-5.x`); idd-route candidate renamed `codex-xhigh` with an append-only stats migration note. New drift-guard `model-generation-sync` (19 assertions) locks the single-pin contract. Via cluster PR #261.
- **Docs path catalog completed to v2.96 reality (#122)** — `docs/workflows.md` gains P-meeting / P-batch-drain / P-discussions-intake / P-clarify-audit, decision-tree Q1.5 meeting branch + hard-gate note, idd-clarify rows in both matrices; stale enforce-Sup footnote replaced. `docs/skill-dimensions.md` D12 slot realized post-merge. Via PR #259.

### Tests

- 5 new drift-guard suites (`verify-profiles`, `model-generation-sync`, `dashboard-comment`, `idd-find`, `layerv-deferred`) + extensions to `complexity-hard-gate`; aggregator now 36 suites, 0 fail.

## [2.96.0] - 2026-07-13

### Changed

- **gh-egress refusal exit-code band ≥10 (#227)** — wrapper-origin codes decouple from gh's native space: 10=privacy net, 11=mention net, 12=unscannable body-file, 13=attestation missing/invalid, 14=usage/malformed args. Invariant: the wrapper never exits <10 on its own; any rc<10 is gh's code flowing through `exec` — unattended callers split "gate refusal → fix content" from "gh failure → fix auth" on `$?` alone. Tests re-anchored + a gh-native-passthrough guard (stub gh exit 4 surfaces as 4). Via cluster PR #256.
- **Unified python3 content-net scan (#225)** — one python3 parser replaces the jq/no-jq dual path whose results diverged per machine (a secret path under `mcpServers[].env` dispatched on jq machines, refused on no-jq ones). Taxonomy: projects keys ∪ path-shaped string values under sensitive key names (`key|token|secret|credential|password|auth|env`); public tool paths stay un-flagged. python3 absent / parse failure fails CLOSED to the bash-only wide net. Via cluster PR #256.
- **gh-egress Phase 2 rollout (#226)** — every executable comment/edit call site in idd-comment, idd-diagnose, idd-implement, idd-verify, idd-close and idd-update now dispatches through `scripts/gh-egress.sh` with `--scrub-attested` (+ `--mention-attested` where mentions occur) — the #117 mention net and privacy nets are mechanically enforced on the comment channel, not just prose discipline. New drift-guard `gh-egress-rollout/` (24 assertions: wrapper presence + verbatim refutes of every pre-rollout raw call line). Via cluster PR #256.
- **idd-edit batch × R5 semantics (#158)** — mixed-OWNER batches now use per-comment refuse + continue (decided scenario-C option i): the R5 author-gate refuse records the target and continues instead of killing the whole batch mid-loop. New Step 7.5 batch outcome report (`edited/refused` counts + highlighted `✗ REFUSED` rows with the override hint); exit contract 0 iff no refusals, 4 otherwise (single-target degenerate-equivalent). `--override-user-content` codified as all-targets + shared reason. Fixture 14 (8 prose-contract checks) joins the idd-edit suite (31/31). Via PR #257.

## [2.95.0] - 2026-07-11

### Added

- **Discussions intake bridge (#221)** — GitHub Discussions (Q&A / Ideas) are a real intake channel IDD was blind to (che-ical-mcp discussion 105: an entire bug lifecycle invisible to `idd-list`). `idd-list --discussions` (**opt-in**, Step 2.7): `hasDiscussionsEnabled` probe (disabled / query failure → one-line skip, never aborts) → GraphQL fetch (first 50) → filter (Q&A/Ideas ∧ `answerChosenAt: null`) → dedup (any issue referencing the URL) → dedicated `Discussions (actionable)` block with `→ /idd-issue --from-discussion <url>` next-steps. `idd-issue --from-discussion <url|number>` (Step 1.7): seeds the draft with `## Provenance` (URL + author + verbatim blockquote of the opening post), flows through the unchanged pipeline, then drafts a back-reference reply — **draft-and-confirm; unattended never posts**. **Cardinal rule: never auto-file** — the bridge surfaces, the human judges. Contract + GraphQL templates single-sourced in `references/discussions-intake.md`. Spectra change `discussions-intake-bridge`; drift-guard `discussions-intake/` (30 assertions). Via PR #255.
- **idd-verify diff-freshness gate (#228)** — `FROZEN_SHA` recorded at diff-freeze (PR head oid in PR mode); new Step 2.9 compares it against current HEAD before merge/aggregate — mismatch **refuses the aggregate** and requires re-freeze + a delta round (DA-CRIT-1 live-incident handling, now mechanical). Normative discipline: no mid-verify commits; fixes accumulate to round end. Drift-guard `verify-diff-freshness/` (10 assertions). Via PR #253.
- **IDD_CALLER registry (#161)** — `references/idd-caller-registry.md` codifies the cross-skill env-var convention (5 current values, reader contract `fetched_by`, unset fallback `idd-skill`, deliberately-informal validation). Drift-guard `idd-caller-registry/` does a **dynamic tree sweep**: any future `IDD_CALLER=` value without a registry row turns RED — the review surface #154's silent 6th value lacked. Via PR #254.

## [2.94.0] - 2026-07-10

### Added

- **Selective git auto-tag (#85)** — IDD now tags two high-value milestones so you can jump back to a stable checkpoint with `git checkout` instead of hunting commit hashes: `idd-issue` tags `idd-{N}-baseline` at the local default-branch HEAD (the rollback anchor = where main was when the issue opened, Step 3.6), and `idd-verify` tags `idd-{N}-verified` at the Aggregate-PASS snapshot (review-ready, Step 4.5; cluster-aware, tags each ref'd `#N`). Only these two points are tagged — no `diagnose`/`plan`/`implement` tags — so the tag namespace stays clean (phase-level tagging stays manual by design). New config `auto_tag` (`enabled` **default-ON**, opt-out via `enabled: false`; `baseline_format` / `verified_format` / `push_remote`), documented in `references/config-protocol.md` with an explicit repo-wide-side-effect note (tag creation includes a `git push`). Tagging is **idempotent** (existing tag → skip; re-runs never re-tag) and **graceful-skip** on any push failure (fork / no-permission / rejected → warn + continue, never aborts the workflow). New drift-guard `scripts/tests/auto-tag/test.sh` (27 assertions, RED→GREEN). Via PR #250. Motivated by `PsychQuantHsu/psychophysical_representations#30` (an 8-phase rewrite that proved manual milestone tags are a near-zero-cost checkpoint handle).

## [2.93.1] - 2026-07-09

### Added

- **Collaborator identity registry in idd-config (#86)** — an optional `collaborators[]` config field so IDD can resolve a person's alias / email / display-name → their GitHub `@login` **without guessing** (the hard rule from `rules/tagging-collaborators.md`). `github_login` is required (charset `A-Za-z0-9-`); `role` / `aliases` / `email` optional. **PII boundary**: `email` is personally-identifiable → private/gitignored config layer only, never committed/public, and `idd-config validate` emits a PII reminder when it sees one. `rules/tagging-collaborators.md` gains **Step 2.5**: consult the registry *first* as an accelerator (resolves nicknames / romanizations / student IDs the raw API list can't) — but a hit is still **existence-verified via `gh api users/<login>`** before any mention (the table can go stale), and a miss falls through to the Step 3 API fuzzy-match. `idd-config validate` checks `github_login` format, globally-unique `aliases`, and the PII reminder. New drift-guard `scripts/tests/collaborators-schema/test.sh` (12 assertions). Via PR #247.
- **Discussion-metadata helper for idd-issue (#141 + #142)** — new **Step 3.5** surfaces GitHub sidebar metadata (assignee / label / milestone) for discussion-type issues (advisor briefing / review-feedback / awaiting-decision). A deliberately **Lean-v1** slice: detection via `--discussion` flag + a **default-off**, config-opt-in body heuristic (`discussion_metadata_heuristic`) so standard bug/feature issues are never disturbed; assignee resolved via the #86 registry; label `discussion` (config-overridable `discussion_label`); milestone time-bound-gated. **Surface-only contract**: attended → `AskUserQuestion` per sub-step; **unattended → never auto-sets outward-facing metadata** (surfaces a "suggested (not applied)" block instead). `blocked-by` native-relationship suggestion is documented-deferred (Lean-v1). #142 hardens the label path against blind `--add-label` (GitHub can silently auto-create a default-white label): `label_exists()` pre-add existence check (exact match), verify-by-read after create, and a cache-lag hint. New drift-guard `scripts/tests/discussion-metadata/test.sh` (14 assertions). Via PR #248.

## [2.93.0] - 2026-07-08

Reshape Plan / pre-implementation tier — Cluster C (#129 #57 #111), delivered via the `reshape-plan-preimpl-tier` Spectra change (PR #249). Three ratified decisions designed together because #129 and #57 both alter `idd-diagnose` Step 3.5 routing.

### Added

- **`meeting` first-class issue type (#57)** — meeting-first routing: a deterministic `type=meeting` field is evaluated **before** the Layer 1 disqualifier / Layer V / Spectra / #129 hard gate / Layer P (`idd-diagnose` Step 3.4 short-circuit + Step 3.5 first step). Meeting issues get a Phase A/B/C deliberation Strategy (agenda / decision points / action items) instead of the code-centric Files & Changes, an `idd-plan` skip-chain (no `/idd-implement` TDD loop), and a **self-contained `idd-close` gate**: `type=meeting` bypasses the generic checklist gate and instead scans the authoritative meeting deliverable (latest `## Meeting Plan` Phase C → fallback to the diagnose `### Strategy` Phase C → block on neither), each action item requiring a `[x]`/`[~]`/`[-]` disposition; closing = decision→action mapping, no `/idd-verify`. New spec `openspec/specs/meeting-issue-type/`; drift-guard `scripts/tests/meeting-issue-type/` (37 assertions).
- **Complexity hard gate (#129)** — a MUST-trigger escalation to Plan when a change touches **≥5 files of one interdependent concept OR a shared abstraction** (data structure / helper interface / constants used by many callers). Layered *above* Layer P, escalate-only; the Simple default is preserved (no over-trigger flip). Wording keys on "interdependent concept" rather than bare file count so N unrelated single-file edits don't falsely escalate. New spec `openspec/specs/complexity-hard-gate/`; drift-guard `scripts/tests/complexity-hard-gate/` (44 assertions).

### Changed

- **superpowers pre-implementation hand-off (#111)** — a README IDD ↔ superpowers stage-mapping table (idd-issue / brainstorming / writing-plans / idd-implement / idd-verify / idd-close, marking verify ensemble + close audit trail as IDD-only) plus a **non-binding** `idd-issue` Step 5 pointer (design-heavy issues print `→ 若要先 brainstorm 對齊方向: superpowers:brainstorming`; the skill does not auto-invoke). No self-built `idd-brainstorm`/`idd-write-plan` skill — delegating to the superpowers hard dependency, per `deep-integration-over-hardcode`. Spec `openspec/specs/superpowers-integration/` extended (+8 requirements); drift-guard `scripts/tests/superpowers-staging/` (12 assertions, incl. a "pointer ≠ delegation" invariant).

Verified across 5 rounds of 6-AI adversarial ensemble review (routing-doc drift → stale normative artifacts → meeting-gate self-contained redesign replacing a leaky whitelist bolt-on → full Spectra-omission sweep → operational meeting-gate defects). Drift-guards lock the mechanisms, not just canonical strings.

## [2.92.1] - 2026-07-06

Hotfix for a load-breaking regression in 2.92.0.

### Fixed

- **`parallel-ai-agents` install-time dependency pointed at the wrong marketplace.** 2.92.0 (#219) promoted `parallel-ai-agents` to an install-time hard dependency but declared its `marketplace` as `psychquant-claude-plugins`, where the plugin does not exist — it ships from its own `parallel-ai-agents` marketplace (`PsychQuant/parallel-ai-agents`). Dependency resolution failed at load time, so the whole `issue-driven-dev` plugin reported `failed to load` and every `/idd-*` skill silently disappeared on reload. Corrected both `plugin.json` `dependencies[].marketplace` and the marketplace-root `allowCrossMarketplaceDependenciesOn` allowlist to `parallel-ai-agents`.

## [2.92.0] - 2026-07-06

Batch drain release — 23 issues verified/closed through 16 merged PRs (#223, #229-#243), driven end-to-end by `/idd-all` multi-issue batch mode（本 plugin 的最大規模 dogfood）。

### Added
- **unattended-contract**（#123/#222/#211, PR #238）：state-file 訊號（`.claude/.idd/state/unattended.json`，TTL 24h）+ `lib/unattended-state.sh` + `references/unattended-contract.md`；TTY heuristic 廢除（harness 恆真）；idd-all/chain 依賴 early gates（superpowers hard、spectra Phase 3b.0 hard）
- **gh-egress unconditional @-mention net**（#117, PR #229）：escape-or-attest 契約、`--mention-attested` flag、entity-encoded/短格式/URL-span 邊界；tagging rule 掃描改 unconditional
- **idd-close Step 6.3 doc-sync sweep**（#220, PR #239）：case-insensitive README*/CLAUDE.md 枚舉 + staleness 判定 + update-or-surface
- **測試聚合器 + GitHub Actions CI**（#217, PR #234）：`run-all-tests.sh`（timeout watchdog、fail-tail surfacing）+ `tests.yml`；21 suites
- **idd-list blocked-state awareness**（#84, PR #240）：actionable/blocked 分組 + 全 blocked banner
- **config Mechanism 3.5 submodule 路由**（#162, PR #235）：`lib/resolve-submodule-route.sh`、`submodules: auto|off`、never-silent
- **check-plugin-presence enabled-state 偵測**（#212, PR #232）：installed-but-disabled → exit 3 + enable 指令
- **monorepo host plugin 消歧**（#68, PR #242）：`lib/resolve-plugin-candidates.sh` cwd-specificity 排序
- **assert-helpers 安全 helper 對**（#188, PR #233）：eval-content ban + `assert_output_grep`/`refute_output_grep`
- 新測試 suites：git-attributes、bridge-path、doc-sync-sweep、unattended-state、submodule-routing、resolve-plugin-candidates、check-diagnosis-readiness（#61）、run-all-tests-self、assert-helpers — 12 → 21 suites

### Changed
- **pai 升 install-time dependency + vendored fork 刪除**（#219, PR #237）：`dependencies` 增列 `parallel-ai-agents@psychquant-claude-plugins`；idd-verify Tier 鏈 3→2（canonical → manual）
- **idd-verify DA sequenced-spawn**（#130, PR #237）：Tier-3 manual 的 DA 改 coordinator 序列 spawn，polling/sentinel 機制退場（#119 R2 socket-crash 窗消滅；live 對照 17min → 8.5min）
- **spectra-archive-post-ic flag 分離**（#172, PR #236）：`--force-linked-issue`（authoritative, existence-checked）vs `--linked-issue`（消歧, membership-checked）；empty-set escape hatch 移除
- worktree 公約統一於 managed helper（#169, PR #243）；bridge state 遷移至 `.claude/.idd/state/bridge.json`（#199, PR #231）
- `.gitattributes` line-ending 政策（#216, PR #223）+ merge-completeness fixtures 環境自足（#224, PR #230）

### Audit records（comment-only deliverables）
- #210 套件綁定 vs deep-integration 判準（7符合/1例外/2已收載體）；#215 rules 歸位（12/12 留原位）

### Fixed
- #187（duplicate of #186）、#222（TTY 恆真誤判 attended session）

## [Unreleased]

### Changed

- **BREAKING — superpowers becomes a hard install-time dependency; TDD / bug-RCA / pre-completion disciplines delegate to it (#209, v2.90.0)** — `plugin.json` now declares `dependencies: [{name: superpowers, marketplace: claude-plugins-official}]` (auto-installed when installing this plugin; unversioned — the official marketplace publishes no `{name}--v{version}` tag line to constrain against) and the root `marketplace.json` allowlists `claude-plugins-official` via `allowCrossMarketplaceDependenciesOn`. Three delegation sites replace IDD's built-in process narratives with the canonical superpowers skills: `idd-implement` Step 3 TDD loop → `superpowers:test-driven-development`, `idd-implement` Step 5b pre-completion check → `superpowers:verification-before-completion`, `idd-diagnose` bug root-cause framework → `superpowers:systematic-debugging`. IDD keeps its issue-anchored wrapper discipline (commit `Refs #N`, scope guard, Diagnosis Report / Implementation Complete formats). `check-plugin-presence.sh` gains an optional third argument for skill-level pre-flight (highest installed version via `sort -V`, mirroring the pai D1 resolution; skill-name traversal-hardened; 15-assertion fixture suite at `scripts/tests/check-plugin-presence/`). On a missing plugin or missing skill the delegation site **aborts** with the one-step install command (`claude plugin install superpowers@claude-plugins-official`) — no vendored fallback, no silent degrade (owner's hard-dependency ruling, #209 Clarity row 1). Keep list untouched: idd-verify ensemble (pai canonical), worktree isolation, planning. Requires Claude Code v2.1.110+ (dependency resolution) / v2.1.143+ (transitive enable). NEW dev-only project rule `.claude/rules/deep-integration-over-hardcode.md` codifies the「深度整合 >> hard-coded」criteria chain with the pai and superpowers exemplars. Spectra change `idd-depend-on-superpowers`.
- **idd-verify now depends on parallel-ai-agents' canonical ensemble engine (#207)** — per the owner's direct-dependency ruling (recorded verbatim on pai#20), the workflow backend resolves through a three-tier chain: (1) the **installed pai engine** (plugin-cache discovery, `sort -V` highest, version gate `>= 2.18.0` — the start of the `agentModel` + STABLE external-consumer contract; a pre-contract engine would silently drop `agentModel` and reintroduce #205, so it is never used), configured via `profile:'custom'` with the four IDD lenses (focus text identical to the vendored `LENSES`), the DA refutation focus, a DATA_GUARD-prefixed `contextBlock` (double-wrapped by pai's own sentinel machinery), `diffFile`, IDD's own vendored `codexCallPath`, and the resolved `IDD_AGENT_MODEL` as `agentModel`; (2) the now-**FROZEN vendored fork** as fallback (banner added — new features go upstream to pai); (3) manual fan-out. Notice + Engine lines disclose the resolved backend and, for canonical, the pai version and `stats.dispatchModel`. Ships safely before pai 2.18.0 is installed — the chain simply keeps using the fallback until the canonical engine lights up. Spectra change `idd-verify-depend-on-pai-engine`; interface defined in pai#20's officialized contract.

### Added

- **User-facing rule injection — SessionStart hook + canonical rule promotion (#214, v2.91.0)** — the commit issue-reference discipline (#213) now reaches plugin USERS, not just this repo's maintainer sessions. NEW `rules/commit-issue-reference.md` is the user-facing canonical (four iron rules; the dev-layer copy shrinks to a ≤10-line distillation pointing back — no parallel full texts, per the deep-integration anti-duplication criterion). NEW `hooks/hooks.json` + `hooks/session-start-commit-rule.sh` inject a ≤5-line static distillation into every session (the only ambient channel that covers manual commits outside skills — plugin-root CLAUDE.md never loads into project context); the line ceiling and token alignment with the canonical file are hard-locked by the NEW drift-guard suite `scripts/tests/session-start-commit-rule/` (22 assertions). `idd-implement` / `idd-all` commit sections gain skill-scope pointers. The layering criterion itself (beneficiary axis: user-behavior rules ship with the plugin, maintainer-decision rules stay dev-only) is documented as a dev-layer rule for the full re-homing sweep tracked in #215. Spectra change `rules-layering-user-injection`.
- **Explicit dispatch model for all verify fan-outs — default `opus` (#205)** — every ensemble agent dispatch now carries an explicit Claude model instead of inheriting the session's main-loop model (which, on high-tier sessions, burned 563k–1,092k subagent tokens per verify round and killed a lens agent at a session limit mid-run). `ensemble-workflow.js` resolves `AGENT_MODEL` from the new `args.agentModel` (whitelist `sonnet|opus|haiku|fable`, absent/invalid → `opus` as a legacy-caller backstop) and passes `model: AGENT_MODEL` at all 3 `agent()` sites (4 lens reviewers, the codex-runner Bash-agent, devil's-advocate); the return value now includes `dispatchModel`. `idd-verify` SKILL.md gains a pre-engine resolution step: `IDD_AGENT_MODEL` env var overrides, unset → `opus`, invalid → **abort with a usage error** (fail-loud; a typo'd override must not silently dispatch on a different tier). All 5 manual fan-out `Agent()` templates, the Step 2.5b retry spawn, and the `team` engine carry the same explicit model; master-report Engine lines disclose it (`model: ${AGENT_MODEL}`). The rule applies uniformly across the plugin's other fan-outs (verify round caught the first literal-grep inventory as structurally blind to prose-described dispatch): `idd-diagnose`'s #182 parallel fan-out and `references/parallel-orchestration.md` now require the same explicit model, and the vendored `spectra-archive` / `spectra-audit` / `spectra-apply` reference copies get doc-only alignment (that tree is a third-party reference, not in this plugin's execution cycle — the canonical rule lives in idd-verify). Both layers fail loudly on an explicitly invalid value (skill: `exit 64`; workflow: `throw` before any dispatch); only an absent `agentModel` falls back to `opus`. **Model routing confirmed live** (run `wf_6c1d8ee6-5f3`): a claude-fable-5 session dispatching with `agentModel:'opus'` produced six agent transcripts all recording `claude-opus-4-8` — a genuine tier downgrade, and the returned `dispatchModel` (now preferred by the Engine disclosure line) matches what actually ran. Directionality caveat documented: the default only lowers burn when the session tier is above opus; sub-opus sessions should set `IDD_AGENT_MODEL=sonnet|haiku` explicitly. Codex's gpt-5.5 side is exempt by design (cross-model lens) — only the driving agent is pinned. Spectra change `agent-dispatch-model-default`; tracking sibling: parallel-ai-agents#20.

- **Privacy-scrubbing gate — Phase 1 (#202)** — a repo-aware privacy gate now runs before GitHub issue egress. Detection is **LLM semantic self-review** (no maintained regex denylist / name-detector — design D1); enforcement is a single deterministic choke-point wrapper **`scripts/gh-egress.sh`** (design D2) that all egress routes through instead of raw `gh issue create/comment/edit`. The wrapper (a) **refuses dispatch without a `--scrub-attested <enforce|warn|light>` attestation** (Open Question Q1 resolved: per-call required flag whose value is the resolved repo-visibility strictness — not an env var), and (b) runs a tiny mechanical last-resort net catching **only 2 zero-tolerance literal items** — an absolute `/Users/<name>` home path and verbatim `~/.claude.json` content — with no semantic pattern matching. Strictness is three-level: third-party → **ENFORCE** (block-with-diff, never silent auto-redact — D4), own-public → **WARN**, private → **LIGHT**, driven by folding **`isPrivate`** into the existing `gh repo view --json isFork,parent,viewerPermission` call (D3, zero extra round-trip; resolves the push-permission proxy residue from `add-third-party-clone-setup/design.md:145`). NEW shared policy rule **`rules/privacy-scrubbing.md`** (sibling to `tagging-collaborators.md`) is the contract home. **Phase 1 retrofits `idd-issue` only** (highest-risk authoring path — NEW Step 0.6 gate + every create/comment/edit site incl. the multi-finding Stage 4 dispatch routed through the wrapper); the other 11 egress sites are Phase 2 follow-up (spec covers them, implementation deferred). `sanitize_source_label` (#75) is byte-for-byte unchanged — privacy scrubbing is a new semantic layer on top. Fixture test suite `scripts/tests/gh-egress/` (19 assertions) covers attestation enforcement, the mechanical net, non-over-matching (placeholder / legitimate / semantic-only bodies pass), and byte-preserved pass-through. Spectra change `add-privacy-scrubbing-gate`.
- **Third-party clone setup (#192)** — `idd-issue` Step 0.5.E now detects clones of repos you neither own nor can push to (hybrid: owner-mismatch pre-filter + `viewerPermission` folded into the existing `gh repo view`, ordered fork E2 → third-party E-TP → E1) and offers a 3-option routing (upstream w/ public-visibility warning / your own tracking repo via `--target`, never auto-created / local-only). Third-party config defaults to `pr_policy: never` and is kept out of the upstream via `.git/info/exclude` (never the tracked `.gitignore`). `idd-config init` and `idd-all` Phase 0.5 follow suit; `config-protocol.md` documents the detection + config-placement matrix.
- **`scripts/git-ignore-block.sh`** — shared idempotent, marker-delimited git ignore-block writer (direction=exclude → `.git/info/exclude`; direction=re-include → `.gitignore` parent-dir carve-out chain) with a fixture test suite. (#192)

### Changed

- **Stage 4.5 (#55) jsonl carve-out refactored onto `git-ignore-block.sh`** — behavior-equivalent (identical `git check-ignore` results) with a one-time migration of the pre-#192 old-format block; block format moves to BEGIN/END sentinels. (#192)
- **Stage 4.5 gate suppresses the "Add carve-out to `.gitignore`" option in third-party clones** (#193) — the run log stays local-only rather than writing into a repo you don't own.

### Fixed

- `git-ignore-block.sh`: abort instead of delete-to-EOF when a BEGIN sentinel is present without its END; `mktemp` instead of a predictable temp file; valueless-option arg-parse guard. (#192 verify findings)
- **macOS/BSD sed portability** — the origin-parsing `sed` used a lazy quantifier `[^/]+?` that is a hard RE error on BSD/macOS sed, silently breaking IDD target resolution (and the new third-party detection) on macOS first-run. Replaced with a POSIX two-step expression across all 6 call sites (idd-issue, idd-config, idd-all, idd-clarify, config-protocol). (#192 verify)
- `git-ignore-block.sh`: `--target` allowlist — refuse any target whose basename isn't `.gitignore` or `exclude`, so the shared primitive can't be aimed at an executable path like `.git/hooks/pre-commit`. (#194)
- **Config write-back / walk-up unified on `.claude/.idd/local.json`** — every runnable config reader and writer across the idd-* skills now resolves new-path-first with legacy fallback (were inconsistently split: writers on the new path, several readers legacy-only — a split-brain caught in verify). Writers migrated: `idd-issue` Step 0.5.E F, `idd-config init`, `idd-verify` no-config write (E-TP already did). Readers migrated: `idd-issue` Step 0.5.B, `idd-all` Step 0.2, `idd-clarify` Step 2 walk-up, `idd-list` cluster_leader, `idd-config` show/validate. This also fixes a latent #192 gap (E-TP's new-path config was invisible to idd-issue's own legacy-only walk-up → re-detected every run). Legacy `issue-driven-dev.local.json` still resolves. (#195)
- `idd-all` Phase 0.5: third-party detection is now computed lazily inside the `absent` branch, so explicit `pr_policy: always/never` (and `--pr`/`--no-pr`) no longer pay the `gh api user` + `viewerPermission` probe. (#196)

## [2.86.0] - 2026-06-20

### Added

- **Choice-First Decision Rendering doctrine** ([#190](https://github.com/PsychQuant/issue-driven-development/issues/190), PR [#191](https://github.com/PsychQuant/issue-driven-development/pull/191)): a cross-skill doctrine — at any decision / clarification point where an `idd-*` skill needs human input AND the option space is enumerable, the skill SHALL render `AskUserQuestion` candidate choices (recommended option first) rather than asking the human to articulate the answer in free-text. Free-text is a named-exception fallback permitted ONLY when the option space is genuinely open (the AI cannot enumerate plausible candidates), and the skill SHALL state why it could not enumerate. The normative generalization of the NSQL Confirmation Protocol's "Read-Only for Humans" principle.
  - `MANIFESTO.md`: NEW "Choice-first decision rendering（人挑，不要人寫）" sub-section under the "Human-in-the-loop: IDD 即 NSQL Confirmation Protocol" section.
  - `idd-diagnose` SKILL.md: Step 3.4 Layer V D.1 refactored to **reference** the doctrine as the single source of truth (the vagueness-clarification instance) instead of re-specifying the choice-vs-free-text rule; Step 4 Stage 1 gains a normative note applying the doctrine to stakeholder-decision surfacing.
  - NEW spec capability `choice-first-decision-rendering` (1 requirement / 6 scenarios incl. unattended auto-proceed via the skill's existing non-blocking default, scope-excludes-pure-informational-output, and Layer-V-D.1-as-instance).
  - Surfaced by the #190 incident: an `idd-diagnose` batch wrap-up prose-listed 4 stakeholder decisions instead of rendering them as choices; user feedback "需要 clarify 的部分，與其要我說，不如給我幾個選擇我比較確定". Design aligned via `spectra-discuss` (attended, 3 decisions). Adversarial verify (PR #191) caught + fixed a P1 — the unattended clause mis-described Layer V's `proceed anyway` default as "the recommended option" (wrong when max_score ≥ 5, where the recommended option is human-requiring).

## [2.85.2] - 2026-06-15

### Fixed

- **`process-attachments.sh` `check`/`verify` silently PASS on a corrupt `_manifest.json`** ([#189](https://github.com/PsychQuant/issue-driven-development/issues/189), follow-up from #186): an unparseable manifest (e.g. git merge-conflict markers — the manifest is git-tracked) was read as "0 files / all present" and returned exit 0. `check` swallowed the jq parse error (`2>/dev/null | … || true`) → empty `KNOWN` → false "up-to-date"; `verify` read the manifest through a process-substitution (`< <(jq … 2>/dev/null)`) whose exit status never propagated → `MISSING=0` → false "all present". **`verify` is `idd-close`'s Step 1.4 gate**, so a corrupt manifest could let a close through with broken attachment references. Same failure class as #186 (a failure swallowed into a success), relocated to the manifest-read side.
  - Fix: new `assert_manifest_valid()` helper (loud `✗ Manifest is corrupt or malformed` + exit 2, same data-layer-failure semantics as #186's fetch guard), invoked in both `check` and `verify` right after their no-manifest branches, before the manifest is trusted. `download` is unaffected — it rebuilds the manifest rather than reading an existing one.
  - The guard validates **shape** (`jq -e 'type=="object" and (.files|type)=="array"'`), not just parseability (verify DA): bare `jq empty` would pass a **0-byte file** (truncated/interrupted write), whitespace, `null`, `[1,2,3]`, or `{"foo":1}` — which then re-trigger the same swallowers one rung down on `.files[]`, the identical false-PASS class. The shape check fires on anything that isn't a JSON object carrying a `files` array (exactly what `download`'s `jq -n` always builds → zero regression); it deliberately does NOT validate per-file fields (deferred residue). Caller exit-code tables (idd-implement Step 1.2 / idd-verify Step 1.5 / idd-close Step 1.4) gain the exit-2 row.
  - Tests: extends `scripts/tests/process-attachments/test.sh` to 21 assertions (corrupt-manifest loud-fail for `check`+`verify`, **0-byte + schemaless loud-fail**, valid-manifest regression guard). Live-verified: a merge-conflict manifest and a 0-byte manifest both went from exit 0 "all present" → exit 2.

## [2.85.1] - 2026-06-10

### Fixed

- **`process-attachments.sh` silently dies on zero-attachment issues** ([#186](https://github.com/PsychQuant/issue-driven-development/issues/186); duplicate #185 merged in): `detect_urls()` was a single `gh | jq | grep | sort` pipeline — zero attachment URLs made grep exit 1, `pipefail` propagated it, and `set -e` killed the script at the caller's `URLS=$(detect_urls)` assignment, **before** the empty-manifest branch. Violated the Step 1.5 contract ("no attachments → write empty manifest, exit 0") at **all three call sites** (download L130 + both check paths L178/L188), so every zero-attachment issue (most issues) got a false exit 1, no `_manifest.json`, no output — and every downstream attachment check repeatedly mis-warned. Hit independently by two sessions on the same day (che-ical-mcp#154, collaboration_su_ying_huang#26).
  - Fix splits fetch from filter in `detect_urls()` with **explicit** `|| return 2` propagation — explicitly NOT errexit-reliant, because `$(...)` subshells don't inherit errexit by default (`inherit_errexit` is opt-in since bash 4.4), so a set-e-based fetch guard would silently downgrade a gh outage into a fake "no attachments" empty manifest. The asymmetry is the contract: fetch failure (gh/jq) stays **loud** (non-zero, no manifest); grep zero-match is a legitimate empty result (`|| true`).
  - **NEW `scripts/tests/process-attachments/test.sh`** — first gh-stub (PATH-prepend) test in this repo; 11 assertions covering all three call sites, with-attachment regression guard, and the loud-failure contract (gh failure must NOT produce an empty manifest).

## [2.85.0] - 2026-06-04

### Added

- **Concurrent-session tree-lock — asymmetric escalation** ([#183](https://github.com/PsychQuant/issue-driven-development/issues/183), Spectra change `concurrent-session-tree-lock`): closes FM-1 (N concurrent IDD sessions sharing one working tree → branch parking, same-file WIP mixing, `git status` races — the ai_martech 2026-06-03 incident). Converged design (spectra-discuss): **lock-based asymmetric escalation (Option D)** — the first session holds the shared tree for free, later sessions detect the lock and isolate *themselves*.
  - **Scope = cross-terminal** (resolved at verify, see below): isolation holds between IDD sessions in **separate terminals / `claude` instances** (the actual incident); same-instance sub-agent concurrency is the already-deferred "Case A" (`worktree-isolation.md`).
  - **NEW `plugins/issue-driven-dev/scripts/idd-tree-lock.sh`**: `acquire` / `release` / `holder` / `reclaim-stale` over a `.claude/.idd/tree-lock` **file created atomically with `set -C`** (noclobber — create-with-content in one step; stale reclaim `mv`s the file aside so one racer wins). The lock records **`$PPID`** — the persistent harness shell (stable across an instance's Bash calls, dead once the instance exits), **not** the helper's ephemeral `$$`. Reclaims **by PID liveness** (`kill -0`), never by "is the holder done?" — the idle≠done lesson; heartbeat/mtime-TTL backs up an unverifiable PID (a *fresh* lock is held, a *stale* one reclaimable). Self-adds the lock to `.gitignore` (per-machine state must never be committed). Exit 0 / 3 held-by-live-other / 4 fail-open / 2 usage. Audit-hardened: `pid > 0` validation before `kill -0` (rejects the `kill -0 0` group-probe wedge), sanitized holder id, holder-scoped release.
  - **NEW `plugins/issue-driven-dev/scripts/tests/idd-tree-lock/test.sh`**: 8 falsifiable fixtures using **real killable background processes** as holders (never the always-alive test-runner pid), incl. the regression that the recorded pid outlives the helper subprocess, the fresh-unreadable-lock-is-held window, and the planted-`pid=0` wedge.
  - **`idd-implement` Step 0.4** (before path resolution): `acquire` → exit 0 stay on main (zero worktree tax, convention preserved) / exit 3 self-escalate via `idd-worktree.sh create <N>` into an isolated worktree+branch (never waits for the holder) / exit 4 **fail-open** (stay on main + visible warning, never blocks — the lock is a convenience, #184 is the correctness backstop).
  - **`idd-close` Step 6.8**: holder-scoped best-effort lock release (idempotent; absent helper / not-holder / no-lock → silent no-op). A crashed session's stale lock is reclaimed by the next `acquire`.
  - Promotes the `references/worktree-isolation.md` + `references/pr-flow.md` concurrent-session guidance from **advisory** ("prefer a worktree") to the lock-driven **normative** mechanism. Companion to the #184 merge-completeness gate (escalated sessions branch+merge → the FM-2 orphan defense is required, not optional).
  - Scope: FM-1 only. Not cross-machine locking (a working tree is local); not a multi-session orchestration/scheduling model (#183 residue).
  - **Design honesty trail**: the first implementation cut was a **no-op** — it recorded the helper's own ephemeral `$$`, so a second concurrent session always reclaimed the lock and escalation never fired. The 5-AI `/idd-verify` caught it (only the Devil's Advocate; the other lenses reached PASS via green fixtures / fail-open / reclaim-self-healing — all of which presuppose the lock has a function). The fixtures hid it because they passed an explicit always-alive pid. Rescoped to `$PPID`/cross-terminal, switched to an atomic noclobber-file lock, fixed the fixtures to use real killable holders, and corrected the spec's acceptance criterion (which had baked the wrong abstraction).

## [2.84.0] - 2026-06-04

### Added

- **`idd-close` Step 1.55 — merge-completeness gate** ([#184](https://github.com/PsychQuant/issue-driven-development/issues/184)): detects fix commits that live on an issue's branch but never landed in `origin/<default>` — the orphan-on-partial-merge failure mode that Step 1.5's "is the PR merged?" check is blind to (real incident: ai_martech #1066, a crash fix on a cluster branch that PR-merged a *partial* version, leaking a live crash to a 5-company shared `main`). `git branch --merged` misses it (post-merge sha differs) and so does PR "merged" status (the merge was partial).
  - **NEW `plugins/issue-driven-dev/scripts/check-merge-completeness.sh`**: runs `git cherry origin/<default> <branch>` for patch-id-absent candidates, then **content-verifies each by line presence** — are the commit's added lines present in the baseline's version of the files it touched? This filters the **squash-merge false positive** (squash rewrites every commit's patch-id, so `git cherry` alone flags everything) *without* the cherry-pick 3-way conflict that mis-flagged fully-landed branches where a file was touched by >1 commit (the common TDD shape — #184 verify DA-2). Inputs resolve to commit SHAs at entry via `git rev-parse --verify --end-of-options` — so the gate accepts a head SHA (not just a branch name) and is immune to git-option-injection from a crafted branch name. Exit codes: 0 clean / 3 genuine orphans / 4 skip / 2 usage.
  - **NEW `plugins/issue-driven-dev/scripts/tests/merge-completeness/test.sh`**: 6 falsifiable fixtures (genuine-orphan / squash-content-present NOT flagged / no-branch skip / partial-merge orphan / **same-file-squash NOT flagged** (DA-2 regression) / **SHA-after-branch-deleted flagged** (DA-1 regression)), sourcing the #156 shared `assert-helpers.sh`. The fixtures are the executable spec for the content-verify.
  - **DA-1 fix — branch resolution by `headRefOid`**: `idd-close` runs *after* merge, when the feature branch is typically gone (GitHub auto-delete-on-merge / `git branch -d` / a cross-clone closer who never had it). Step 1.55 resolves the branch via the merged PR's **`headRefOid`** (a commit SHA that stays resolvable) rather than a perishable branch name — otherwise the partial-merge orphan it targets would silently skip. Every skip now prints a **visible note** ("skipped" must not look like "ran clean").
  - **Step 1.55 is warn-only** — orphans trigger an AskUserQuestion (close anyway / abort + land via `git cherry-pick` / mis-detection), **not** a hard refuse, because line-presence is best-effort (cannot see a dropped pure-deletion; an added line could coincidentally appear elsewhere). Direct-commit-path issues (no feature branch) skip with a visible note. `merge_completeness_gate` added to the Step 0.5 Bootstrap TaskList.
  - Scope: `idd-close` only. The same gate for `idd-verify` PR-mode and #183's worktree isolation are tracked separately (#184 residue / #183).

## [2.83.0] - 2026-06-04

### Added

- **Conflict-class parallel-orchestration discipline + `idd-all` multi-issue batch mode** ([#182](https://github.com/PsychQuant/issue-driven-development/issues/182), via Spectra change `idd-all-batch`): a discipline for safely draining a backlog of independent issues, layered onto existing `idd-diagnose` + `idd-all` (per #182's own Non-Goal — **not** a new top-level skill). The honest scope split is the whole point of the design (see below).
  - **NEW `plugins/issue-driven-dev/references/parallel-orchestration.md`** — the conflict-class discipline + taxonomy brain. The A–E taxonomy: `A_parallel_safe` / `B_resource_serialize` (single-writer DB / serial upload / queue, serialized *per named resource*) / `C_shared_module_coord` (shared submodule) / `D_diagnose_first` (read before bucketing) / `E_verified_close` (cheap close), plus the same-file-group rule and the audit lenses. **Honest scope (critical)**: the doc draws a hard line between what is *real today* — the read-only parallel-diagnose fan-out (Workflow tool) — and what is *deferred* — concurrent **stateful** lanes (within-window agent teams is `## Deferred: Case A` in `worktree-isolation.md`; `TeamCreate` was abandoned by `idd-verify` after #47/#52). The taxonomy is a **forward-looking safety contract** for when you parallelize manually (separate sessions / worktrees) or when a real concurrent-lane primitive lands — it does **not** claim any skill auto-parallelizes stateful work.
  - **NEW `### Conflict Class` Diagnosis field** (`idd-diagnose`): emits one of the five keys (`B`/`C` must name the shared resource); consumed by `idd-all` multi-issue mode. Absent/unparseable → defaults to `D_diagnose_first`, **surfaced** (never silent, never a parallel default). Follows `.claude/rules/attribute-assessment.md` adversary discipline.
  - **NEW opt-in parallel-diagnose fan-out** in `idd-diagnose` — the one half that genuinely runs concurrently today: for a root cause spanning N independent subsystems, fan out one read-only investigator per subsystem (Workflow tool) + a synthesis agent citing file refs from ≥2 legs. Single-agent stays the default.
  - **`idd-all` multi-issue batch mode** (`idd-all #a #b #c`): a conflict-class-**ordered sequential** backlog drain — orders by the discipline (`E`/`D` first, same-resource `B`/`C` adjacent, same-file grouped, `A` unconstrained), runs each through the normal pipeline one at a time, optionally worktree-isolating `A` for later manual parallelism. Sequential by design; stops at verified.
  - `references/usecase-routing.md` row 27 + decision-tree Note updated to route to `idd-all #a #b #c` (retires the earlier "no built-in bulk-solve" note). **Note the "batch" overload**: `idd-diagnose #a #b #c` batch mode and `idd-all #a #b #c` batch mode are both *sequential*.
  - **Design honesty trail**: the change initially proposed a standalone parallel `/idd-all-batch` orchestrator skill; the 6-AI verify ensemble (Devil's Advocate, #182 R1) caught that its spec froze a `SHALL` on a concurrency mechanism (`agent-teams`) that does not exist as a primitive. Rescoped to this discipline-layered-on-`idd-all` form rather than ship an unimplementable contract.

## [2.82.0] - 2026-06-02

### Added

- **North-star tracker SOP + shared idd-list tracker-phase display** ([#179](https://github.com/PsychQuant/issue-driven-development/issues/179), via Spectra change `north-star-tracker-sop`): a first-class convention for an **ordered, progressively-emerging multi-stage roadmap** — the gap between `--bundle-mode` (which files all children upfront) and milestone-first (#83, which is a flat unordered grouping).
  - **NEW `plugins/issue-driven-dev/references/north-star-tracker.md`**: a tracker issue labeled `north-star` carries a `## Roadmap` checklist where an UNFILED stage is a plain bullet and a FILED stage is `- [x] Stage N: … → #M` — the presence/absence of the `#M` reference is the emerged-vs-not state, so the roadmap grows stage by stage (file-on-start) without the upfront-all-children constraint. Includes the 2×2 multi-issue-structure design space placing north-star (ordered + progressive) against #83 (flat) and #81 (ordered + upfront) — complementary, not merged.
  - **`idd-list` tracker-phase display**: an open issue with a tracker label (`north-star`/`epic`) now shows `[tracking]` (plus roadmap progress `<filed>/<total> stages` when a `## Roadmap` is parseable; `<filed>` = checked AND carrying an `#<number>`) instead of `(no phase)` and a misleading `/idd-update` suggestion. Malformed/absent roadmap degrades gracefully to plain `tracking`. This fix is **shared** — it also covers the milestone-tracked epics of #83, so #83 need not re-implement it.
  - `references/bundle-flags.md` gains a cross-reference to the progressive alternative. **Deferred** (rule-of-three): an `idd-issue --stage-of <tracker>` flag — today there is one real case (`PsychQuant/che-transport-mcp#7`), so the SOP works with a manual tracker edit for now.

## [2.81.0] - 2026-06-01

### Added

- **`idd-edit` runtime enforcement wired onto the Python helper** ([#154](https://github.com/PsychQuant/issue-driven-development/issues/154), completes the #154→#155 saga): `idd-edit`/SKILL.md now invokes `python3 "$CLAUDE_PLUGIN_ROOT/scripts/idd-edit-helper.py" <subcmd>` at its enforcement points (parse-args R4 gate / validate-target R5 gate / section-replace / emit-audit-marker) instead of the inline bash that was non-convergent over 3 verify rounds. The R4 (scope) + R5 (author) gates, `--body-file` path safety, and HTML-comment audit-marker escaping are now enforced by the #155 layer.
  - `idd-comment`/SKILL.md gains the **errata-flow integration**: an errata note auto-calls `/idd-edit --prepend-note`, and on a user-authored (non-OWNER) target the R5 gate refuses with exit 4 + a helpful hint to re-run with `--override-user-content` (per the #154 Q4 decision — refuse-with-message, not auto-override, honoring IC_R007 user-authored-intent).
  - **Fixed a stale, now-false security claim** in idd-edit/SKILL.md that said the helper "不限制路徑 / `--body-file=/etc/passwd` will be read into the comment body" — the #155 Python helper *does* refuse it (realpath-canonicalize then component-aware prefix check, exit 5). The prose now documents the real path-safety + the `IDD_EDIT_HELPER_ALLOW_UNSAFE_BODY_FILE=1` escape hatch.
  - Verified: the SKILL→helper invocation contract smoke-tests correctly (R4→3, scope→0, body-file→5, marker→0), the 23 adversarial fixtures stay green, and the #156 grep-separator lint passes. SKILL.md prose imported from the preserved `idd/154-edit-runtime` audit branch (main hadn't drifted) and swapped bash→python3.

## [2.80.0] - 2026-06-01

### Added

- **`idd-edit` runtime-enforcement helper — Python layer** ([#155](https://github.com/PsychQuant/issue-driven-development/issues/155), unblocks [#154](https://github.com/PsychQuant/issue-driven-development/issues/154)): the `/idd-edit` strict flag-parsing + enforcement logic was attempted in bash over 3 rounds (R1/R2/R3 on PR #159) and each round introduced new bugs — fix-velocity decayed 91% → 55% → ~40%, R3 ending in a **5-way reviewer confluence on a `--body-file` path-bypass class** (`//etc`, `/tmp/../etc`, symlinks, relative traversal). Bash was empirically non-convergent for this load, so #154 was escalated to #155 to pick a layer; the user ratified **Python**.
  - **NEW `plugins/issue-driven-dev/scripts/idd-edit-helper.py`** (stdlib-only) — reproduces the bash helper's interface + exit-code contract (`0` ok / `2` usage / `3` R4 scope gate / `4` R5 author gate / `5` --body-file refused) but eliminates all 6 R1–R3 bug classes **by construction**: a deterministic flag parser (missing-value / next-`--`-eats-value / eq-form / numeric-id all handled), `--body-file` path safety via **`os.path.realpath` canonicalize-first then component-aware prefix check** (the bypass vectors that defeated bash R3 — `//etc/passwd`, `/tmp/../etc/passwd`, `../../etc/passwd`, symlinks into refused dirs — are all refused; `/etcetera` is not false-positived), R4 scope gate, R5 author check (mock honored **only** under `IDD_EDIT_HELPER_TEST_MODE=1` so production can't be spoofed), `html`-based audit-marker escaping (no bash back-reference traps), and level-aware section replacement.
  - **NEW test suite** `scripts/tests/idd-edit/` — the 23 adversarial fixtures from the audit branch (preserved on `idd/154-edit-runtime`) now run against the Python helper via the runner; **23/23 green**. Independently re-verified, plus an out-of-fixture adversarial sweep of the path-bypass class. The new runner also passes the #156 grep-separator lint.
  - **Scope**: this ships the *layer* (#155). Wiring it into `idd-edit`/`idd-comment` SKILL.md (replacing the inline bash) is #154, now unblocked — and the 9 adversarial fixtures there can source `lib/assert-helpers.sh` (#156).

## [2.79.0] - 2026-06-01

### Added

- **Shared test-assertion lib + grep-separator lint** ([#156](https://github.com/PsychQuant/issue-driven-development/issues/156)): structurally closes the `grep <opts> "$var"`-missing-`--` bug class (point-fixed in #154 / #160) instead of chasing instances.
  - **NEW `plugins/issue-driven-dev/scripts/lib/assert-helpers.sh`** — one home for the assertion helpers the test runners had each inlined: `pass`/`fail`, value-comparison (`assert_eq`/`assert_exit`), command-success (`require`/`refute`/`assert_true`), filesystem (`assert_file_exists`/`assert_file_absent`), `print_summary`, and the class-closing **`assert_grep`/`refute_grep`** which bake in `grep -F -- "$needle"` — a `--`-prefixed needle (e.g. `--state closed`) can no longer be misparsed as a flag, by construction.
  - **NEW `plugins/issue-driven-dev/scripts/lint-grep-separator.sh`** — tripwire that scans tracked `*.sh` for a needle-position bare-var grep missing `--` (exit 1 on violation; `# lint-ok: grep-sep` escape hatch for file-arg false positives).
  - **Migrated** the 3 plugin test runners: `idd-worktree` (sourced the lib — it was the de-facto template), `check-closed-without-summary` (→ `require`/`refute`/`assert_grep`). `pr-body-autoclose-guard` is a file *scanner* (not an assertion runner), so force-fitting it to the lib would have destroyed its per-line diagnostics — it got in-place `--` hardening on its 2 regex greps instead (deliberate scope refinement of the plan's "migrate 3", on anti-over-engineering grounds).
  - **Scope honesty**: the project-level `.claude/scripts/tests/spectra-archive-post-ic/test.sh` is left as-is (already `[ = ]`-safe per #160; migrating it would force a `.claude/`→`plugins/` cross-tree source). The original #156 epic (9 idd-edit adversarial fixtures, framework choice, CI) stays deferred — the idd-edit fixtures are blocked on #154.
  - The lint's own falsifiable test caught a real `ROOT` operator-precedence bug (`A || cd X && pwd` → `pwd` ran unconditionally → `ROOT` got a second line → the lint silently scanned nothing and was always-green) — the exact happy-path-smoke-test failure mode #156 was filed to prevent.

## [2.78.1] - 2026-06-01

### Fixed

- **`idd-diagnose` Step 0.5 Clarity gate now strips fenced code before scanning** ([#181](https://github.com/PsychQuant/issue-driven-development/issues/181)): the gate grepped `^### Clarity Surface` and counted `| surfaced |` rows directly against the raw issue body, so a `### Clarity Surface` that appears **only inside a ``` code fence** — an issue that documents or illustrates the annotation format rather than carrying a real annotation block — produced a **false-positive REFUSE**. (Surfaced via dogfood: diagnosing #178, whose body illustrates the format in a fence, the gate's naive grep matched the in-fence line; it took a manual fence-parity count to confirm it was spurious.) Step 0.5 now pre-strips ``` fenced blocks into `BODY_SCAN` (a small `awk` that toggles in/out of a fence and prints only out-of-fence lines) and scans that — mirroring `idd-list` Step 3.5's `strip_fenced_code()` (#14). Inline `` `code` `` is left alone (rarer false positive, same call as idd-list). Verified with two fixtures: a fence-only `### Clarity Surface` now **PROCEEDs**, while a real (non-fenced markdown-table) annotation block still **REFUSEs** — true-positive detection is unchanged. Same naive-structural-match class as #178 (`idd-update` anchoring on `---`).

## [2.78.0] - 2026-06-01

### Changed

- **`idd-verify` Codex reviewer: `codex exec` subprocess → vendored `codex-call` HTTP wrapper** ([#147](https://github.com/PsychQuant/issue-driven-development/issues/147)): the 6th (cross-model blind-verify) reviewer no longer shells out to `codex exec --full-auto`, whose stdin/stdout pipe could interlock and hang for the full timeout. It now goes through `codex-call` — a direct HTTPS POST to chatgpt.com's codex backend (no subprocess → no pipe hang; `--max-time` is a hard ceiling the CLI didn't always honor). Distribution: **Option A (vendor)** — `codex-call` is copied verbatim into `plugins/issue-driven-dev/bin/codex-call` (an interpreted `#!/usr/bin/env swift` script — no build/notarize, just needs `swift` on PATH), so idd-verify has **zero runtime coupling** to whether `parallel-ai-agents` is installed. OAuth (`~/.codex/auth.json`) + the token-refresh lock are at fixed paths, so they stay shared across the vendored copy and upstream. Runtime dependency swaps from the `codex` CLI to `swift`.
  - All 3 call sites migrated: `ensemble-workflow.js` `codexPrompt()` (the workflow backend), plus `SKILL.md` Engine 2b (manual-fan-out background Codex) and the standalone `codex` fast-mode engine.
  - **Config drift unified**: the 3 sites had diverged (`SKILL.md` used `effort=xhigh` + `service_tier=fast`; `ensemble-workflow.js` had silently dropped to `effort=high` with no `service_tier`). All now use `effort=xhigh` + `service_tier=fast`.
  - **Latent empty-diff bug fixed (in-scope)**: `codexPrompt()` used the inline-only `dataBlock('DIFF', args.diff)` instead of the `diffSection(args)` helper the reviewer/DA lenses use — so whenever the skill passed `args.diffFile` (the documented large-diff path), `args.diff` was `undefined` and the Codex lens reviewed an **empty diff**. It now uses `diffSection(args)` (diffFile-aware). The dogfood that ungated the workflow ran with `codexEnabled=false` (5 agents), so this never surfaced.
  - **Path threading**: `codex-call` is not on a sub-agent's `$PATH`, so the skill threads its absolute path (`$CLAUDE_PLUGIN_ROOT/bin/codex-call`) as `args.codexCall` — mirroring how `parallel-ai-agents`' own workflow threads `codexCallPath` to avoid PATH fragility.
  - **No `codex exec` fallback** by design — re-introducing the subprocess would re-introduce the hang path this change removes. On `codex-call` failure (swift missing / HTTP 5xx / OAuth refresh / timeout) the lens returns the existing fail-closed INFO finding "cross-model pass incomplete" rather than silently passing.

## [2.77.2] - 2026-06-01

### Fixed

- **`idd-update` managed-zone anchor: first `---` → `## Current Status` heading** ([#178](https://github.com/PsychQuant/issue-driven-development/issues/178)): Step 5 anchored the managed zone on the **first `---`**, but `/idd-issue` parking-lot seeds place **audit blocks** (`### Clarity Surface` / `### Linked-Context Siblings`) below the first `---` with **no `## Current Status`** — so a literal "replace below first `---`" **silently destroyed** those audit blocks (the caller only saw "✓ status updated"). The `---` separator is semantically overloaded in IDD bodies (it marks both the original/audit boundary AND the audit/status boundary), so it cannot be the managed-zone anchor. Fixed by re-anchoring all 4 prose spots (design section line 67, Step 0 task line 90, Step 5, 鐵律) on the **`## Current Status` heading**: Branch A (heading present → replace from heading, incl. immediately-preceding `---`) / Branch B (no heading → append, preserving all existing content regardless of `---` count). **Strictly backward-safe** — only changes behavior for the multi-`---`-with-audit-between case (the bug); never destroys more than before. The skill's own Step 0 task already declared the correct `scope: "## Current Status"` annotation — this aligns the prose to it. Surfaced via dogfood: the `/idd-diagnose #164` Step 5 auto-call hit it on the plugin's own repo.
- Sister bug **[#181](https://github.com/PsychQuant/issue-driven-development/issues/181)** filed (not addressed here): `idd-diagnose` Step 0.5 Clarity gate greps `### Clarity Surface` without stripping code fences — the same naive-structural-match class (`idd-list` Step 3.5 already solved it with `strip_fenced_code()`).

## [2.77.1] - 2026-06-01

### Changed

- **`idd-verify` dynamic-workflow backend ungated** ([#164](https://github.com/PsychQuant/issue-driven-development/issues/164)): it is now the **default** backend when the dynamic-workflow primitive is available (the manual fan-out remains the fallback — zero regression). The ungate ran one **end-to-end** verify — real diff via `args.diffFile` → workflow backend (5 agents) → findings normalized into the master-report table → posted to GitHub — a **self-dogfood** in which the verify ensemble reviewed its own `ensemble-workflow.js` and caught 3 real MEDIUM bugs, all fixed:
  - `mergeDedup` indexed `SEVERITY_RANK` by the raw severity string → an out-of-enum severity made the comparator return `NaN`, scrambling the **entire** report sort (CRITICALs could sink below INFOs). Fixed with `?? 0`.
  - `dataBlock` neutralized only the **same-label** `END` sentinel → cross-label + `BEGIN` markers were forgeable (an attacker-controlled issue body could forge the `DIFF` block boundary, breaking the data/instruction separation). Now strips **every** known sentinel token.
  - `mergeDedup`'s dedup key degenerated to **title-only for `file:null` findings** → it collapsed distinct cross-lens findings, destroying the cross-lens corroboration signal the ensemble exists to produce. Now keys on `lens::title` when the file is null.
  - Also: the `args` parse is wrapped in try/catch, and **`args.diffFile` support** was added so large diffs are passed by path (reviewer agents file-read them) instead of inline — the inline path bloats prompts and hits escaping limits.

### Notes

- Completes `formalize-idd-verify-ensemble` end-to-end: the workflow backend is now the live default, verified by running it on its own implementation. Remaining: Phase 2 (idd-all-chain workflow adoption) + the severity-vocab unification follow-up.

## [2.77.0] - 2026-06-01

### Added

- **`idd-verify` dynamic-workflow backend** ([#164](https://github.com/PsychQuant/issue-driven-development/issues/164), `formalize-idd-verify-ensemble` Spectra change): the verify ensemble's deterministic core (4 distinct-lens reviewers → adversarial devil's-advocate → cross-model Codex → merge) can now run on Claude Code's dynamic-workflow primitive instead of the hand-rolled manual fan-out + `/tmp` file IPC + DA polling. Ships the inaugural **`idd-verify` spec** (5 requirements, real Purpose), `skills/idd-verify/ensemble-workflow.js` (the workflow script), and `references/idd-verify-findings-schema.json` (the structured findings contract). **Live-verified**: a real workflow run caught planted findings (hardcoded secret + SQL injection) and cross-checked the issue's stated requirements; 24 findings across all 5 lenses rendered into the same master-report `### Findings` table the manual path produces (so downstream posting / triage / verify-fix are backend-agnostic).
  - **Hardened** against untrusted PR input (two rounds of background security review): no shell interpolation of the diff (command injection — Codex reads it from an agent-written temp file), fail-closed verdict (a missing core lens / devil's-advocate synthesizes a HIGH integrity finding so a crashed reviewer cannot yield PASS), and prompt-injection guards (non-forgeable sentinel-wrapped untrusted content + a data-not-instructions prefix).
  - **Codex bounded** in-workflow (a Phase 0 spike confirmed `TaskStop` clean-kills a hung `codex exec` process tree with zero orphan) — addresses the #147 hang class.

### Notes

- **Gated, zero-regression**: the workflow backend is **component-verified** but the **manual fan-out remains the live default** until the skill-level end-to-end (capability detection executing + GitHub posting) is verified — see the `idd-verify/SKILL.md` "Dynamic-workflow backend" section. Existing `/idd-verify` behavior is unchanged; the workflow path is documented + gated behind that section. The `formalize-idd-verify-ensemble` change is in-progress (8/9; task 4.1 Purpose check runs at `/spectra-archive`).

## [2.76.1] - 2026-06-01

### Changed

- **Spec rename `idd-orchestrator-modes` → `idd-pr-hitl-modes`** + filled its `## Purpose` (previously a `TBD` archive stub that was never written). The old name was mechanism-named ("modes of *what*?") and the empty Purpose made the spec opaque on sight; the new name states the two axes it governs — **PR**-or-not × **HITL**-or-not — and the Purpose now defines the `(path, interaction)` tuple resolution consumed by `idd-all` + `idd-all-chain`. First application of a naming lesson from the [#164](https://github.com/PsychQuant/issue-driven-development/issues/164) orchestration discuss (intent-named + Purpose-first). The 6 live cross-references in `idd-all/SKILL.md` were repointed; historical mentions (this CHANGELOG's earlier entries, the README / plugin.json / marketplace.json version notes, and archived changes) intentionally keep the old name as accurate records of what those versions did. No behavior change.

## [2.76.0] - 2026-06-01

### Added

- **`idd-close --retroactive [--via <channel>]`** ([#176](https://github.com/PsychQuant/issue-driven-development/issues/176)): a remediation mode that repairs an already-CLOSED issue lacking a `## Closing Summary` — the victims `/idd-list --audit-closes` + `check-closed-without-summary.sh` (#151) detect。 Automates the documented manual retroactive-summary procedure: reconstructs the 5-section summary from `git log --grep "#N"` + the issue's existing `## Diagnosis` / `## Implementation Complete` comments + body, tags the heading `(retroactive — auto-closed via <channel>)`, posts it (semi-auto confirm by default), and syncs the body phase — **reusing idd-close's Step 2/4/6 machinery, minus the gate** (moot for an already-closed issue; **not** `--force`) **minus the actual `gh issue close`**。 Batch (`--retroactive #N #M`) supported; idempotent (the detection layer already excludes remediated issues, + a pre-post re-check)。 Closes the detection→remediation loop (#151 → #176)。

### Changed

- **`--audit-closes` + `check-closed-without-summary.sh` marker text** repointed from the vague "consider retroactive /idd-close remediation" → the concrete `idd-close --retroactive #N` command ([#176](https://github.com/PsychQuant/issue-driven-development/issues/176))。
- **`CLAUDE.md` Commit Conventions** remediation guidance now points at the automated `idd-close --retroactive` (manual procedure retained as the equivalent) ([#176](https://github.com/PsychQuant/issue-driven-development/issues/176))。

### Notes

- Plugin v2.76.0 是 **minor** bump — new feature (the remediation layer consuming #151's detection)。 The retroactive mode is idd-close prose (no new script — reuses the existing draft/publish/body-sync); the falsifiable verification is a live end-to-end remediation of a real `--audit-closes` victim (flagged → remediate → no-longer-flagged)。

## [2.75.2] - 2026-06-01

### Added

- **`/idd-list --audit-closes` + `scripts/check-closed-without-summary.sh`** ([#151](https://github.com/PsychQuant/issue-driven-development/issues/151)): retroactive audit for the **direct-commit auto-close trap** — surfaces CLOSED issues that lack a `## Closing Summary` comment (likely auto-closed by a commit / PR-body close keyword, bypassing the `/idd-close` gate)。 The `idd-list` in-view marker **reuses Step 3's existing comment scan** (zero extra fetch); the standalone helper (with a fixture test) is callable directly or by cron。 Live smoke surfaced #165 (closed without a Closing Summary)。

### Docs

- **`CLAUDE.md` + `references/pr-flow.md`: "Direct-commit path has NO automated auto-close gate"** ([#151](https://github.com/PsychQuant/issue-driven-development/issues/151)): `idd-verify` Step 0.8 auto-close detection runs **only in `--pr` mode**, so on the direct-commit path the commit-body writing discipline is the *only* protection。 Documents `Refs #N` as the default for audit references in commit bodies + cross-links Step 0.8 (#173) and the #97 trap-quoting discipline。

### Notes

- Plugin v2.75.2 是 **patch** — closes the **direct-commit half** of the auto-close-trap family (#173 fixed the PR-body half)。 Per the #151 Plan-tier decision, the proportionate set (Path C docs + Path B-lite audit) shipped; **Path A** (opt-in pre-push git hook) + **Path D** (GitHub Action) deferred — still captured as candidate paths in the #151 body。

## [2.75.1] - 2026-05-31

### Fixed

- **PR-body templates no longer emit a GitHub auto-close trap** ([#173](https://github.com/PsychQuant/issue-driven-development/issues/173)): the verify-gated checklist line in `idd-implement`, `idd-all`, `idd-all-chain` (cluster `REVIEW_CHECKLIST_LINE` — both `--review` pending + default verify-gated variants), and `references/pr-flow.md` rendered `/idd-close #${NUMBER}` / `/idd-close $REFS_LIST`。 GitHub hyphen-splits `idd-close` → `close #N`, surfaces it in the PR's `closingIssuesReferences`, and auto-closes the issue(s) on merge — bypassing `/idd-close`'s checklist gate + closing summary (observed on PR #171 auto-closing #170)。 Rephrased so no close keyword is adjacent to an issue ref(`after merge, run /idd-close to finalize ...` / cluster: `... finalize the cluster (issues: $REFS_LIST; ...)`); the `Refs #N` at the PR-body top still provides the non-closing link。
- **Corrected a false claim in `idd-verify` Step 0.8 prose** ([#173](https://github.com/PsychQuant/issue-driven-development/issues/173)): the doc stated `/idd-close #N` is "天然零誤判" in Source 1 (`closingIssuesReferences`)。 It is NOT — Source 1 (GitHub, authoritative) DOES flag it via hyphen-split; only Source 2 (local regex with `[^-/[:alnum:]]` prefix guard) excludes it。 The two sources deliberately disagree, which is exactly why the template trap slipped past the verify gate yet still auto-closed on merge。

### Added

- **Guard test `scripts/tests/pr-body-autoclose-guard/test.sh`** ([#173](https://github.com/PsychQuant/issue-driven-development/issues/173)): scans the 5 PR-body-generating template files for a close/fix/resolve keyword adjacent to a rendered issue ref — catches the `#${VAR}` / `#$VAR` brace-or-bare-var form, the `$REFS_LIST` / `${REFS_LIST}` expands-to-`#refs` form, AND the colon form (`Closes: #N`) — scoped to PR-body lines (`Verify-gated` / `REVIEW_CHECKLIST_LINE`)。 Regression backstop so a future template edit cannot silently re-introduce the trap。

### Hardened (6-AI verify round, [#173](https://github.com/PsychQuant/issue-driven-development/issues/173))

- **Guard regex no longer weaker than the runtime Step 0.8 Source 2 detector** — the initial guard required `[[:space:]]+` after the keyword and so MISSED the colon form `Closes: #N` (which GitHub DOES auto-close) and the braced `${REFS_LIST}` form。 Regex now mirrors the runtime detector's `[[:space:]]*:?[[:space:]]+` inter-token pattern + broadened ref alternation。 Surfaced by the Devil's Advocate (MEDIUM) and Codex gpt-5.5 (HIGH) cross-model reviewers。
- **Guard fails CLOSED on a missing template file** — a stale `FILES` entry (renamed / moved template) previously warned + still exited PASS, letting a template slip through unscanned。 Now a missing expected file fails the guard。 (Codex finding。)
- **`references/chain-flow.md` PR-body schema synced** — the chain cluster PR-body schema doc still illustrated the old `→ /idd-close #<root> #<chained_1> ...` trap shape, out of sync with the now-fixed `idd-all-chain` generator。 Rephrased to the safe form + added to the guard's `FILES` list。
- **Second stale false-claim in `idd-verify` Step 0.8 corrected** — the Source 2 regex comment block still asserted "GitHub itself does not treat these as close keywords" (the same empirically-false belief as the prose fix above)。 Corrected to note Source 2's exclusion DIVERGES from GitHub Source 1, which hyphen-splits and DOES auto-close。 (Codex finding。)

### Notes

- Plugin v2.75.1 是 **patch** bump — bug fix to PR-body template wording + regression test + doc correction。 No API / behavior change for users; backward-compatible。 Console "next steps" hints (`idd-all-chain` NEXT_STEPS) intentionally keep the literal `/idd-close $REFS_LIST` command — those are terminal output the user runs, not PR-body text, so they never reach GitHub's parser。

## [2.75.0] - 2026-05-31

### Added

- **Git-worktree isolation for parallel IDD (multi-window / Case B)** ([#167](https://github.com/PsychQuant/issue-driven-development/issues/167)): NEW `scripts/idd-worktree.sh` helper with `create` / `cleanup` / `list` subcommands。 Worktrees materialize at `.claude/worktrees/idd-<N>/` on branch `idd/<N>-*`,driven end-to-end via the existing `--cwd` flow(no new orchestration surface — helper-created worktree path feeds straight into `/idd-all --cwd <path>` etc.)。 Enables N parallel IDD sessions(N terminal windows / N Claude instances)to operate on N issues without stepping on each other's working tree。

- **NEW reference `references/worktree-isolation.md`** ([#167](https://github.com/PsychQuant/issue-driven-development/issues/167)): canonical contract for the worktree convention(`.claude/worktrees/idd-<N>/` + `idd/<N>-*` branch),lifecycle(`create` → work → `cleanup`),and the N-branches→N-PRs convergence model(each parallel issue stays a fully independent PR — no merge-back)。

- **Tests `scripts/tests/idd-worktree/test.sh`** ([#167](https://github.com/PsychQuant/issue-driven-development/issues/167)): 34 assertions covering create / cleanup / list subcommands + path convention + branch-naming + idempotency + the verify-round P2 fixes below。

### Hardened (6-AI verify round, [#167](https://github.com/PsychQuant/issue-driven-development/issues/167))

- **Helper anchors on the MAIN worktree** — `create` / `cleanup` / `list` resolve the repo root via `git worktree list` (first entry = main worktree), not `rev-parse --show-toplevel`, so they stay correct even when invoked from inside a linked worktree (e.g. `idd-close` GC running with `--cwd <worktree>`). Codex caught the prior silent-no-op via fixture.
- **`create` refuses a wrong-branch canonical path** — `.claude/worktrees/idd-<N>/` registered on a non-`idd/<N>` branch now exits 4 instead of a misleading exit 0.
- **`ensure_gitignore` refuses to append through a symlinked `.gitignore`** (warns + continues).

### Refactored

- **`idd-implement` Phase 0.5 accepts a pre-existing worktree branch** ([#167](https://github.com/PsychQuant/issue-driven-development/issues/167)): when invoked inside a helper-created `idd/<N>-*` worktree,Phase 0.5 adopts the existing branch(**slug-agnostic** — matches on the `idd/<N>-` prefix,not the full slug)instead of creating a fresh one,so a `idd-worktree.sh create` → `/idd-all --cwd` flow composes cleanly end-to-end。 Non-worktree single-issue invocation unchanged。

- **`idd-close` best-effort terminal worktree garbage collection** ([#167](https://github.com/PsychQuant/issue-driven-development/issues/167)): at close,if the issue was worked in a `.claude/worktrees/idd-<N>/` worktree,`idd-close` opportunistically cleans it up。 Best-effort only — **never blocks close**(cleanup failure is logged, not fatal)。

### Notes

- Plugin v2.75.0 是 **minor** bump — additive backward-compatible feature(parallel-IDD opt-in;sequential single-window workflow unchanged)。
- **Convergence model**:N parallel issues → N independent PRs(no merge-back)。 Single-cluster-PR work(root + auto-emergent ripple under one branch / one review PR)stays on the sequential `/idd-all-chain` path — worktree isolation is for *independent* parallel issues, not for clustering。
- **Case A explicitly DEFERRED**:within-window agent teams with merge-back(multiple agents sharing one window, converging back to a single branch)is out of scope for this change。 Only Case B(multi-window / multi-instance parallelism, divergent PRs)ships here。

## [2.74.0] - 2026-05-25

### Added

- **`/idd-clarify` Step 4.8.A unattended-mode auto-defer** ([#137](https://github.com/PsychQuant/issue-driven-development/issues/137)): under `[ ! -t 0 ] || [ -n "$IDD_ALL_UNATTENDED" ]` detection, scan mode emits `deferred` rows with registry-cited reason literal `unattended-auto-Step-4.6-deferred` (instead of `surfaced`)。 5-column table schema(Type / Source / Suggested canonical / Status / Reason)used in unattended variant;attended mode preserves 4-column legacy schema unchanged。 Closes #137 design space收斂 Option D(per /spectra-discuss + user explicit pick post #150 reframe)— reuse existing `deferred` enum 取代 new `unattended_review_pending` enum 提案;preserve audit visibility per #148 file-by-default discipline。

- **Reason pattern registry in `rules/append-vs-modify.md`** ([#137](https://github.com/PsychQuant/issue-driven-development/issues/137)): new `### Reason pattern registry` section as single source of truth for gate-recognized reason literals。 First registered:`unattended-auto-Step-4.6-deferred`(`/idd-clarify` Step 4.8.A → `/idd-diagnose` Step 0.5 gate)。 3+ SKILL.md sites SHALL cite by reference,not inline duplication — prevents typo drift HIGH risk surface across coordinating gates。 Registry规範 dot-escape + anchored case-sensitive regex convention for new literals。

- **`openspec/specs/idd-clarify/spec.md`** ([#137](https://github.com/PsychQuant/issue-driven-development/issues/137)): NEW greenfield spec — 7 SHALL requirements covering scan/update mode dispatch, three-class detection (terminology / ambiguity / missing-context), Step 4.8.A unattended detection, registry citation, IC_R007 source preservation, mandatory `/idd-issue` Step 4.6 auto-delegation, scan-mode source guard。 Retroactive #135 codification + #137 unattended branch。

- **`openspec/specs/idd-diagnose-clarity-gate/spec.md`** ([#137](https://github.com/PsychQuant/issue-driven-development/issues/137)): NEW greenfield spec — 7 SHALL requirements covering hard-refuse baseline (#135), reason-pattern accept for registry-cited unattended-auto-deferred rows (#137), legacy `deferred` row refusal preservation, dot-escaped anchored regex convention, legacy backward-compat silent proceed, all-resolved silent proceed, cross-site literal alignment guarantee。

### Refactored

- **`/idd-diagnose` Step 0.5 gate per-row reason scan** ([#137](https://github.com/PsychQuant/issue-driven-development/issues/137)): gate logic 改 `deferred` row blanket REFUSE 為 per-row reason regex 分流(dot-escaped `^unattended-auto-Step-4\.6-deferred$`)— registry-cited literal → PROCEED-with-warn(emit audit line to stderr 標示 count + 引導 user 看 /idd-all Phase 6 Action items),non-match → preserve legacy REFUSE。 `surfaced` rows unchanged(仍 REFUSE)。 `(category: state-field-update, scope: gate condition relaxation per #150 Path C pattern + #137 reason-pattern accept)` per `rules/append-vs-modify.md`。

- **`/idd-all` Phase 6 final report Action items surface** ([#137](https://github.com/PsychQuant/issue-driven-development/issues/137)): Phase 6 終端 report 之後 scan invoked sub-issues' bodies(root + spawn manifest 衍生 issues if any)for `### Clarity Surface` rows with registry-cited reason literal;found rows append 到「## Action items (require human review)」section with cite to Reason pattern registry + 引導 user `/idd-clarify resolved=<idx>,<reason>` 解決路徑。 Non-noisy:無 auto-deferred rows → section 不 emit。 `(category: audit-block-append, scope: "## Action items" final report section)`。

### Notes

- Plugin v2.74.0 是 **minor** bump(activate #150 `state-field-update` category for `/idd-clarify` Step 4.8.A;non-BREAKING 因 legacy `deferred` rows 行為不變)。
- 本 change 是 `#150`(action-scoped modify discipline,shipped v2.73.0)落地的第一個下游 design — activates 4 `#150` mechanisms:`state-field-update` category extension、`audit-block-append` category(Phase 6 Action items)、Path C `authoritative_source` pattern(gate condition-based dispatch deterministic)、strict reason literal naming(prevent drift)。
- Cluster PR with #150:branch `idd/137-150-action-scoped-cluster` 含兩 issue's implementation,cluster close via `/idd-close #137 #150`(per-issue closing summary required per IDD discipline)。
- Sister `#152` filed for git hygiene tangential(3 pre-existing dirty items pollute cluster PRs — surfaced via #137 tangential sweep,routing TBD)。

## [2.73.0] - 2026-05-25

### Spec discipline (declared, runtime enforcement deferred to follow-up issue)

- **`/idd-edit --replace` SHALL declare scope** ([#150](https://github.com/PsychQuant/issue-driven-development/issues/150), [spec](../../openspec/specs/append-vs-modify-discipline/spec.md) Requirement 4): action-scoped modify discipline 規範 `/idd-edit --replace` 屬 `bounded-section-replace` category — invocations SHALL be made with explicit `--scope whole-comment` (full-comment overwrite acknowledgment) OR `--section <heading-within-comment>` (named subsection scope). `--append` 跟 `--prepend-note` 屬 `audit-block-append` category (scope inherent in mode semantics) — no flag required.

  **Status**: Spec-documented + AI / user invocation discipline (Claude orchestrator reads the spec + applies). **Bash-runtime enforcement deferred to [#154](https://github.com/PsychQuant/issue-driven-development/issues/154)** after 3 verify iterations (R1/R2/R3) each surfaced new bugs in incremental bash patching attempts — implementation needs proper standalone proposal with multi-line body handling + parser pattern + errata flow integration designed upfront.

  **Recommended invocation pattern (AI / user discipline)**:
  ```bash
  /idd-edit comment:NNN --replace --scope whole-comment --body "..."
  /idd-edit comment:NNN --replace --section "### Sister Concerns Filed" --body "..."
  ```

- **`/idd-edit` verbatim-preserve guard for user-authored comments** ([#150](https://github.com/PsychQuant/issue-driven-development/issues/150), [spec](../../openspec/specs/append-vs-modify-discipline/spec.md) Requirement 5): all 3 modes SHALL refuse modifications to comments where `author_association ≠ OWNER` and author is not in known-bot allowlist. Aligns IC_R007 verbatim source preservation discipline at comment layer. Override via `--override-user-content` + `--reason="<rationale>"`.

  **Status**: Same as above — spec discipline + AI/user invocation guideline; runtime enforcement deferred to [#154](https://github.com/PsychQuant/issue-driven-development/issues/154).

  **Recommended override pattern**:
  ```bash
  /idd-edit comment:<external-user-id> --append --body "..." \
    --override-user-content --reason="Reformatted at original author's email request 2026-05-25"
  ```

### Added

- **`plugins/issue-driven-dev/rules/append-vs-modify.md`** ([#150](https://github.com/PsychQuant/issue-driven-development/issues/150)): new plugin-level rule codifying action-scoped modify discipline. 7-category taxonomy(`state-field-update` / `bounded-section-replace` / `audit-block-append` / `inline-replace-before-publish` / `verbatim-preserve` / `append-only` / `free-rewrite`)+ decision tree for new modify-actions + boundary with IC_R007 / IC_R010 / IC_R011 sister principles + Path C gate-logic generalization pattern + backward-compat fallback note。 Parallel to existing IC rule file pattern。

- **`openspec/specs/append-vs-modify-discipline/spec.md`**: normative spec with 8 SHALL requirements + 16+ scenarios。 Sourced from change `add-action-scoped-modify-discipline`(see `openspec/changes/archive/<date>-add-action-scoped-modify-discipline/`)。

### Refactored

- **Path C gate-logic generalization across 4 sites** ([#150](https://github.com/PsychQuant/issue-driven-development/issues/150)): `idd-close` Step 0 / `idd-verify` checklist scan / `idd-update` body sync gate / `idd-implement` Step 5 Checklist Sync 統一採用 `authoritative_source` resolution(`## Implementation Complete > ### Checklist` → `## Current Status > ### Tasks` → `## Todo`/`## Tasks`/`## Checklist` priority order)。 `#515` supersession bridge 邏輯升格為通用 pattern;legacy fallback(無 authoritative_source → scan all sources)保留 backward compat。 Strategy / Implementation Plan checkboxes 在 implementation 後一律視為 superseded snapshot,不再 gate-block。

- **Retroactive action category labels** ([#150](https://github.com/PsychQuant/issue-driven-development/issues/150)): existing modify-actions retroactively 在 SKILL.md inline note 標 category — `/idd-update`(`bounded-section-replace`)/ `/idd-clarify`(`state-field-update`)/ `/idd-close` Step 3.5 inline replace(`inline-replace-before-publish`)/ IC_R011 audit PATCH in 5 skills(`audit-block-append`)。 `/idd-edit` labels deferred to [#154](https://github.com/PsychQuant/issue-driven-development/issues/154) along with runtime enforcement (3 verify iterations exposed that bash-level enforcement needs a proper proposal, not incremental patches)。 未來新 modify-action 應在 SKILL.md 描述加 `(category: <name>)` inline note per spec discipline。

### Notes

- Plugin v2.73.0 是 minor bump(spec discipline declaration for `/idd-edit` — not runtime BREAKING since enforcement deferred to follow-up [#154](https://github.com/PsychQuant/issue-driven-development/issues/154))。
- 本 change ship 後 sister `#137`(unattended-mode Clarity Surface contract)+ `#151`(commit-body auto-close trap remediation)的 design 必須 align 新 principle。
- Dogfood paradox:本 change 在 spec-driven 流程內 ship,但 spec-driven flow 本身 pre-existing 不 compliant — `proposal.md` / `design.md` / `tasks.md` 屬 `free-rewrite`(docs),`spec.md` ship 後落 `verbatim-preserve`(spec frozen)。

## [2.72.0] - 2026-05-25

### BREAKING (behavioral)

- **IC_R011 follow-up filing default flipped from "ask 3-option" to "file by default + 3-category skip taxonomy"** ([#148](https://github.com/PsychQuant/issue-driven-development/issues/148)): user feedback after 3 consecutive `file all`-variant choices in one session ("預設要開起 issue,不然過去的問題就會消失了吧,除非是無法解決的問題") triggered systematic default-flip across 5 SHALL-tier IC_R011 sites. `idd-diagnose` Step 3.6 / `idd-plan` Step 2.5 / `idd-implement` Step 5.7 / `idd-issue` Step 4.7 / `idd-verify` Step 5b now file by default without `AskUserQuestion`. Skip requires explicit 3-category taxonomy: **(a) unactionable observation** (real skip, no issue), **(b) infeasible but understood** (auto-file P3 with `blocker:infeasible` label), **(c) blocked on external state** (auto-file P3 with `blocker:waiting` label). Only (a) avoids filing — (b) and (c) preserve the parking lot.

- **`idd-close` Step 3.5 SHOULD-tier preserved** — closing summary follow-up scan retains legacy `[file all] / [file selected] / [skip]` 3-option ask (closure is wrap-up moment, not deliberation per canonical Section 6).

- **Escape hatch semantic shift** — `AI_LOW_BAR_ISSUE_FILING=false` env var + `# Disable IC_R011` repo CLAUDE.md flag preserve their names but shift semantics from "silent skip checkpoint" to "revert to pre-default-flip 3-option ask". No new env var introduced. CI / unattended (no TTY) environments with `=false` set fall back to implicit (a) skip + audit trail (no AskUserQuestion possible).

- **Audit trail format change** — `Skipped per user choice (...)` superseded by categorized `Skipped: (a)|(b)|(c) ...` lines for SHALL-tier sites. `idd-close` SHOULD-tier preserves legacy string. Downstream telemetry / log analysis tools matching the legacy string need to extend regex:
  ```bash
  # v2.72.0+ migration hint
  grep -E "Skipped(:| per user choice)" .claude/.idd/
  ```

### Refactored

- **Canonical reference `references/ic-r011-checkpoint.md` now holds the normative procedure body** (Decision 4 from #148 design): grew from 301 → 397 lines absorbing file-by-default behavior, 3-category skip taxonomy, audit trail format table (6 literal strings), Source footer normative format, Skill citation template (Section 8). 6 implementing skill SKILL.md files refactored from inline procedure duplication (~50 lines each) to cite-only form (~15-20 lines per site) per Section 8 citation template. Net effect: future IC_R011 spec changes only edit 1 file (canonical ref) instead of syncing 7 places. Maintainer grep `grep -L 'per IC_R011' plugins/issue-driven-dev/skills/idd-*/SKILL.md` returns empty (all 6 sites cite).

### Fixed

- **`idd-verify` Step 5b lacks canonical "Rule (SHALL/SHOULD)" framing** ([#149](https://github.com/PsychQuant/issue-driven-development/issues/149)): closed as side effect of #148 refactor. `idd-verify` Step 5b now opens with explicit `**Rule (SHALL)**` framing line consistent with other IC_R011 sites. Spec consistency gap eliminated.

### Notes

- Plugin v2.72.0 is a **minor** bump (over v2.70.0) covering BREAKING behavioral change. Marketplace.json sync deferred to `/idd-close` Step 6.5 chain (per repo precedent).
- Skipping 2.71.0 — intentional (BREAKING tier change deserves visible minor gap).
- Dogfood: this CHANGELOG entry itself was authored under the OLD default (3-option ask); first invocation under the NEW default is the post-apply `/idd-diagnose` test per task 5.1 acceptance.

## [2.70.0] - 2026-05-20

### Fixed

- **`idd-issue` Step 1 pasted-image immediate-persistence** ([#112](https://github.com/PsychQuant/issue-driven-development/issues/112)): Claude Code's `~/.claude/image-cache/<session-id>/` is per-session + cleared by context compaction / session lifecycle / session-id rollover. Step 1 → Step 4 separation (read annotation in Step 1, upload in Step 4) spans `AskUserQuestion` + Step 2.5/2.6 + Step 3 `gh issue create` + Step 4 upload — easily long enough for cache eviction. 2026-05-20 downstream incident (`kiki830621/ai_martech_global_scripts#788`) hit exactly this failure mode. NEW immediate-persistence rule: when Step 1 encounters `[Image: source: <path>]` annotation, `cp` to `/tmp/idd-issue-attachments/issue_pending_<ts>_<rand>.png` in the **same tool turn** that reads the annotation; Step 4 references the staged path, not the original cache path. Anonymous `/tmp` staging (POSIX-safe, system-cleanup-friendly, no repo pollution) per `feedback_lead_minimal`. Fallback for already-evicted source: warn + continue without that attachment.

### Refactored

- **`spectra-archive` skill `.agents/` ↔ `.claude/` sync** ([#93](https://github.com/PsychQuant/issue-driven-development/issues/93)): #93 surfaced 3-copy divergence between `.claude/skills/`, `.agents/skills/`, and `plugins/.../references/spectra-skills/`. Investigation refuted the diagnose-time recommendation to delete `.agents/` — 4 openspec specs reference `.agents/skills/spectra-*/SKILL.md` as Spectra-tier dependencies (the path is LIVE, not legacy). Revised disposition: sync `.agents/skills/spectra-archive/SKILL.md` from `.claude/` so both LIVE load paths carry the v1.3+ Implementation Complete auto-post feature (#56). `plugins/.../references/spectra-skills/spectra-archive/` left as historical snapshot (no markdown cross-refs found; low cleanup ROI per `lead-minimal`). **Sister-skill divergences out of scope**: 7 other spectra-* skills (audit / discuss / propose / apply / ingest / debug / commit) also diverge between `.claude/` and `.agents/` — audit comment on #93 documents the drift matrix. **Sister issues NOT auto-filed in this PR** per `feedback_lead_minimal` — drift documented as observation, separate issues will be filed if specific divergence causes user-visible friction. (Original wording "filed for separate follow-up as needed" was misleading per #115 DA finding DA-1 — no issues actually filed.) Drift-prevention CI hook deferred until drift recurs naturally.

- **`idd-implement` cluster detection glob hardening + Option A-final doc** ([#100](https://github.com/PsychQuant/issue-driven-development/issues/100)): two non-blocking findings from PR #99 (#96) verify rounds.
  - **Finding 1 (design)** — Option A (cluster mode unconditionally forces PR regardless of branch context) confirmed final. NEW `### Feature-branch + cluster + direct-commit — rejected case` subsection in `references/pr-flow.md` § Cluster mode override documenting the rejected Option B (branch-context-gated cluster direct-commit) with comparison table + rationale. Contract simplicity wins; feature-branch direct-commit workflow remains viable for single-issue `--no-pr` invocations.
  - **Finding 2 (refactor)** — `idd-implement` Step 0.5 cluster detection bash hardened. Previous glob `\#[0-9]*` over-matched (`#42abc` counted, `#34 #34` over-counted as 2). Replaced with strict integer check (`[[ "$arg_num" =~ ^[0-9]+$ ]]`) + associative-array dedup matching the documented `^#\d+$` form in `batch-and-cluster.md`. 0 behavior change for well-formed distinct invocations. **Quiet behavior change for malformed tokens** (per #115 DA finding DA-2): pre-v2.70.0, `#42abc` was counted as a cluster member (causing later failures when used as issue number); post-v2.70.0 it's silently skipped from the count. Users invoking with typo'd tokens get cluster-mode evaluation based on well-formed tokens only — failure modes shifted from "fail mid-loop on bad number" to "treat as if token not present".

### Notes

- Plugin v2.70.0 is a **minor** bump (over v2.69.0) covering 3 issues across `idd-issue` + `idd-implement` + `pr-flow.md` + `.agents/skills/spectra-archive/SKILL.md`. All changes additive (#112 immediate-persistence + #93 sync + #100 glob hardening + Option A-final documentation). Cluster PR for review surface — verify ensemble runs over the cumulative diff.
- Marketplace.json sync deferred to `/idd-close` Step 6.5 chain (per repo precedent).

## [2.69.0] - 2026-05-20

### Fixed

- **`idd-verify` DA timeout sentinel detection broadening + write-side discipline** ([#88](https://github.com/PsychQuant/issue-driven-development/issues/88)): `/idd-verify --pr 82` in downstream `PsychQuantHsu/psychophysical_representations` exposed that DA agent wrote a VARIANT sentinel string that didn't match the exact-prefix regex at Step 2.5a line 558 → coordinator missed timeout → silent N-1 engine degradation. Two-track fix per #88 diagnosis: (a) read-side regex broadened to `grep -qiE '^\[[[:space:]]*stage[[:space:]]*2\.5[[:space:]]*recovery[[:space:]]*:[[:space:]]*devils?[[:space:]_-]*advocate[[:space:]_-]*timeout'` tolerating case drift / internal whitespace / separator drift (underscore vs hyphen vs space) / apostrophe variants; (b) write-side Step 2 DA spawn block gains canonical-sentinel-string discipline comment block specifying exact required form. Defense in depth.

### Refactored

- **CRLF → LF normalization across 4 idd-* SKILL.md files** ([#95](https://github.com/PsychQuant/issue-driven-development/issues/95)): #95 surfaced CRLF line terminators in `skills/idd-implement/SKILL.md`. Audit during fix revealed 3 SISTER files with the same issue: `skills/idd-close/SKILL.md` (912 CR chars), `skills/idd-diagnose/SKILL.md` (689), `skills/idd-issue/SKILL.md` (2007). Total 4259 CR characters stripped. Pure whitespace diff (`git diff --check` clean post-fix). 0 semantic change — Claude Code reads file content as text, normalizes whitespace internally. Pre-fix: `git diff --check` flagged touched lines as 'trailing whitespace' on every edit. Direct-commit `9a7244e` (no PR — pure whitespace + 4259-line balanced diff would be review-noise-dominated).

### Notes

- Plugin v2.69.0 is a **minor** bump (over v2.68.0) covering 2 fixes shipped via direct-commit (no PR). Direct-commit defensible for: (a) line-ending normalization (#95) where PR diff would be review-noise-dominated and `git diff --check` is sufficient verification; (b) DA sentinel regex broadening (#88) where the change is a localized regex tightening with clear rollback path and no cross-skill interactions.
- Marketplace.json sync deferred to manual cycle (this release didn't go through `/idd-close` Step 6.5 chain because both issues closed via direct-commit + audit comment paths).

## [2.68.0] - 2026-05-20

### Changed

- **Phase 0.4 diagnosis-detection precision sweep** ([#59](https://github.com/PsychQuant/issue-driven-development/issues/59), [#64](https://github.com/PsychQuant/issue-driven-development/issues/64), [#65](https://github.com/PsychQuant/issue-driven-development/issues/65)): 3 sister fixes from [#53](https://github.com/PsychQuant/issue-driven-development/issues/53)'s verify follow-up family.
  - **#59** — `idd-all` 2 substring sites (line 450 complexity readback + line 533 Spectra context capture) swapped from `'## Diagnosis' in c['body']` to line-anchored `re.search(r'(?m)^## Diagnosis', c['body'])`, matching `check-diagnosis-readiness.sh` canonical convention shipped in #53 / PR #58. Cited `idd-list:115` / `idd-update:120` sites are prose, not code; `idd-close:416` uses `startswith()` (already line-1-anchored).
  - **#64** — `scripts/check-diagnosis-readiness.sh` regex widened from `^## Diagnosis` to `^[ ]{0,3}## Diagnosis` for CommonMark spec's 1-3 space leading indent tolerance on ATX headings. 0 behavior change for canonical IDD comments (col-0 = `[ ]{0}`).
  - **#65** — NEW comment block in `scripts/check-diagnosis-readiness.sh` documenting line-based detection's fenced-code false-positive limitation (Approach A from diagnosis decision point). Mitigation is the chain Phase 0.4 AskUserQuestion user override.

### Notes

- Plugin v2.68.0 is a **minor** bump (over v2.67.0): 3 same-family precision fixes from #53 verify follow-up. All additive.
- **Not in scope this PR**: [#61](https://github.com/PsychQuant/issue-driven-development/issues/61) (shell test fixture infra) — Plan-tier with framework-choice surface deferred per `feedback_lead_minimal`. Stays diagnosed.
- Marketplace.json sync deferred to `/idd-close` Step 6.5 chain (per repo precedent).

## [2.67.0] - 2026-05-20

### Changed

- **`idd-issue` multi-finding mode — 5-issue spec hardening family from #48 verify** ([#75](https://github.com/PsychQuant/issue-driven-development/issues/75), [#76](https://github.com/PsychQuant/issue-driven-development/issues/76), [#77](https://github.com/PsychQuant/issue-driven-development/issues/77), [#79](https://github.com/PsychQuant/issue-driven-development/issues/79), [#80](https://github.com/PsychQuant/issue-driven-development/issues/80)): 5 sister issues from #48's 6-AI verify, all same-file (`skills/idd-issue/SKILL.md`), shipped as one chain.

  - **#75 — Content sanitization contract** (security). NEW `### Content sanitization contract (v2.67.0+, #75)` subsection: dual-track contract (jsonl `finding_quote` verbatim per IC_R007 line 1007 + GitHub body `finding_quote_display` sanitized — strip C0/C1 control chars, warn-and-strip bidi-override U+202A-U+202E + U+2066-U+2069, normalize CRLF); `sanitize_source_label()` bash helper that strips control chars + escapes backticks + **refuses** (not silently strips) embedded `@[A-Za-z0-9_-]+` mention tokens (cross-references `rules/tagging-collaborators.md` 5-step protocol); mandate `jq --arg` / `--argjson` parameter binding (refuses string-interpolation anti-pattern vulnerable to JSON injection). `finding_quote` CAUTION banner above schema makes the untrusted-content invariant readable from the file itself.

  - **#76 — `run_id` collision + symlink overwrite hardening** (bug). `run_id` format: ISO-8601 second precision → millisecond precision + UTC Z suffix + nonce-retry on collision. Pre-v2.67.0 second-precision collided under parallel `/loop` / CI batch / concurrent terminals → silent audit-trail overwrite (the **irreversible-side-effect** failure mode added to Layer P vocabulary in v2.64.0 #103 F4). TOCTOU symlink check before jsonl write (`[ -L "$JSONL_PATH" ] && abort`) closes the predictable-path + truncate-write hardening gap (attacker with local FS write access could pre-create the audit path as a symlink at e.g. `~/.ssh/authorized_keys`). Noclobber retry helper (`JSONL_WRITE_GUARD`) on hostile concurrency.

  - **#77 — 7 corner-case spec contract gaps** (enhancement). Gap 1 — flag-conflict refusal layering table (explicit flag pairs at Step 0 arg-parse vs auto-trigger conflicts post-Stage 1). Gap 2 — `partner_eligible_set` formal definition consolidating rules previously 18 lines apart. Gap 3 — Stage 3 `[Edit row N]` soft cap at >5 cumulative edits. Gap 4 — `[Back to top-3]` added as 5th option in Stage 2 Other second-level picker. Gap 5 — Stage 1 entry MUST canonicalize source paths + refuse paths outside repo work tree. Gap 6 — agent-crash recovery documented as known gap with trade-off rationale. Gap 7 — Stage 4.5 unattended-mode fallback (no TTY + `IDD_ALL_UNATTENDED` / `CI` → auto-default to `skip-commit`).

  - **#79 — Audit trail completeness** (enhancement). Gap 1 — abort-path now writes minimal `aborted: true` jsonl with `actions[]` already dispatched + partial timestamps; footer link no longer 404s after abort. Gap 2 — footer template adds `> **Action**: {create|comment|edit|update}` line. Gap 3 — schema `source_type` enum adds `"srt"` as first-class adapter.

  - **#80 — Stage 1 reproducibility + Stage 2 scoring + N<3 picker** (enhancement). Gap 1 — Stage 1 anchor heuristics for "AI MAY merge / MAY split" clauses. Gap 2 — `max_possible_score` denominator explicitly defined as `title_token_count × 2 + min(body_token_count, 300) × 1`. Gap 3 — degenerate-case picker shape table (N=0 → skip to Other; N=1 → 1+Other; N=2 → 2+Other; N≥3 → unchanged).

  Schema additions: `aborted?: boolean` (#79 Gap 1), `"srt"` enum value (#79 Gap 3), CAUTION banner above schema (#75 F1). Audit footer additions: action type line (#79 Gap 2), validity caveat (#79 Gap 1). All changes additive.

### Notes

- Plugin v2.67.0 is a **minor** bump (over v2.66.0): 5 same-file spec hardening additions to `idd-issue` multi-finding mode. No behavior change for inputs that already worked correctly under the looser pre-v2.67.0 contracts; user-visible changes for inputs that exercised the corner-case gaps (hostile concurrency, abort path, srt sources, etc.).
- Marketplace.json sync deferred to `/idd-close` Step 6.5 chain (per repo precedent, same path used by #103 / #102 / #110).

## [2.66.0] - 2026-05-20

### Added

- **`idd-close` Step 3.6 — Residue Acknowledgement** ([#105](https://github.com/PsychQuant/issue-driven-development/issues/105)): closes the `### Residue` write-only loop from #103. v2.64.0 added `### Residue` to the Diagnosis template (NSQL §4.6 — non-operationalizable intent) but no downstream skill consumed it. Per #103 PR #104 Devil's Advocate finding D2: "latent capacity for the section to drift into ritual filler with no consumer pressure to keep it honest." Step 3.6 gives Residue its first consumer at close time. Reads latest `## Diagnosis` comment's `### Residue` section (mirrors Step 0 supersession). Silent skip when section missing, content is `(none)`, or pre-v2.64.0 format. When non-empty, AskUserQuestion 3-option (`still residue — acknowledge` / `file as follow-up issue(s)` / `skip — audit trail only`). Audit trail PATCH appends `### Residue Acknowledgement` to the in-memory closing summary draft before publish. Filed follow-ups get spawn manifest entries when chain context active. SHOULD-tier (non-blocking) per closure-tier IC_R011 eligibility. Step 0.5 Bootstrap adds `residue_acknowledgement` task. Placement mirrors Step 3.5's drafted-summary-scan pattern; must run before Step 4 publish so audit PATCH operates on same draft.

- **`idd-issue` Step 5 — CI/loop hard-parse warning** ([#107](https://github.com/PsychQuant/issue-driven-development/issues/107)): #103 PR #104 expanded `idd-issue` Step 5 from metadata-only to also echo AI-rendered `## Type` / `## Expected` / `## Actual` + plain-language interpretation. Strictly better for human readers (misparse catchable from terminal) but a silent surface change for CI / `/loop` scripts that hard-parse Step 5 stdout. Adds one ⚠ paragraph mirroring the v2.55.0 `--no-multi-finding` CI warning precedent. Wording is near-verbatim from the issue body's `## Expected`, with two skill-internal additions: the `#107` self-reference suffix on the `v2.64.0+` marker, and a parenthetical pointer to the parallel precedent (no line number — paths rot). No behavior change — purely defensive documentation.

### Changed

- **PR-body checklist wording aligned across the IDD documentation family** ([#108](https://github.com/PsychQuant/issue-driven-development/issues/108)): #102 shipped the NSQL doctrine that `verify-gated PASS` is the terminal default disposition but only updated `idd-all-chain` Phase 5; the parallel templates were intentionally deferred. #108 closes the 5-template + 3-satellite consistency family.
  - **4 PR-body templates** (`skills/idd-implement/SKILL.md:503` + `skills/idd-all/SKILL.md:755` + `references/pr-flow.md:135` + `references/chain-flow.md:254`) drop legacy `Pending: human review of this PR + /idd-close after merge` framing; default wording becomes `- [x] **Verify-gated**: PR verify PASS — ready to merge → /idd-close #${NUMBER} after merge` (or cluster variant for `chain-flow.md`). Per Option A from #108 diagnosis: `idd-implement` does NOT accept `--review` flag (remains `idd-all` + `idd-all-chain` only); direct `idd-implement` invocations get the default wording without conditional.
  - **F3 satellite** — `idd-all-chain` Phase 4 final stdout report dispatches on `$REVIEW_FLAG`: default emits `Verify: verify-gated PASS across cluster — cluster ready to merge` + `Next: Merge → /idd-close`; with `--review` emits `awaiting human acceptance (re-opened confirmation loop per --review)` + `Next: Review PR → Merge after acceptance → /idd-close`. Built via explicit `if/else` before the heredoc to avoid the `${VAR:-word}` mutex pitfall hardcoded into the doctrine after PR #109 F1.
  - **Trace 1 example refresh** — `idd-all/SKILL.md` Trace 1 example block (lines 893-901) shows the v2.65.0+ wording: default `Verify: verify-gated PASS` + `Next: merge`, with a parallel `--review` variant block showing `awaiting human acceptance` + `merge after acceptance`. Aligns documentation with actual Phase 6 output.
  - **DA3 wording precision** — `--review` flag is now described as **orchestrator-scope messaging-only** (was just `messaging-only`) in 3 sites (`idd-all` Phase 0 args parsing comment, `idd-all-chain` Phase 0 args parsing comment, `MANIFESTO.md` Human-in-the-loop `--review` paragraph). The qualifier prevents the misreading: the flag is messaging-only AT THE ORCHESTRATOR (doesn't change skill behavior, doesn't make orchestrator wait), but humans + CI parsers downstream can react to the changed text differently — so the flag is not messaging-only end-to-end.

### Notes

- Plugin v2.66.0 is a **minor** bump (over v2.65.0): new `idd-close` step (additive behavior at close time) + 4 default PR-body wording strings change (user-visible diff in every PR opened by IDD orchestrators) + new conditional in `idd-all-chain` Phase 4 stdout. Patch would have under-claimed.
- Marketplace.json sync deferred to `/idd-close` Step 6.5 chain (per repo precedent, same path used by #103 / #102).

## [2.65.0] - 2026-05-20

### Added

- **`MANIFESTO.md` — Human-in-the-loop: IDD 即 NSQL Confirmation Protocol section** ([#102](https://github.com/PsychQuant/issue-driven-development/issues/102)): formalizes the doctrine that IDD's human-in-the-loop **is** an instance of the NSQL Confirmation Protocol ([kiki830621/NSQL](https://github.com/kiki830621/NSQL) v4.1.0, already registered as a reference project in CLAUDE.md via #103's `fd2f21c`). Doctrine elements: (1) NSQL confirmation loop ⇆ IDD pipeline mapping table — human's confirmation loop closes **before** execution (at `issue` + `idd-diagnose`); `idd-verify` is an execution-fidelity check, not a confirmation loop. (2) **`verify-gated` is the named, sanctioned terminal default disposition** — one clean 6/6 verify PASS is sufficient to merge; issue was the acceptance contract, verify confirmed delivery. (3) Verify-as-review reframe — 5 specialized adversarial agents + an independent model (Codex) on correctness exceed a single human merge reviewer's thoroughness; "AI verify PASS = no review" is a backwards read. (4) **`--review` flag — opt-in to re-open the confirmation loop**, NOT a quality gate, per-invocation flag (NOT a standing config field — exceptions don't warrant standing policy). (5) auto-merge legitimacy under verify-gated PASS, justified by "verify is the gate" (not "merges are reversible"); guardrails mandatory; `auto-merge ≠ auto-close`; autopilot mechanics belong to [#37](https://github.com/PsychQuant/issue-driven-development/issues/37) — `idd-all` default behavior unchanged (鐵律 `永遠不 auto-merge PR` stays).

- **`--review` flag on `idd-all` + `idd-all-chain`** ([#102](https://github.com/PsychQuant/issue-driven-development/issues/102)): per-invocation messaging-only flag implementing the MANIFESTO doctrine above. Default Phase 6 report on `idd-all`: `Verify: verify-gated PASS` + `Next: merge <PR>, then /idd-close #N` (drops the legacy `Pending: human review` framing that implied a default second gate). With `--review`: `Verify: verify-gated PASS — awaiting human acceptance (re-opened confirmation loop per --review)` + `Next: review PR, merge after acceptance, then /idd-close #N`. `idd-all-chain` mirrors the same pattern: Phase 0 args parsing recognizes `--review`, Phase 2 chain loop propagates the flag to each chained `/idd-all #M --in-chain` invocation (so per-issue Phase 6 reports also reflect), Phase 4 cluster PR body checklist dispatches conditionally — default `- [x] Verify-gated: per-issue verify PASS — cluster ready to merge`, `--review` → `- [ ] Pending: human acceptance review of cluster PR (per --review flag)`. Flag is orthogonal to `--pr`/`--no-pr`/`--in-chain`/`--bfs`/`--cwd` (no mutex). Effect is messaging-only — does NOT make the orchestrator wait, does NOT change `idd-implement`/`idd-verify`/`idd-close` internals.

### Notes

- Discuss-conclusion-aligned scope: `idd-implement` Step 5.5 + `idd-all` Phase 5 + `references/pr-flow.md` + `references/chain-flow.md` PR-body checklist wording **intentionally left at old wording** in this release. Sister consistency follow-up tracked as [#108](https://github.com/PsychQuant/issue-driven-development/issues/108) — "Sync PR-body checklist wording to match #102 NSQL doctrine" — to land in a separate PR. (Originally 4 templates; surfaced as 5-template family during /idd-implement #102 Step 5.7 sister sweep — `chain-flow.md:254` is the canonical chain-shell contract doc that mirrors the same `Pending: human review of cluster PR` wording the orchestrator skills used to emit.)

## [2.64.0] - 2026-05-20

### Changed

- **IDD human-in-the-loop reconciled to the NSQL confirmation protocol** ([#103](https://github.com/PsychQuant/issue-driven-development/issues/103)): NSQL ([kiki830621/NSQL](https://github.com/kiki830621/NSQL) v4.1.0) is registered as a reference project in the repo `CLAUDE.md`; this change aligns IDD's front-half human touchpoints to it. **F1** — `idd-issue` Step 5 report now echoes the AI-rendered interpretation (`## Type` / `## Expected` / `## Actual` + plain-language interpretation), so a misparse is catchable without opening the issue (NSQL `run → report` — creating an issue is reversible, so no confirm gate, but the report must state *what was done*). **F2** — `idd-diagnose` Layer V `clarify now` now renders candidate interpretations for the user to pick (NSQL P1, Read-Only for Humans), with free-text as the named fallback for un-enumerable questions. **F3** — the Diagnosis report template gains a `### Residue` section (NSQL §4.6 — non-operationalizable intent / horizon is marked, not silently dropped; distinct from Layer V vagueness: Layer V = the issue is unclear, residue = the issue is clear but part of its intent is non-operationalizable). **F4** — the Layer P "risk-sensitive boundary" signal (`rules/sdd-integration.md` + the `idd-diagnose` Step 3.5 inline copy) adds "irreversible side effects" to its enumerated list. Diagnosed Spectra → `/spectra-discuss` re-evaluated the 4 audit findings under NSQL v4.1.0's traceability gate (F1 dissolved from "add a confirm gate" to "echo the report"; F4 downgraded from a new mechanism to wording) → re-routed to Plan. The IDD↔NSQL doctrine in `MANIFESTO.md` is #102's deliverable, not #103's.

## [2.63.0] - 2026-05-19

### Added

- **`## Cluster-PR eligibility` section in `references/batch-and-cluster.md`** ([#60](https://github.com/PsychQuant/issue-driven-development/issues/60)): criteria table (same-file / same-skill / same-root-issue / same-label / same-review-timing) + >50-line review-surface heuristic for the bundle-vs-split decision; cross-ref from `idd-implement` Cluster-PR mode.
- **`openspec/CONVENTIONS.md`** ([#90](https://github.com/PsychQuant/issue-driven-development/issues/90)): documents the `**GitHub-side tracker**: #NN` canonical Spectra-proposal → GitHub-issue linking convention. (R1 placed it at `openspec/LANGUAGE.md`; 6-AI verify caught that as a reserved spectra-discuss vocabulary filename → R2 relocated to `CONVENTIONS.md`.)
- **`Step 0: Bootstrap Stage Task List` in `.claude/skills/spectra-archive/SKILL.md`** ([#91](https://github.com/PsychQuant/issue-driven-development/issues/91)): 8 `TaskCreate` entries matching the idd-* Bootstrap pattern. The tool-managed command-file surface was intentionally left untouched — its gap is folded into #93.

### Changed

- **`references/usecase-routing.md`** — decision-tree bulk-solve note pointing to row 27 ([#62](https://github.com/PsychQuant/issue-driven-development/issues/62)); `#44 chain-solve` given an explicit URL link in row 27 ([#63](https://github.com/PsychQuant/issue-driven-development/issues/63)).
- **Retroactive notice — v2.55.0 multi-finding behavioral change for CI callers** ([#78](https://github.com/PsychQuant/issue-driven-development/issues/78)): from v2.55.0, `idd-issue source.docx` auto-enters multi-finding mode when the source contains ≥2 findings — changed from the pre-v2.55.0 always-single-issue behavior. Automated / CI / `/loop` callers expecting the legacy single-issue output **must pass `--no-multi-finding` explicitly**. `idd-issue/SKILL.md` now carries this notice inline at the multi-finding override-flags section. (No standalone `## [2.55.0]` entry exists in this CHANGELOG; this is the retroactive record.)

> The 6 issues above are the Simple-tier subset of an 18-issue `/idd-diagnose` batch (6 Simple / 12 Plan) from the #96-backlog cleanup, shipped via cluster-PR #101 (squash `0eb419c`), 6-AI verified R1 CONDITIONAL → R2 PASS.

## [2.62.0] - 2026-05-19

### Added

- **Cluster mode override — `pr-flow.md` canonical doc + `idd-implement` Step 0.5 bash** ([#96](https://github.com/PsychQuant/issue-driven-development/issues/96)): resolves a 3-file contradiction in IDD's PR-vs-direct-commit path resolution. `pr-flow.md`'s resolution-algorithm table had no cluster carve-out while `idd-implement/SKILL.md:49` + `batch-and-cluster.md:133` independently asserted cluster forces PR; `--no-pr` + cluster collision behavior was undefined.

  - **`pr-flow.md` `### Cluster mode override`** — cluster mode (≥2 `#N` args) is an `idd-implement` path-resolution precondition that pre-empts the algorithm table and forces PR path. `idd-verify` / `idd-close` are cluster-aware but consume the path, don't resolve it. Explicit override notice mirrors fork detection; fork+cluster co-occurrence prints both notices.
  - **`idd-implement` Step 0.5 bash** — cluster detection wired: parse `#N` token count → `CLUSTER_MODE` → pre-empt block → `OVERRIDE_SRC` accumulation prints `→ cluster mode (N issues) → PR path enforced (overriding --no-pr / pr_policy=never)`. Local algorithm summary gains row 0.
  - **`batch-and-cluster.md:133`** — rule statement demoted to a pointer at the new canonical section.

  Option A (user-selected from 3 diagnosis candidates). Verified 6-AI × 2 rounds (R1 CONDITIONAL doc/code gap → R2 6/6 PASS with bash impl) + R3 doc fix. Backward compat: single-issue invocation byte-equivalent — cluster carve-out only fires on ≥2 `#N`. Follow-up [#100](https://github.com/PsychQuant/issue-driven-development/issues/100) tracks 2 non-blocking items (feature-branch cluster tension, glob looseness). PR #99 squashed as `b7f72ff`.

## [2.60.0] - 2026-05-18

### Added

- **`/idd-all-chain` multi-root + DFS/BFS traversal + per-root halt** ([#46](https://github.com/PsychQuant/issue-driven-development/issues/46), `multi-root-traversal-idd-all-chain` Spectra change):chain-solve mode 從 single-root 擴成 multi-root forest orchestrator。N=1 行為 byte-equivalent backward compat;N>1 開新能力。

  - **Multi-root invocation**:`/idd-all-chain #A #B #C [--bfs] [--cwd <path>]` 接受 ≥1 root issue。N>1 開 cluster branch `idd/chain-multi-<hash8>-<root1-slug>`(hash8 = first 8 hex of sha256 over sorted-asc roots joined by `-`;collision fallback hash16,double-collision abort)。
  - **NEW `--bfs` flag**:BFS traversal mode(spawn push-back queue,level-by-level across roots,fairness 優先)。Default DFS(spawn push-front,rich subtree first per root)。
  - **Cap redesign for multi-root**:per-root `chain_max_depth` 2→3、global `chain_max_issues` 5→10。兩 cap 獨立 apply,whichever triggers first 勝。每 root subtree 獨立 depth=0 起算。
  - **Verify FAIL = per-root halt**(D4 Option C):failing issue 的 `root_id` 加入 `FAIL_ROOTS`,同 root_id 從 QUEUE 清出,其他 root subtree 繼續(不是 global halt),commits preserved;Phase 4 per-root PASS/FAIL summary 顯示。
  - **PR title dispatches**:N=1 `chain: <root title>`(backward compat);N>1 `chain (multi-root): N issues — <root#1 title>`。Cluster overview table 加 `root_id` 欄位。
  - **Phase 4 forest tree printout**:per-root subtree 含 status icons(`✓` PASS / `✗` FAIL / `⊘` filed-but-not-chained)+ depth + spawn source attribution;per-root PASS/FAIL summary block;filed-only-not-chained list。

### Changed (BREAKING)

- **Spawn manifest schema v1 → v2**:top-level `root_issue: int` 改為 `root_issues: [int]`,加 `traversal: "dfs"|"bfs"`,每個 spawn entry 加 `root_id: int`(必為 `root_issues` 元素之一)。
  - Helper `scripts/manifest-append.sh` bumps `EXPECTED_SCHEMA_VERSION` 1→2,接受 9th positional arg `root_id`,validates `root_id ∈ root_issues`,fail-fast on v1 manifest detection(no silent migration)。
  - 4 sub-skills(`idd-implement` / `idd-verify` / `idd-plan` / `idd-diagnose`)透過 `IDD_CHAIN_CURRENT_ROOT_ID` env var(Phase 2 chain loop export)傳第 9 個 arg。Defensive `[ -n "$ROOT_ID_FOR_MANIFEST" ]` guard 預防 unset 變數造成 silent skip。
  - **無 v1 callers in the wild**:manifest 是 per-chain-session transient state(每次 Phase 0 重建,無 cross-session 持久化 client),hard-break 安全。

### Fixed

- **`idd-all-chain/SKILL.md` `allowed-tools` frontmatter 補齊**:新增 11 個 Bash tools(`shasum / sed / tr / cut / sort / seq / grep / awk / printf / date / head` 等)for Phase 0.5 branch naming + Phase 4 forest rendering。修復 first N>1 chain invocation 撞 permission gate 的 P1。
- **Sub-skill `ROOT_ID_FOR_MANIFEST` 防禦性 guard**:`${IDD_CHAIN_CURRENT_ROOT_ID:-${NNN:-}}` + `if [ -n ]` 包裹,避免 fallback chain 同時 unset 時 silent skip(`|| true` 吞錯誤的歷史 trap)。

### Documentation

- **Modified specs**:`idd-all-chain`(3 MODIFIED + 1 ADDED Requirement)+ `idd-spawn-manifest`(3 MODIFIED)。Spec deltas in `openspec/changes/multi-root-traversal-idd-all-chain/`,將在 `/spectra-archive` 階段 merge 進 main specs。
- **Updated reference docs**:`references/spawn-manifest.md` v2 schema + multi-root example;`references/chain-flow.md` DFS/BFS algorithm + per-root halt scope + cap interaction + branch naming hash rule + PR title/body dispatch。
- **Cap docs sync**:`CLAUDE.md` skills table + Chain-Solve Mode section、`README.md` skills table、`references/usecase-routing.md` row 25 全部 reference v2.60.0+ caps。

### Testing

- **Smoke tests 7.1+7.2** 標 `[~]` first-real-use validation track per `## Checklist Conventions` IDD discipline:orchestration tests cannot mock GitHub API + git operations without significant fixture infrastructure(mirroring [#52](https://github.com/PsychQuant/issue-driven-development/issues/52) idd-verify validation pattern)。Manifest helper 4 unit tests pass(8-args→exit 2 / 9-args→exit 0+root_id written / v1-manifest→exit 1 / bad root_id→exit 2);branch naming deterministic smoke validated。

## [2.59.0]

### Added

- **`/idd-all-chain` skill — chain-solve mode** ([#44](https://github.com/PsychQuant/issue-driven-development/issues/44), `add-idd-all-chain-skill` Spectra change):root issue + auto-emergent spawned issues 自動接續解,**單一 cluster branch + 單一 review PR**。Reviewer 拿回 holistic view,使用者不必手動逐一跑 `/idd-all #M`。

  - **NEW skill `/idd-all-chain #N`**:thin shell over `/idd-all`,內部 recursive 呼叫 `/idd-all #M --in-chain`。Phase 0 建 cluster branch `idd/chain-<N>-<slug>` from default branch、Phase 2 main loop pop queue + invoke sub-`/idd-all` + read manifest delta + enqueue eligible spawns、Phase 3 開 cluster PR(title prefix `chain:`、collapsed `<details>` per issue)、Phase 4 final report STOP at verified(永不 auto-close,維持 IDD 紀律)
  - **NEW `--in-chain` flag on `/idd-all`**:single source for chain context,推導 4th mode tuple `(direct-commit, unattended)`。Sub-`/idd-all` skip Phase 0.5 PR-mode branch creation + skip Phase 5.5 PR open + sub-skill 收 `UNATTENDED MODE` directive。與 `--pr` / `--no-pr` 互斥 abort
  - **NEW spawn manifest contract**:`.claude/.idd/state/chain-spawned-issues.json` schema_version=1,4 個 sub-skill(`idd-implement` / `idd-verify` / `idd-plan` / `idd-diagnose`)在既有 sister-sweep / follow-up-finding / tangential / sister-concern step append entry。Manifest writes atomic via temp-file rename。Schema mismatch abort。Helper script `scripts/manifest-append.sh`
  - **Chain caps(hard-coded)**:`chain_max_depth = 2`、`chain_max_issues = 5`(含 root)。超過 cap 仍 file 為 follow-up issue 但不 enqueue
  - **Chain-eligible heuristic**:`same_file_as_root OR same_skill_as_root OR spawn_kind="sister-bug"`。不 eligible 仍 file 但不 chain solve
  - **Failure mode**:任一 chained verify FAIL → halt queue + preserve partial commits(無 rebase / revert)+ 印 abort report 含 4 條 recovery paths
  - **NEW reference docs**:`references/spawn-manifest.md`(schema canonical contract)、`references/chain-flow.md`(chain shell algorithm canonical contract)
  - **MODIFIED capability `idd-orchestrator-modes`**:加第 4 種 mode tuple `(direct-commit, unattended)` for chain context;既有 3 tuples 行為不變
  - Backward compat:`/idd-all #N`(不帶 `--in-chain`)行為與 v2.53.0 baseline byte-equivalent

- **`idd-issue` multi-finding source mode** ([#48](https://github.com/PsychQuant/issue-driven-development/issues/48), `add-multi-finding-source-mode-to-idd-issue` Spectra change):從 multi-finding source(transcript / docx / pasted text 等)分流 N 個 findings 到 mixed routing(部分 new issue、部分 amend 既存 #N comment / edit body / update Current Status),解決 5/9 真實 friction(5 次手敲 `gh api PATCH` 浪費 2.5 min + 失 audit trail)。

  - **Auto-trigger when ≥2 findings extracted**:Step 1 source extraction 後 detect `len(findings) >= 2` 進 mode;1 finding 時 fall through single-issue。Override flags `--multi-finding`(force in)/ `--no-multi-finding`(force out),同時 set 兩個 flag refuse;與 `--bundle-mode` 互斥 refuse(不同 mental model:bundle = explicit ordered/unordered creation,multi-finding = source-driven mixed routing)
  - **4-stage pipeline**:Stage 1 Extract paragraph-level findings 含 verbatim quote + AI summary(no rewording per IC_R007 source-preservation);Stage 2 Per-finding picker — AI compute keyword overlap score `(title × 2 + body[:300] × 1)` 從 `gh issue list --state open --search "<noun phrases>"` candidates 取 top-3,4-option AskUserQuestion `[#X(score)] [#Y(score)] [#Z(score)] [Other]`,picked existing 觸發 intent disambiguation `[comment] [edit body] [update status] [skip]`;Stage 3 Batch preview single AskUserQuestion `[Execute all] [Edit row N] [Cancel]`,`Edit row N` re-invokes Stage 2 picker for that finding only;Stage 4 Dispatch warn-continue,失敗 log to jsonl `actions[i].error` + `retry_hint` 不 abort 不 rollback,結束 print summary
  - **Audit trail dual-track**:per-action body footer `> Surfaced via /idd-issue multi-finding mode <run_id> from <source>` + structured JSONL at `.claude/.idd/issue-runs/<ISO-8601-run-id>.jsonl` **committed to git**(non-gitignored,for cross-machine continuity)。JSONL schema: `run_id` / `source` / `source_type` / `total_findings` / `actions[]` (含 `finding_id` / `finding_quote` / `action` / `issue_number` / `issue_url` / `comment_url` / `duration_ms` / `merged_from` / `merged_into` / `error` / `retry_hint` / `reason`) / `started_at` / `completed_at` / `succeeded` / `failed` / `skipped`
  - **Two-way merge**:Stage 2 picker `[Merge with another finding]` 觸發 inline sub-prompt:partner picker(4-option from remaining unprocessed findings)→ combined target picker → intent disambiguation;single combined dispatch on primary entry,partner entry `action: "merged-into"` 無 issue_url。JSONL `merged_from: [<partner_id>]` in primary,`merged_into: <primary_id>` in partner — bidirectional traceability。Three-way+ merge **refused**(已 merged 的 finding 不能再被選 partner)
  - **NEW capability `idd-issue-multi-finding-source`**(parallel to existing `idd-issue-bundle`):both extend idd-issue with non-overlapping modes orthogonal to single-issue creation。SKILL.md 新增 `## Multi-finding source mode` section 含 trigger detection / 4-stage pipeline / Stage 0 Bootstrap conditional TaskCreate(`extract_findings` / `per_finding_picker` / `batch_preview` / `dispatch_with_warn_continue` / `merge_handler`)/ examples
  - **Cross-reference updates**:`idd-comment` / `idd-edit` / `idd-update` SKILL.md 各加「When to use idd-issue multi-finding mode instead」段落,redirect batch source workflows from manually invoking N times → 一次 idd-issue invocation
  - **5 architectural decisions** D1-D5 from spectra-discuss session 2026-05-10:D1 user-route(rejected AI-route — AI surface candidates 不 decide)/ D2 hybrid audit trail(footer + commit jsonl)/ D3 AI surface top-3 candidates picker UX / D4 batch preview + warn-continue / D5 merge = combine routing target inline sub-prompt 二方。+ 2 derived D6 trigger detection auto-detect + D7 mutual exclusion gate
  - **Backward compat**:既有 `idd-issue` invocation byte-equivalent — single-text / single-finding source / `--bundle-mode ordered/unordered` / `--target group:<label>` / `--mention <login>` / `--parent <N>` / `--blocked-by <M>` 全部不變。Multi-finding mode 是 additive trigger,既有 invocation pattern 不會誤進 mode

## [2.52.0] - 2026-05-05

### Added

- **`idd-issue` ordered/unordered bundle flags** ([#21](https://github.com/PsychQuant/issue-driven-development/issues/21), `add-bundle-flags-to-idd-issue` Spectra change):IDD 第三軸正交支援上線 — milestone(分組)、group(跨 repo)、bundle(同 repo parent-child + dependency)。

  - **NEW `--parent <N>`**:child 建完後 PATCH parent #N body 加 task list entry。Idempotent via `#N` reference scan;parent 沒 task list 時 fallback 建 `## Children` anchor 段落
  - **NEW `--blocked-by <M>[,<M2>...]`**:三層 fallback chain 全部執行 — Layer 1 GraphQL `addBlockedByDependency` 嘗試(失敗 → warning + continue,不 abort)、Layer 2 child body 加 `> Blocked by #M` blockquote(無條件,markdown 永遠可讀)、Layer 3 parent task list entry 加 `(blocked by #M)` 註解(僅 `--parent` co-used 時)
  - **NEW `--bundle-mode <ordered|unordered>`**:單次 invocation 建 1 個 epic + N 個 children。`ordered` 加嚴格 `child[i] blocked by child[i-1]` 鏈、`unordered` 純 task list 無 dependency
  - **Pre-flight gates**:cross-repo refuse(parent 在不同 repo → abort + 指引 `groups` 機制)、bundle-mode 與 group-mode 互斥(refuse if both)
  - **Step 3.B** 插在 3.A(single repo)和 3.G(group)之間,reuse 3.A 作 primitive
  - **Step 0 TaskCreate** 加 `resolve_parent_link` / `apply_blocked_by` / `orchestrate_bundle_mode` 三個 entry
  - **正交保證**:Step 4.5 milestone(bundle children 仍 assign 到 milestone)、Step 4.7 sister sweep(epic parent 仍跑 sweep,sibling issues 不加進 bundle task list)、`groups` 機制(互斥但可漸進組合)

- **NEW canonical reference doc** `plugins/issue-driven-dev/references/bundle-flags.md`:flag spec、edit algorithm、fallback chain、partial failure handling、idempotency contract

- **NEW `## Ordered Bundle Pattern` section** in `idd-issue` SKILL.md(放在 Step 5 之後 / `## 來源文件規則` 之前):3-mode 對照表(parent + task list / native dependency / milestone)、3 種使用情境(單 child 加進既存 parent / 從零建完整 ordered bundle / retrofit 既存散落 issue)、設計理由(為什麼不另開 `/idd-bundle` skill)、反模式

- **NEW capability** `idd-issue-bundle` in `openspec/specs/`(由本 change archive 後生成)

### Spectra change

`add-bundle-flags-to-idd-issue` — Feature change covering 3-flag interface + reference doc + SKILL.md sections。Decision-heavy with multiple valid approaches(mega flag vs three flags;hard refuse vs degrade;separate skill vs flag),適合走 Spectra path 凍 spec contract 給未來 caller 參考。

### Backward compatibility

- 全部 flag 都是 **additive**:既有 `idd-issue` invocation(無 flag)行為**完全不變**
- Step 4.5 auto-milestone 對 bundle 透明(children + epic 都 assign milestone)
- Step 4.7 sister sweep 對 epic parent 仍跑(orthogonal concern,不污染 bundle task list)
- `groups` 機制完全保留作為 cross-repo 機制(bundle 偵測到跨 repo → refuse + 指引 groups)
- 無 flag deprecation、無 config schema 改動

## [2.51.0] - 2026-05-04

### Added

- **`idd-list` shows open PR info + cluster detection** ([PsychQuant/issue-driven-development#13](https://github.com/PsychQuant/issue-driven-development/issues/13)): `idd-list` 從「列 issue phase + next action」升級為「列 issue + 對應 open PR + cluster 結構 + PR-aware actionable next」。

  - **NEW Step 2.5**: batch fetch all open PRs once via `gh pr list --state open --limit 100 --json number,title,body,isDraft,mergeable,headRefName,createdAt,url`. 一次 query,不是 per-issue N+1(後者無法偵測 cluster)
  - **NEW Step 3.5**: client-side regex `#(\d+)\b` scan PR body 反向建 `issue→PR` index + cluster map(同 PR ref ≥ 2 issue)。Cluster leader = `min(refs)` deterministic
  - **Step 4 Format Output 擴充**:每個 issue 有 PR ref 時加 `└─ PR #N (draft|ready, MERGEABLE|CONFLICTING)` 子行;cluster leader 加 `— cluster: #X #Y #Z`;cluster member 顯示 `→ see PR #N (cluster member)`。Direct-commit issue **不加** 子行(完全 backward compatible)
  - **Footer 擴充**:第二行加 `N issues bundled in M cluster(s); P solo PR(s); Q direct-commit` 統計(無 open PR 時 footer 維持 v2.50 格式)
  - **Step 5 Suggest Next 擴充**:phase × PR state matrix(10+ rows)。`implemented + draft` → `gh pr ready N → /idd-verify --pr N`;`implemented + ready MERGEABLE` → `/idd-verify --pr N`;`verified + ready MERGEABLE` → `gh pr review N → gh pr merge N → /idd-close #N`;`verified + merged` (catch-up) → `/idd-close #N`;`CONFLICTING` → `gh pr checkout N → resolve`;cluster member → `see leader's next action`

- **Step 0 TaskCreate 清單**:加 `fetch_open_prs` + `build_issue_pr_index` 兩個 task,讓 PR fetch + index 步驟有 stage-level audit trail

### Spectra change

`add-pr-aware-idd-list` (informal — 走 IDD lifecycle 而非 Spectra,因為 idd-list output 是視覺 surface 不是 frozen API contract)。Diagnosis verdict = `Plan` (Layer P:decision-heavy with 3 valid approaches + 5+ ordered steps)。

### Sister issues filed (per IC_R011 sister concern surfacing)

- **#14** [refactor] markdown-aware PR body parser:ignore `#N` inside fenced code blocks (R1 follow-up;v2.51 accepts false positive)
- **#15** [enhancement] `cluster_leader: lowest | primary` config option (R3 follow-up;v2.51 hardcodes lowest)

### Backward compatibility

- Direct-commit issue(無 open PR ref)顯示**完全與 v2.50 一致**,no behavior change
- Footer 第二行只在有 open PR 時出現,無 PR 時維持 v2.50 格式
- Step 5 phase-only fallback 邏輯保留,作為 PR state 推不出時的 default
- Performance:`--limit 100` 對 dogfood repo 足夠;100+ open PR repo 後續若有需求加 `--pr-limit` flag(目前 out-of-scope)

## [2.50.0] - 2026-05-04

### Added

- **Layer V Vagueness Pre-check** ([PsychQuant/issue-driven-development#12](https://github.com/PsychQuant/issue-driven-development/issues/12)): NEW Step 3.4 in `idd-diagnose` between Layer 1 disqualifier and Layer 2 Spectra evaluation. Closes the routing gap where scope-small + request-vague issues (quadrant A: "menu feels off, fix it") were forced to `Simple` verdict, AI pattern-matched a wrong direction, then needed rework.

  - **Heuristic**: AI scores V1 (vague WHAT) + V4 (vague ACCEPTANCE) on Likert 6-point scale (no neutral midpoint); trigger threshold `max(V1, V4) ≥ 4` (per-axis OR semantics)
  - **Hybrid 3-option AskUserQuestion** when triggered: `clarify now` / `proceed anyway` / `escalate to Plan`. Default option score-driven: V=4 → proceed, V=5 → clarify, V=6 → escalate
  - **Choice effects**: clarify appends Q/A pairs to issue body via `gh issue edit` then re-runs Layer V; proceed continues to Layer 2/3/P with audit trail; escalate force-sets verdict = `Plan via Layer V` and skips Layer 2/3/P
  - **5-layer evaluation order**: Layer 1 → V → 2+3 → P → Simple
  - **V2 (vague HOW) and V3 (vague SCOPE) intentionally excluded**: V2 already covered by Layer P "decision-heavy"; V3 overlaps with IC_R011 sister sweep (idd-diagnose Step 3.6)

- **`.claude/rules/attribute-assessment.md` project rule** (NEW file): codifies meta-principle "**attribute scoring SHALL use Likert scale, not keyword matching**". Applies repo-wide via root `CLAUDE.md` `@import`. Scope intentionally beyond Layer V — any future attribute scoring need (confidence, priority, risk) follows the same rule. Includes V1 + V4 6-point anchors with concrete examples per Likert level.

- **MANIFESTO 6-axis bug-fix model** (was 5-axis): NEW axis 6 "Alignment quality (問題本身的清晰度)". Coverage: TDD ❌ / SDD ❌ / IDD ✅. Evidence: Layer V Vagueness Pre-check.

- **`vagueness_precheck` TaskCreate entry** in `idd-diagnose` Step 0 Bootstrap Stage Task List.

### Changed

- **`rules/sdd-integration.md`**: 4-layer evaluation order → 5-layer (Layer V inserted between Layer 1 and Layer 2). NEW "Layer V: Vagueness Pre-check" section documenting heuristic, threshold, 3-option, audit trail, unattended mode, backward compat. NEW "Retrospective dry-run" table with 5 sample closed issues (#7-#11) — all V≤3, none triggered (expected: IDD-self-improvement issues are inherently high-clarity since they originate from verify findings).

- **`idd-implement` Step 2.5 routing parser**: NEW logic strips ` via X` suffix to extract canonical tier. `Plan via Layer V` → `Plan` (routes identically to bare `Plan`). Bare verdicts unchanged (backward compat).

- **`idd-all` Phase 3 routing parser**: same suffix-stripping logic as `idd-implement`. NEW `Plan via Layer V` row in Complexity-to-action table.

- **`idd-all` unattended mode**: Layer V auto-applies `proceed anyway` + audit trail `[Layer V: V1=N V4=M, clarify-default skipped under unattended mode, defaulting to proceed]`. Same pattern as Plan tier under unattended mode (no user in current loop to review prompt).

- **`idd-diagnose` Step 3.5**: 4-layer evaluation order updated to 5-layer; Layer V handling added (escalate short-circuits Layer 2/3/P).

### Backward compatibility

- Pre-v2.50 diagnoses **NOT** retroactively re-evaluated. Existing `Simple` / `Plan` / `Spectra` / `SDD-warranted` verdicts remain valid.
- No `--ignore-vagueness` flag introduced. The 3-option `proceed anyway` choice covers the "user knows what they want, just didn't write it down" case. Adding a flag would invite habitual bypass.
- Plugin trade-off acknowledged: `.claude/rules/attribute-assessment.md` lives in this repo, not in the plugin. Other repos installing `issue-driven-dev` won't have the file. Step 3.4 has a fallback that uses built-in anchors and prints a warning. If/when the rule proves stable, promote to plugin internal or to global `~/.claude/CLAUDE.md`.

### Spectra change

`add-vagueness-layer-routing` in `openspec/changes/` (this repo). Capability `routing-vagueness-layer` documents the 9 normative requirements with scenarios and example tables.

## [2.49.0] - 2026-05-03

### Added
- **`references/ic-r011-checkpoint.md` v1.1.0 — Third-Party Skill Alignment section** ([kiki830621/ai_martech_global_scripts#530](https://github.com/kiki830621/ai_martech_global_scripts/issues/530), sub-issue E of [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) systematic plugin alignment, **last sub-issue closing the parent epic**): adds documentation guidance for applying IC_R011 checkpoint to third-party spectra-* skills.

  - `/spectra-discuss` (deliberation moment): SHALL apply manual checkpoint at discussion convergence — review log, AskUserQuestion 3-option, file via `gh issue create`, note in conclusion artifact under `### Tangential Observations (post-discuss)` heading.
  - `/spectra-propose` (deliberation moment): SHALL apply manual checkpoint at proposal drafting completion — re-read drafted artifact, AskUserQuestion 3-option, file via `gh issue create`, note in proposal under `### Tangential Observations (post-propose)` heading.
  - Eligible-skills inventory: explicitly N/A for `/spectra-apply` / `/spectra-archive` / `/spectra-ask` / `/spectra-ingest` / `/spectra-commit` / `/spectra-debug` (all mechanical execution, no deliberation moment).

### Why documentation-only (no SKILL.md modification)
spectra-* skills are published by third-party `kaochenlong/spectra-app` repo. Direct upstream SKILL.md modification would require:
- Cross-plugin coordination governance (different commit cycle)
- Upstream PR review by third-party maintainer

Documentation-side alignment delivers immediate value: agents/users reading this canonical doc when invoking `/spectra-*` know to apply the pattern manually at the equivalent lifecycle moments.

If spectra-app upstream adopts native IC_R011 checkpoint in their SKILL.md files, the new "Third-Party Skill Alignment" section becomes redundant and can be removed. Until then, the canonical doc is the single source of truth that bridges the gap.

### #523 parent epic closing
This is **sub-issue E**, the **last** of 6 sub-issues filed under #523 systematic plugin alignment. With #530 closed, the parent epic [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) is fully resolved across the IDD lifecycle:

| Sub-issue | Skill | Released | Strength |
|---|---|---|---|
| F #525 | canonical reference doc | v2.43.0 | (foundation) |
| A #526 | `/idd-implement` Step 5.7 Sister Bug Sweep | v2.44.0 | SHALL |
| B #527 | `/idd-close` Step 3.5 Closing Summary Scan | v2.45.0 | SHOULD |
| C #528 | `/idd-diagnose` Step 3.6 Sister Concern Surfacing | v2.47.0 | SHALL |
| D #529 | `/idd-issue` Step 4.7 Linked-Context Sister Sweep | v2.48.0 | SHOULD |
| **E #530** | `/spectra-discuss` + `/spectra-propose` (docs-only) | **v2.49.0** | SHALL |

Pre-existing alignment retained:
- `/idd-verify` Step 5b follow-up triage (pre-existing in plugin)
- `/idd-plan` Step 2.5 Tangential Observations Sweep ([#524](https://github.com/kiki830621/ai_martech_global_scripts/issues/524), v2.42.0)
- `/idd-close` Step 0 supersession ([#515](https://github.com/kiki830621/ai_martech_global_scripts/issues/515), v2.41.0 — gate logic, distinct from #527 IC_R011 checkpoint)

### Backward compatibility
Documentation-only addition. No SKILL.md behavioral change. spectra-* invocations continue to work exactly as before; the alignment is opt-in guidance for agents/users who want IC_R011-spirit follow-up filing during spectra deliberation moments.

### Related issues
- Parent: [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) (parent epic — fully resolved with this release)
- Canonical reference doc: [#525](https://github.com/kiki830621/ai_martech_global_scripts/issues/525) (v2.43.0, doc bumped to v1.1.0 in this release)
- Sibling sub-issues (all closed): [#526](https://github.com/kiki830621/ai_martech_global_scripts/issues/526), [#527](https://github.com/kiki830621/ai_martech_global_scripts/issues/527), [#528](https://github.com/kiki830621/ai_martech_global_scripts/issues/528), [#529](https://github.com/kiki830621/ai_martech_global_scripts/issues/529)
- IC_R011 codification: [#516](https://github.com/kiki830621/ai_martech_global_scripts/issues/516)

## [2.48.0] - 2026-05-03

### Added
- **`idd-issue` Step 4.7: Linked-Context Sister Sweep** ([kiki830621/ai_martech_global_scripts#529](https://github.com/kiki830621/ai_martech_global_scripts/issues/529), sub-issue D of [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) systematic plugin alignment): new advisory step between Step 4.5 (auto-milestone) and Step 5 (回報並停止). Scans 3 sources for sibling-concern markers:
  - Issue body draft (`also` / `additionally` / `related` / 「另外」 / 「順便」 / `BTW`)
  - Linked attachments (per IC_R007 attachments policy)
  - Recent session conversation (~20 turns before `/idd-issue` invocation)

  - If any source hits, AskUserQuestion three-option (`file as sibling issues now` / `file selected` / `skip`) per canonical [`references/ic-r011-checkpoint.md`](plugins/issue-driven-dev/references/ic-r011-checkpoint.md).
  - `file as sibling issues now`/`file selected` filing pipeline: `gh issue create` per orphan mention (parallel issues — **NOT** cross-linked into the just-created issue body), each with `confidence:confirmed` + `priority:P3` labels and source link `surfaced during /idd-issue #NEW linked-context sister sweep (Step 4.7)`.
  - PATCHes the just-created issue body via `gh issue edit` to append `### Linked-Context Siblings Filed (v2.48.0+ #529)` audit-trail line per canonical heading conventions.
  - Strength: **SHOULD (advisory, non-blocking)** per canonical eligibility criteria §6 — issue creation is light-touch (user is already in filing-active mode, double-prompt risks friction). Empty list = silent no-op default for clean single-issue invocations.
  - `AI_LOW_BAR_ISSUE_FILING=false` env var (per IC_R011 rollback hatch) silences AskUserQuestion silently with audit-trail line.

### Changed
- **Step 0 Bootstrap Task List**: added `linked_context_sister_sweep` TaskCreate entry between `create_milestone` and `report_and_stop`.

### Why
When user invokes `/idd-issue` from a session with scout history / attached document / linked source material, the session log + attachments often contain references to **sibling concerns** that are tangentially relevant but not the user's primary issue. Without checkpoint, those mentions stay in conversation; the user files one issue + walks away with N orphan mentions still un-tracked.

Sibling issues are **filed in parallel** (not as children of the just-created issue), preserving primary-concern focus. The just-created issue body simply tracks the audit trail of which siblings got filed alongside.

### Backward compatibility
- Empty surface list = silent no-op: existing single-issue invocations unchanged for clean filing without scout context.
- `AI_LOW_BAR_ISSUE_FILING=false` env var (per IC_R011 rollback hatch) skips AskUserQuestion silently.
- Existing issue creation flows without the new section: continue to work; section only appears when Step 4.7 surfaces a hit.

No flag deprecations. No breaking changes for any existing issue creation workflow.

### Related issues
- Parent: [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) (closed as parent tracker)
- Blocking dependency landed: [#525](https://github.com/kiki830621/ai_martech_global_scripts/issues/525) (canonical reference doc v2.43.0)
- Sibling shipped: [#526](https://github.com/kiki830621/ai_martech_global_scripts/issues/526) (idd-implement Step 5.7 v2.44.0), [#527](https://github.com/kiki830621/ai_martech_global_scripts/issues/527) (idd-close Step 3.5 v2.45.0), [#528](https://github.com/kiki830621/ai_martech_global_scripts/issues/528) (idd-diagnose Step 3.6 v2.47.0)
- IC_R011 codification: [#516](https://github.com/kiki830621/ai_martech_global_scripts/issues/516)

## [2.47.0] - 2026-05-03

### Added
- **`idd-diagnose` Step 3.6: Sister Concern Surfacing** ([kiki830621/ai_martech_global_scripts#528](https://github.com/kiki830621/ai_martech_global_scripts/issues/528), sub-issue C of [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) systematic plugin alignment): new mandatory step between Step 3.5 (Complexity Assessment) and Step 3.7 (Agent Routing). Surfaces sister-concern markers in the just-posted Diagnosis content + scout session log.

  - Trigger phrases: 「也有」 / 「same pattern」 / 「related」 / 「另外」 / 「sister」 / 「likewise affects」 — references to other files where the same root cause might apply, plus "this won't solve X" disclaimers in Strategy section.
  - Agent re-reads posted Diagnosis content after `complexity_assessment`, lists candidates per canonical [`references/ic-r011-checkpoint.md`](plugins/issue-driven-dev/references/ic-r011-checkpoint.md) heuristic, then AskUserQuestion three-option (`file all` / `file selected` / `skip`).
  - Files via `gh issue create` with `confidence:confirmed` + `priority:P3` + source link `surfaced during /idd-diagnose #NNN sister concern surfacing (Step 3.6)` for traceability.
  - PATCHes the Step 3 Diagnosis comment to add `### Sister Concerns Filed (mid-diagnose, v2.47.0+ #528)` audit-trail line per canonical heading conventions.
  - Strength: **SHALL** (mandatory step) per canonical eligibility criteria — diagnosis is a deliberation moment where sister concerns naturally surface during Strategy authoring. Empty surface list is a legitimate result.
  - `AI_LOW_BAR_ISSUE_FILING=false` env var (per IC_R011 rollback hatch) silences AskUserQuestion silently with audit-trail line.

### Changed
- **Step 0 Bootstrap Task List**: added `sister_concern_surfacing` TaskCreate entry between `complexity_assessment` and `confirm_and_route`.

### Why
Diagnosis Strategy section is **prime authoring territory** for sister concerns — the AI agent thinks about root cause, identifies the failing pattern, then naturally observes "this same pattern likely affects X / Y / Z elsewhere." Without mechanical checkpoint, those observations live only in conversation + Diagnosis comment text, never tracked as proper follow-up issues.

This is the **earliest** lifecycle moment in the IDD chain where sister concerns surface organically. Catching them here prevents downstream cascading manual reminders during implement / verify / close (the previously-observed `#510 → #518 → #520` cluster pattern).

### Backward compatibility
- Empty surface list = no-op: existing diagnose flow unchanged for issues with no sister concerns.
- `AI_LOW_BAR_ISSUE_FILING=false` env var (per IC_R011 rollback hatch) skips AskUserQuestion silently.
- Existing Diagnosis comments without the new section: continue to work; section only appears when Step 3.6 runs.

No flag deprecations. No breaking changes for any existing diagnose workflow.

### Related issues
- Parent: [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) (closed as parent tracker)
- Blocking dependency landed: [#525](https://github.com/kiki830621/ai_martech_global_scripts/issues/525) (canonical reference doc v2.43.0)
- Sibling shipped: [#526](https://github.com/kiki830621/ai_martech_global_scripts/issues/526) (idd-implement Step 5.7 v2.44.0), [#527](https://github.com/kiki830621/ai_martech_global_scripts/issues/527) (idd-close Step 3.5 v2.45.0)
- IC_R011 codification: [#516](https://github.com/kiki830621/ai_martech_global_scripts/issues/516)
- Reference impl pattern: [#524](https://github.com/kiki830621/ai_martech_global_scripts/issues/524) (idd-plan Step 2.5 v2.42.0)

## [2.46.0] - 2026-05-03

### Added
- **`idd-all` HITL mode** ([PsychQuant/issue-driven-development#1](https://github.com/PsychQuant/issue-driven-development/issues/1)): Phase 0.5 now resolves a `(path, interaction)` tuple from existing `pr_policy` config field + new `--pr` / `--no-pr` flags, replacing the hardcoded `--pr` enforcement.
  - Resolution precedence: `--pr` → `--no-pr` → fork detect → `pr_policy: always|never|ask`. Fork detection always overrides config to PR mode (no push to upstream).
  - **`(PR, unattended)`**: feature branch `idd/<N>-<slug>` from default branch + push + PR + sub-skill args carry `UNATTENDED MODE` directive (suppress `AskUserQuestion`/`EnterPlanMode`). v2.40.0 regression — `/loop` automation observes zero behavioral drift.
  - **`(direct-commit, attended)`**: stays on user's current checkout + no push + no PR + sub-skill args **omit** unattended hint. Native attended-by-default behavior fires: `idd-implement` Plan tier `EnterPlanMode` approval, `spectra-discuss` multi-turn pacing, `spectra-propose` Step 10 Park/Apply, `spectra-apply` Step 4 continue-confirmation. HITL scenario for solo/personal repos where PR is ceremony.
  - Mandatory resolved-tuple notice line printed before any state-mutating action: `→ Path: direct-commit (attended) — pr_policy=never`.
  - Phase 6 next-step copy is mode-aware: PR mode → `Next: review PR <url>, merge, then run /idd-close #N`; direct-commit mode → `Next: review last <N> commits, then run /idd-close #N`. **Verify is the terminal phase regardless of mode** — `idd-all` never auto-invokes `idd-close`.
  - **No silent timeout in attended mode**: documentation explicit that attended mode assumes a user is in session; `idd-all` imposes no timeout on sub-skill prompts.
- **`references/pr-flow.md`**: new `idd-all path resolution` section documenting that `idd-all` consumes `pr_policy` per the same algorithm as `idd-implement` (no behavioral divergence). Captures the "two axes from one source" architectural decision so future maintainers don't reintroduce duplicate config surfaces.

### Migration
Pure additive — no breaking change. Existing callers (`/loop`, `/idd-all #N`, `/idd-all #N --pr`, `/idd-all #N --cwd /path`) all continue to resolve to `(PR, unattended)`. Opt into HITL via `--no-pr` flag or `pr_policy: never` config.

### Spec
New capability `idd-orchestrator-modes` (`openspec/changes/idd-all-hitl-mode/specs/idd-orchestrator-modes/spec.md`) with 7 ADDED Requirements covering mode resolution, PR-path regression guarantee, direct-commit branch behavior, attended-interaction permits sub-skill questions, terminal-verify-regardless-of-mode, no-silent-timeout, and documentation contract.

## [2.45.0] - 2026-05-03

### Added
- **`idd-close` Step 3.5: Closing Summary Follow-up Keyword Scan** ([kiki830621/ai_martech_global_scripts#527](https://github.com/kiki830621/ai_martech_global_scripts/issues/527), sub-issue B of [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) systematic plugin alignment): new advisory step between Step 3 (review with user) and Step 4 (gh issue close). Scans drafted closing summary for trigger phrases (`follow-up` / `follow up` / `deferred` / `future` / `TODO` / `later` / `之後` / `未來` / `待` / `待 follow` / `順便` / `我之前觀察到` / `之後再` / `改天`).

  - Each match checked against existing `#NNN` cross-links via `gh issue view` — orphan mentions (no link or stale link to wrong-scope issue) trigger AskUserQuestion three-option (`file all` / `file selected` / `skip`) per canonical [`references/ic-r011-checkpoint.md`](plugins/issue-driven-dev/references/ic-r011-checkpoint.md).
  - `file all`/`file selected` filing pipeline: `gh issue create` with `confidence:confirmed` + `priority:P3` labels + source link `surfaced during /idd-close #NNN closing summary scan (Step 3.5)`, then **PATCHes the closing summary inline** to replace each filed mention with `(see #NEW)` cross-link.
  - `skip` keeps closing summary as-is, appends `### Closing Follow-ups Filed (v2.45.0+ #527)` audit trail with `Skipped per user choice (kept inline mentions without cross-links: ...)`.
  - Strength: **SHOULD (advisory, non-blocking)** per canonical eligibility criteria §6 — closure is mostly mechanical action with text artifact;hard-blocking on every "future" keyword would create user-friction. Empty-list and skip-with-reason are both legitimate outcomes. The value is making orphan-mention pattern visible at decision moment, not enforcing filing.
  - `AI_LOW_BAR_ISSUE_FILING=false` env var (per IC_R011 rollback hatch) silences AskUserQuestion silently with audit-trail line.

### Changed
- **Step 0.5 Bootstrap Task List**: added `closing_followup_keyword_scan` TaskCreate entry between `review_with_user` and `publish_and_close`.

### Disambiguation
A note added to Step 3.5 explicitly disambiguates this from Step 0 supersession check (#515 v2.41.0):
- **Step 0 supersession** is **gate logic** (recognize Implementation Complete > Checklist as canonical when supersession active) — operates on pre-implementation Strategy/Plan checkboxes
- **Step 3.5 closing summary scan** is the **IC_R011 checkpoint** (orphan mentions in drafted summary)

The two are orthogonal concerns. Step 0 runs at gate time;Step 3.5 runs after summary draft + before final close.

### Why
Closing summaries often contain phrases like "will follow up later" / "之後再做" / "deferred to next sprint" — but if the mention isn't linked to an actual issue, it vanishes into the closing comment never to be tracked. By scan time, the user has just typed the summary, the matched phrase is fresh in context — best moment to prompt for filing.

This step closes a gap in the IDD lifecycle: **closure** is the final discipline checkpoint where audit trail completeness matters most, since after close the issue artifact is frozen and orphan mentions become unrecoverable without manual archaeology.

### Backward compatibility
- Empty match list = no-op: closing flow unchanged for clean summaries (most common case).
- Existing closing summaries unaffected: Step 3.5 only runs on the **draft** before `gh issue close`.
- `AI_LOW_BAR_ISSUE_FILING=false` env var skips AskUserQuestion silently, only writes the skip-reason to closing summary audit trail.

No flag deprecations. No breaking changes for any existing close workflow.

### Related issues
- Parent: [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) (closed as parent tracker)
- Blocking dependency landed: [#525](https://github.com/kiki830621/ai_martech_global_scripts/issues/525) (canonical reference doc v2.43.0)
- Sibling already shipped: [#526](https://github.com/kiki830621/ai_martech_global_scripts/issues/526) (idd-implement Step 5.7 v2.44.0)
- IC_R011 codification: [#516](https://github.com/kiki830621/ai_martech_global_scripts/issues/516)
- Disambiguates from: [#515](https://github.com/kiki830621/ai_martech_global_scripts/issues/515) (idd-close Step 0 supersession v2.41.0 — gate logic, not IC_R011 checkpoint)

## [2.44.0] - 2026-05-03

### Added
- **`idd-implement` Step 5.7: Sister Bug Sweep** ([kiki830621/ai_martech_global_scripts#526](https://github.com/kiki830621/ai_martech_global_scripts/issues/526), sub-issue A of [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) systematic plugin alignment): new mandatory step between Step 5.5 (Open PR, if PR path) and chain to `/idd-verify`. Surfaces sister bugs discovered during TDD reproduction (Step 3 manual reproduction often reveals same-root-cause sibling files in adjacent paths).

  - Agent reviews session log + grep paths + reproduction trace, identifies candidates per canonical [`references/ic-r011-checkpoint.md`](plugins/issue-driven-dev/references/ic-r011-checkpoint.md) heuristic (same root cause manifesting in different file / unrelated quality issue from manual reproduction / TODO-FIXME hits / refactor opportunities adjacent to fix path), surfaces numbered list, then AskUserQuestion three-option (`file all` / `file selected` / `skip`).
  - Files via `gh issue create` with `confidence:confirmed` + `priority:P3` labels and source link `surfaced during /idd-implement #NNN reproduction (Step 5.7)` for traceability.
  - PATCHes the Step 5 Implementation Complete comment to add `### Sister Bugs Filed (mid-impl, v2.44.0+ #526)` audit-trail line per canonical heading conventions table: `Filed: #NNN, #MMM, #PPP` / `none surfaced` / `Skipped per user choice (...)` / `skipped (AI_LOW_BAR_ISSUE_FILING=false)`.
  - Strength: **SHALL** (mandatory step), but empty surface list is a legitimate result. `AI_LOW_BAR_ISSUE_FILING=false` env var (per IC_R011 rollback hatch) silences the AskUserQuestion prompt while preserving audit trail.

### Changed
- **Step 0 Bootstrap Task List**: added `sister_bug_sweep` TaskCreate entry between `open_pr_if_pr_path` and chain-to-verify.

### Why
2026-05-03 cluster `#510 → #518 → #520` proves the inconsistency: 3 separate same-pattern bugs (`gen_product_attribute_*` / `fix_wiser_poisson_tables.R` / `_build.R`) — each manual reminder was needed despite same root-cause pattern. Without mechanical checkpoint at this lifecycle moment, AI spirit-alignment drifts. Implementation is the **prime moment** for sister bugs to surface (manual reproduction is when they're most visible);30-second filing × N items vs. 30+ min reconstructing the cluster pattern weeks later (per IC_R011 cost calibration).

### Backward compatibility
- Empty observation list = no-op: existing implement flow unchanged for focused fixes with no sister observations.
- `AI_LOW_BAR_ISSUE_FILING=false` env var (per IC_R011) skips AskUserQuestion silently, only writes the skip-reason to Implementation Complete audit trail.
- Existing Implementation Complete comments without the new section: continue to work; section only appears when Step 5.7 runs.

No flag deprecations. No breaking changes for any existing implement workflow.

### Related issues
- Parent: [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) (closed 2026-05-03 as parent tracker, decomposed into 6 sub-issues)
- Blocking dependency landed: [#525](https://github.com/kiki830621/ai_martech_global_scripts/issues/525) (sub-issue F, canonical reference doc v2.43.0)
- IC_R011 codification: [#516](https://github.com/kiki830621/ai_martech_global_scripts/issues/516)
- Reference impl pattern: [#524](https://github.com/kiki830621/ai_martech_global_scripts/issues/524) (idd-plan Step 2.5 v2.42.0 — direct sibling at deliberation moment;Step 5.7 is the execution-moment counterpart)

## [2.43.0] - 2026-05-03

### Added
- **NEW canonical reference doc**: [`references/ic-r011-checkpoint.md`](plugins/issue-driven-dev/references/ic-r011-checkpoint.md) ([kiki830621/ai_martech_global_scripts#525](https://github.com/kiki830621/ai_martech_global_scripts/issues/525), sub-issue F of [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) systematic plugin alignment). Standardizes the IC_R011 ([#516](https://github.com/kiki830621/ai_martech_global_scripts/issues/516)) checkpoint pattern across all eligible IDD + Spectra skills:
  - **The 3-option AskUserQuestion structure** — exact labels (`file all` / `file selected` / `skip`), filing command template, sub-prompt structure for cherry-pick
  - **Heuristic triggers** — what counts as "concern worth surfacing" with 7 categories + trigger phrase regex
  - **Default-off exemptions** — narrow list (pure exploration / existing issue / hallucinated / CONSTRAINT / mechanical execution stages)
  - **Audit trail format** — uniform contents + per-skill heading conventions table
  - **Rollback escape hatch** — env var (`AI_LOW_BAR_ISSUE_FILING=false`) + repo CLAUDE.md flag (`# Disable IC_R011`); both layers honored additively
  - **Eligibility criteria** — SHALL (deliberation moments + manual reproduction) / SHOULD (closure + issue creation) / N/A (mechanical execution)
  - **Citation pattern** — exact Markdown for skills to back-reference the canonical doc

### Changed
- **`skills/idd-plan/SKILL.md` Step 2.5** now back-references the canonical doc: link added to `references/ic-r011-checkpoint.md`, and skill-specific sections marked as "this skill's specific application of that pattern". Step 2.5's own normative content unchanged (3-option AskUserQuestion + audit trail format already match canonical).
- **`skills/idd-close/SKILL.md` Step 0 supersession check** now disambiguates itself from IC_R011 checkpoint: a sentinel note marks supersession as "gate logic, NOT IC_R011 checkpoint", and points to [#527](https://github.com/kiki830621/ai_martech_global_scripts/issues/527) as the proper IC_R011 closing summary keyword scan tracker.

### Why
Sub-issues [#526–#530](https://github.com/kiki830621/ai_martech_global_scripts/issues/526) (sibling sub-issues of [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523)) all need the IC_R011 checkpoint pattern in their respective skills. Without a canonical reference, each implementation drifts in option labels, heuristic phrasing, audit format, and rollback semantics. This doc is the **mechanical anchor** that makes cross-skill consistency a verification artifact rather than a code-review aspiration.

Filing this as a separate sub-issue (F) before A-E (per [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) phasing rationale) means:
- A-E start by citing F → no per-skill drift
- Future skill alignments (whatever's added beyond #530's scope) follow the same pattern

### Backward compatibility
- No behavioral change to existing skills. `idd-plan` Step 2.5 + `idd-close` Step 0 supersession both keep their existing logic;only added doc back-references.
- `references/ic-r011-checkpoint.md` is a new file, no existing code references it (yet). Sub-issues #526–#530 will introduce citations as their Plan tier lands.

### Related issues
- Parent: [#523](https://github.com/kiki830621/ai_martech_global_scripts/issues/523) (closed 2026-05-03 as parent tracker, decomposed into 6 sub-issues F + A-E)
- Sibling sub-issues (open): [#526](https://github.com/kiki830621/ai_martech_global_scripts/issues/526) [#527](https://github.com/kiki830621/ai_martech_global_scripts/issues/527) [#528](https://github.com/kiki830621/ai_martech_global_scripts/issues/528) [#529](https://github.com/kiki830621/ai_martech_global_scripts/issues/529) [#530](https://github.com/kiki830621/ai_martech_global_scripts/issues/530) (all blocked on this doc)
- Source principle: [#516](https://github.com/kiki830621/ai_martech_global_scripts/issues/516) (IC_R011 codification)
- Reference impl back-link: [#524](https://github.com/kiki830621/ai_martech_global_scripts/issues/524) (idd-plan Step 2.5 v2.42.0) + [#515](https://github.com/kiki830621/ai_martech_global_scripts/issues/515) (idd-close Step 0 supersession v2.41.0)

## [2.42.0] - 2026-05-03

### Added
- **`idd-plan` Step 2.5: Tangential Observations Sweep** ([kiki830621/ai_martech_global_scripts#524](https://github.com/kiki830621/ai_martech_global_scripts/issues/524)): new mandatory step between Step 2 (Draft Plan) and Step 3 (Confirm post) that surfaces mid-plan tangential discoveries — Phase 1 Explore agents' pass-by sister bugs, Phase 2 grep-discovered drift, Phase 3 user-mentioned sub-concerns — previously falling into the gap between In-scope and Out-of-scope categorization, vanishing into conversation.
  - Agent self-reviews session log from Step 1 to current point, identifies candidates per IC_R011 (#516) default-on heuristic (verifiable behavior gap / sister bug / out-of-scope user-mentioned), surfaces numbered list, then AskUserQuestion three-option (`file all` / `file selected` / `skip`).
  - Files via `gh issue create` with `confidence:confirmed` + `priority:P3` labels and source link `surfaced during /idd-plan #NNN tangential sweep (Step 2.5)` for traceability.
  - PATCHes the Step 2 plan comment to add `### Tangential Observations (filed mid-plan, v2.42.0+ #524)` audit trail line: `filed #NNN, #MMM, #PPP` / `none surfaced` / `skipped per user choice` / `skipped (AI_LOW_BAR_ISSUE_FILING=false)`.
  - Strength: **SHALL** (mandatory step), but empty surface list is a legitimate result. `AI_LOW_BAR_ISSUE_FILING=false` env var (per IC_R011 rollback hatch) silences the AskUserQuestion prompt while preserving audit trail.

### Changed
- **`skills/idd-plan/SKILL.md` Implementation Plan template**: added `### Tangential Observations` section after `### Out-of-scope` (filled by Step 2.5).
- **Step 0 Bootstrap Task List**: added `tangential_sweep` TaskCreate entry between `draft_implementation_plan` and `enter_plan_mode_for_approval`.

### Why
The original `idd-plan` flow had Out-of-scope as the only categorization for non-implemented items, but **Out-of-scope is a categorized exclusion** (diagnosis-mentioned items deliberately deferred). Mid-plan **tangential discoveries** are different — they emerge during scouting/design without a categorization channel, so they vanish into conversation. The plan structure itself didn't have a slot for them, leading to recurring audit-trail loss observed in #524-trigger session.

This step is the plugin-side enforcement of IC_R011 (#516) "when in doubt, file the issue" applied specifically to the mid-plan deliberation window. Finer-grained than #523 broader systematic alignment, which covers Out-of-scope items + manual reproduction sister concerns + verify Step 5b + closing summary mentions but does NOT cover the mid-plan-without-categorization gap.

### Backward compatibility
- Empty observation list = no-op: existing plan flow unchanged for focused-scout cases.
- `AI_LOW_BAR_ISSUE_FILING=false` env var (per IC_R011) skips AskUserQuestion silently, only writes the skip-reason to plan body.
- Existing plan bodies without the new section: continue to work; section only appears when Step 2.5 runs.

No flag deprecations. No breaking changes for any existing plan workflow.

### Related issues
- #516 (IC_R011 Commercial Project Low-Bar Issue Filing — codifies the spirit being mechanically enforced here)
- #523 (broader plugin systematic alignment — sibling, but #524 is finer gap)
- #515 (idd-close skill design gap — sibling, different layer)

## [2.41.0] - 2026-05-03

### Fixed
- **`idd-close` Step 0 false-positive on pre-implementation Strategy/Plan checkboxes** ([kiki830621/ai_martech_global_scripts#515](https://github.com/kiki830621/ai_martech_global_scripts/issues/515)): `idd-close`'s gate scanned `Strategy` + `Implementation Plan` + `Implementation Complete > Checklist` as equal sources, but `idd-implement` Step 5 only writes back to its own `## Implementation Complete > ### Checklist` subsection — never PATCHes the pre-implementation Strategy/Plan comments. Result: complete IDD-lifecycle issues (work done, Implementation Complete fully `- [x]`) still showed 8+ stale `- [ ]` in Strategy/Plan, refusing close until user manually `gh api PATCH`ed both comments. Observed in #455 + #510 close, 2026-05-03.

### Added
- **Pre-implementation supersession check** in `idd-close` Step 0 (`skills/idd-close/SKILL.md`): when `## Implementation Complete > ### Checklist` exists and **all** its items are `- [x]`, that subsection is recognized as the canonical state of truth and `Strategy` / `Implementation Plan` `- [ ]` items are auto-superseded (skipped from gate). Logged as `(superseded by Implementation Complete > Checklist)` for audit trail.

### Why
The original Step 0 spec implicitly assumed `idd-implement` Step 5 syncs all checkbox sources, but the actual implementation only writes the canonical `## Implementation Complete > ### Checklist`. Strategy/Plan are pre-implementation **snapshots** — they record design intent at diagnose/plan time, and shouldn't function as a ship gate after the canonical implementation record exists. Strategy A from #515 diagnosis (header-based supersession) was chosen over B (sync-at-write — adds idd-implement Step 5 complexity, error-prone PATCH fan-out) and C (narrow gate — too aggressive, loses Strategy/Plan defensive coverage when Implementation Complete is missing/partial).

### Backward compatibility
- Legacy issues without `## Implementation Complete` (idd-implement never ran): unchanged, full spec table still scanned.
- Issues with `## Implementation Complete` but containing any `- [ ]`: supersession **not** triggered; falls back to full spec scan (defensive — catches both pre-impl AND post-impl unchecked items).
- Issues already manually `PATCH`ed via the workaround: continue to pass (Strategy/Plan items already `- [x]`; gate succeeds via either the supersession path or the legacy path).

No flag deprecations. No breaking changes for any existing close workflow.

### Spec table update
The `Step 0 > 掃描範圍` table in `skills/idd-close/SKILL.md` now documents the supersession rule explicitly: Strategy and Implementation Plan rows note `**Superseded** when Implementation Complete > Checklist 全 [x]`; Implementation Complete > Checklist row notes that triggering supersession requires all items to be `- [x]`.

## [2.40.0] - 2026-05-03

### Added
- **`--cwd` flag propagated to all cwd-aware sub-skills**: `idd-diagnose`, `idd-implement`, and `idd-verify` now accept `--cwd /path/to/local/clone` with the same semantics as `idd-all` v2.39.0. Each sub-skill's Step 0 parses `--cwd`, derives `$CWD` and `$GITHUB_REPO` from origin remote, and applies a substitution rule to all subsequent `git`/`gh` calls.
- **`references/cross-repo-cwd.md`**: Single source of truth for the `--cwd` convention — resolution algorithm (BSD-sed-compatible), substitution table (`git X` → `git -C "$CWD" X`, `gh issue/pr/repo X` → `gh ... -R "$GITHUB_REPO"`), failure modes, sibling-flag interaction (`--target` for read-only vs `--cwd` for git-writing skills).
- **`idd-all` Phase 1/2/3a/4 forwarding**: When `idd-all` invokes a sub-skill, it now appends `--cwd "$CWD"` (for git-writing skills) or `--target "$GITHUB_REPO"` (for read-only skills like `idd-issue`) to the args string. Without this, sub-skills would inherit Claude Code's session-level cwd and operate on the wrong repo — silently committing to repo A while user expected repo B.

### Changed
- **`idd-diagnose` argument-hint** advertises `--cwd /path/to/clone`.
- **`idd-implement` argument-hint** advertises `--cwd /path/to/clone` alongside `--pr` / `--no-pr`.
- **`idd-verify` argument-hint** advertises `--cwd /path/to/clone` alongside `--pr` / `--commits` / `--branch` / `--since`.
- **`idd-all` Phase 2 / 3a / 4 / Phase 4 follow-up creation**: explicit `--cwd "$CWD"` / `--target "$GITHUB_REPO"` propagation (was: implicit cwd inheritance via Skill tool).

### Why
v2.39.0 introduced `--cwd` only on `idd-all`, but the orchestrator's primary job is to invoke sub-skills via the Skill tool. Skill calls inherit Claude Code's session-level cwd, not anything `idd-all` resolved internally — so sub-skills would still operate on the wrong repo. This release closes that gap by extending the convention to every sub-skill that does local git ops, plus updating `idd-all` to forward the flag explicitly.

### Backward compatibility
Omitting `--cwd` reads from session `pwd` — identical to v2.39.0 behavior. No flag deprecations. Single-repo workflows (the common case) are unchanged.

## [2.39.0] - 2026-05-03

### Added
- **`idd-all --cwd /path/to/clone` flag**: Per-invocation override that decouples the orchestrator from Claude Code's session-level working directory. Previously, running `idd-all` on a repo other than the one your session started in required exiting Claude Code and re-launching with `cd <path>` first — because Skill tool calls inherit session cwd and don't follow mid-session `cd`. New `--cwd` flag breaks that friction; cross-repo orchestration (e.g. thesis work in repo A, want pipeline on dependency repo B) now works without session restart.
- **Step 0.2 "Resolve Working Tree"**: Explicit phase that derives `$CWD` from `--cwd` flag (or falls back to session `pwd`) and `$GITHUB_REPO` from `git -C $CWD remote get-url origin`. All subsequent phases reference these variables instead of relying on cwd defaults.
- **Improved abort messages**: Phase 0.2/0.3 abort guidance now includes `--cwd /path/to/clone` as an explicit alternative to `cd $path && claude`. Failure Modes table grew 3 new rows for `--cwd` validation errors.
- **Cross-repo invocation example** in Examples section: `/idd-all #43 --cwd /Users/example/Developer/macdoc/packages/ooxml-swift`.

### Changed
- All `git` calls in idd-all use `git -C "$CWD" ...` (was: implicit cwd)
- All `gh` calls in idd-all use `gh -R "$GITHUB_REPO" ...` (was: implicit cwd repo detect)
- `argument-hint` updated to advertise the new flag

### Backward compatibility
- Omitting `--cwd` reads from session `pwd` — identical to v2.38.0 behavior. No flag deprecations.

## [2.38.0] - 2026-05-02

### Added
- **`idd-diagnose` Step 3.7**: Calls `~/bin/idd-route recommend` after Complexity Assessment. Injects "Recommended Agent" section into diagnosis comment with confidence + expected metrics + per-candidate stats + reasoning. Powered by data-driven recommendation against `<repo>/.claude/.idd/routing-stats.jsonl` + global mirror at `~/.cache/idd-route/stats.jsonl`. Falls back to static heuristic on cold start.
- **`idd-verify` Step 5d**: Calls `~/bin/idd-route record` after findings post + triage. Captures (issue, agent, complexity, scope_files, scope_loc, signals, round_trips, blocking, medium, low, followups) + initial outcome=in_review. Append-only JSONL.
- **`idd-close` Step 4.5**: Calls `~/bin/idd-route update-outcome` after issue close. Appends a follow-up record with outcome=merged or outcome=abandoned (auto-detected from `gh pr view --json merged`). Original in_review record from idd-verify Step 5d stays for audit. Requires `idd-route-swift` v0.3.0 (P2 of plan); gracefully no-ops on `command not found`.
- **`references/agent-routing.md`**: Canonical contract for IDD ⇄ idd-route boundary. Lifecycle integration (diagnose recommends, verify records, close finalizes), graceful-skip semantics when binary missing, signal extraction conventions, opt-out mechanisms (kill-switch flag / per-project / per-machine config / uninstall).

### Changed
- All three new step blocks gracefully no-op via `command -v idd-route` check — IDD flow is unchanged for users who don't install the companion `idd-route` plugin.
- Marketplace migration: this is the first issue-driven-dev release shipping in `PsychQuant/issue-driven-development` (the new dedicated marketplace). Full 63-commit history preserved via `git filter-repo` from the previous home (`PsychQuant/psychquant-claude-plugins`). `git log -- plugins/issue-driven-dev/` shows complete evolution since v1.0.0.

## [2.37.0] - 2026-05-02
### NEW: External-agent / PR mode for `idd-verify` + use-case routing reference

Closes a structural gap: `idd-verify` previously assumed Claude was always the implementer (operating on `git diff` / `HEAD~1`). When implement is delegated to another agent (Codex via `codex exec`, Copilot Workspace, remote claw on PsychQuantClaw), the change set lives in a PR or remote branch — current verify couldn't reach it.

#### `idd-verify` new input source flags

| Flag | Mode | Diff source |
|------|------|------------|
| `--pr <N>` | PR mode | `gh pr diff <N>` (with `gh pr checkout` so reviewer agents see file context); auto-restore original branch after verify |
| `--commits <N>` | Local mode | `HEAD~N..HEAD` |
| `--since <ref>` | Local mode | `<ref>..HEAD` |
| `--branch <name>` | Branch mode | `git diff origin/<default>...<name>` |
| (no flag) | **Auto-detect** | Count `Refs #N` commits since `origin/<default>` → if N>0 use HEAD~N; else `gh pr list --search "#N in:body" --state open` → AskUserQuestion to pick |

Auto-detect catches the common "I cloned this repo, Codex committed 3 things, I forgot `--commits 3`" scenario without silently switching modes.

#### Issue ↔ PR correspondence gate (PR mode iron rule)

`--pr <N>` runs a hard gate before invoking the 6-AI ensemble:

- `gh pr view --json body` → grep `Refs #N` patterns into **discovered set**
- PR body has zero `Refs #N` → **ABORT** with "violates IDD discipline; add `Refs #N` and retry"
- User passed `#98` but PR doesn't ref #98 → **ABORT** with "correspondence broken"
- PR refs `{#98, #105}` but user only passed `#98` → **AskUserQuestion** to confirm scope

A PR without any issue ref is an untrackable change. IDD's audit value evaporates if the PR-issue link doesn't exist.

#### PR-as-master cross-post

PR mode flips master comment location from issue → PR (external agent owners work in PR view; never see issue comments). Each ref'd issue receives a 1-line pointer comment back:

```markdown
## Verify (via PR #123)
**Result**: PASS — no blocking findings
**Full report**: https://github.com/owner/repo/pull/123#issuecomment-NNN

This issue's findings: see "#98" section in the linked report.
```

Capture-master-URL-then-write-pointer SOP enforced (preventing the recurring bug class where pointer URLs accidentally referenced earlier diagnosis / implementation comments instead of the actual verify report).

#### NEW reference: `references/external-agent-delegation.md`

Single source of truth for IDD ⇄ external agent contract. Covers:

- 4-phase delegation impact matrix (diagnose / implement / verify / close)
- Hands-off principle (no babysitting external agents; strict verify + opt-in fix takeover)
- Three input modes + auto-detect resolution algorithm
- Issue↔PR correspondence gate
- PR-as-master cross-post + working tree handling
- Out-of-scope items deferred to v2 (`--takeover`, `idd-handoff`, force-push detection)

#### NEW reference: `references/usecase-routing.md`

Discoverability gap fix: 24-row table mapping common scenarios → exact skill chain + flags + contract doc. Covers single-issue, batch, cluster-PR, external-agent (PR/commits/branch/auto), Plan tier, Spectra-warranted, bundle close, Spectra-bridge, multi-repo monorepo. Plus a top-of-doc decision tree ("你正要做什麼？") for users who don't know which entry point to start from.

Linked from CLAUDE.md (Claude-facing) and README.md (human-facing) so both audiences find it.

#### Touched files

- `skills/idd-verify/SKILL.md` — argument-hint, description, allowed-tools, Cluster-PR mode section, External-agent / PR mode section (new), 參數 section, Step 0 TaskCreate list (+ resolve_input_source / gate_pr_correspondence / post_master_and_pointers / restore_working_tree), Step 0.5 (new), Step 0.7 (new), Step 1 multi-source, Step 4 master-pointer rules per mode, report format examples
- `references/external-agent-delegation.md` — new
- `references/usecase-routing.md` — new
- `CLAUDE.md` — Use-Case Routing section (new) before Multi-issue Invocation
- `README.md` — Use-Case Routing + External-Agent Verify sections (new) before Multi-issue Invocation

#### Backward compatibility

Single-issue invocation `idd-verify #42` without flags still works exactly as v2.36 in the common case (no Refs commits, no open PRs → falls back to `HEAD~1`). Auto-detect only activates AskUserQuestion when ambiguous; never silently switches modes. Cluster-PR mode (`#34 #36 #38`) unchanged. No flag deprecations.

## [2.35.0] - 2026-04-30
### NEW: `scripts/process-attachments.sh` + `rules/process-attachments.md` — attachment 上下游處理協定

Closes a recurring gap: `gh issue view --json` 抓不到 issue body 含的 user-attachments docx/pdf 內容,IDD skills 過去全程沒處理 → diagnosis 漏關鍵 source-of-truth(歷史案例:kiki830621/collaboration_liu-thesis-analysis#21 摘要 docx 結尾段落「mismatch / SP 作為機制 / construct mapping」三條 narrative bridge 因 idd-diagnose 沒讀附件被遺漏,後續 spectra-propose 重建 design/spec/tasks 全部要回頭補)。

**設計選擇**:把機械工作(detection / curl / sha256 / manifest write / diff check / disk verify)放進 `scripts/process-attachments.sh` helper,**不**依賴 SKILL.md 文檔 link 讓 Claude follow — shell call 一定執行,文檔 link Claude 不一定 follow。SKILL.md 只 call `bash $CLAUDE_PLUGIN_ROOT/scripts/process-attachments.sh {download|check|verify} <NUMBER>`,parse 部分(docx → text)由 Claude 用 MCP tool(che-word-mcp / che-pdf-mcp / Read)處理,因為 parse 本來就需要 LLM 介入。

### Helper script: 3 個 commands

| Command | 用途 | 主要 caller | Exit code 0 / 1 |
|---------|------|-------------|-----------------|
| `download <N>` | 偵測 issue body/comments 的 attachment URL,curl 下載到 `.claude/.idd/attachments/issue-N/`,寫 `_manifest.json` | idd-diagnose Step 1.5 / idd-issue | 0=完成或無 attachment;1=部分下載失敗(error 條目寫進 manifest) |
| `check <N>` | 確認 manifest 涵蓋當下 issue attachment list;偵測 diagnose 後新增 | idd-implement Step 1.2 / idd-verify Step 1.5 / idd-report | 0=up-to-date;1=manifest missing 或有新增(警告但不 auto-repair) |
| `verify <N>` | 確認 manifest 列出的檔案在 disk 上還在 | idd-close Step 1.4 | 0=all present;1=部分被搬走/刪掉(警告但不 abort close) |

Repo 自動從 walk-up config 解析(支援新 `.claude/.idd/local.json` / 舊 `.claude/issue-driven-dev.local.json` / 更舊 `.claude/issue-driven-dev.local.md` YAML frontmatter);可用 `--repo owner/repo` 顯式 override。`IDD_CALLER` 環境變數記錄到 manifest `fetched_by` 欄位作 audit。

### Changed

<!-- (formerly: 上下游責任分工) -->

- **上游下載(`idd-issue`, `idd-diagnose`)** — call `download` 機械抓取 + manifest;Claude 後續用 MCP-first parser 讀內容(`.docx` → che-word-mcp、`.pdf` → che-pdf-mcp、圖片 → Read tool;fallback pandoc / pdftotext)
- **下游檢查(`idd-implement`, `idd-verify`, `idd-close`, `idd-report`)** — call `check` 或 `verify`,缺漏輸出警告引導使用者重跑 idd-diagnose,**不 auto-fetch**(避免 mask 上游 skill bug)
- **不適用** — idd-list / idd-config(不分析 issue 內容)

### Manifest schema(`_manifest.json`)

```json
{
  "issue": 21,
  "fetched_at": "2026-04-30T03:13:02Z",
  "fetched_by": "idd-diagnose",
  "files": [
    {"filename": "1.docx", "url": "https://...", "sha256": "2ae0...", "size_bytes": 16363}
  ]
}
```

下載失敗的條目改為 `{filename, url, error: "download_failed"}`。

### Namespace 重組:`.claude/.idd/`

統一所有 idd 工作流檔案到 `.claude/.idd/`:

```
.claude/.idd/
  ├── local.md         # was .claude/issue-driven-dev.local.md
  ├── local.json       # was .claude/issue-driven-dev.local.json
  ├── state/
  │   └── bridge.json  # was .claude/state/idd-bridge.json
  └── attachments/
      └── issue-NNN/   # 新功能
```

理由:idd config + state + attachments 屬於 issue 工作流,不該散在 `.claude/` root 跟 `.claude/state/` 兩處;統一到 `.claude/.idd/` 子目錄讓 namespace 收斂,協作者一看就知道「這些是 IDD 的東西」。

### Backward compat

Walk-up search 同時找新舊路徑,**新路徑優先**;偵測到 legacy(`.claude/issue-driven-dev.local.json` / `.claude/state/idd-bridge.json`)印一行 migration hint 但 skill 仍正常運作。新 install 一律寫新路徑(config-protocol.md `When skills should write back to config` 段落更新)。

Migration 命令:

```bash
cd <repo-root>
mkdir -p .claude/.idd .claude/.idd/state
[ -f .claude/issue-driven-dev.local.json ] && mv .claude/issue-driven-dev.local.json .claude/.idd/local.json
[ -f .claude/issue-driven-dev.local.md ] && mv .claude/issue-driven-dev.local.md .claude/.idd/local.md
[ -f .claude/state/idd-bridge.json ] && mv .claude/state/idd-bridge.json .claude/.idd/state/bridge.json
```

### Changed
- **NEW** `plugins/issue-driven-dev/scripts/process-attachments.sh`(150 行 bash + python3 inline,3 個 commands;支援 walk-up config 含 .md frontmatter fallback)
- **NEW** `plugins/issue-driven-dev/rules/process-attachments.md`(薄薄的:scope / storage / manifest schema doc / parser strategy / reference convention / .gitignore guidance / 6 條 iron rules;機械邏輯不重複,引用 helper script)
- `skills/idd-diagnose/SKILL.md` — Bootstrap Task List 加 `download_attachments`;Step 1.5 改為 `bash $CLAUDE_PLUGIN_ROOT/scripts/process-attachments.sh download $NUMBER` + Claude 後續 parse
- `skills/idd-implement/SKILL.md` — Bootstrap Task List 加 `check_attachments`;Step 1.2 改為 `bash ... check $NUMBER`,exit 1 警告不 abort
- `skills/idd-verify/SKILL.md` — Bootstrap Task List 加 `check_attachments`;Step 1.5 改為 `bash ... check $NUMBER`,把 attachment path 塞進 reviewer agent prompt 作 source-of-truth
- `skills/idd-close/SKILL.md` — Bootstrap Task List 加 `check_attachments`;Step 1.4 改為 `bash ... verify $NUMBER`,disk integrity check
- `references/config-protocol.md` — Walk-up algorithm 雙路徑;first-run write 寫新路徑;新增 Migration command
- `rules/spectra-bridge.md` — bookmark path 全面換新;Hard rule #6 加 backward compat 條款
- `CLAUDE.md` — 新增「Attachments」「Namespace Migration」段

### Iron rules added

- 下載 = mandatory for upstream(idd-diagnose 偵測到 attachment URL 必須下載,不可跳過)
- Reference by path, never by URL(comment / report 一律用 repo 相對 path)
- Failure must be visible(下載 / parse 失敗一律輸出警告,禁止靜默)
- Downstream never auto-repairs upstream(下游發現 manifest 缺漏 → 警告 + 引導,不偷偷補抓)
- Storage location is fixed(`.claude/.idd/attachments/issue-{NNN}/`,skill 不允許各自選位置)
- Script is source of truth(機械工作由 helper script 處理,SKILL.md 不得 inline 重新實作)

### Out of scope (留下次)

- `idd-issue` 處理「下載別人 issue 的 attachment」(目前只處理「上傳本地素材」,反方向)
- `idd-report` / `idd-all` 的 attachment check
- `idd-config` 的 auto-migrate 命令(目前只在 walk-up 印 hint,沒主動搬)
- `.gitignore` template 自動生成

## [2.33.0] - 2026-04-28
### NEW: `MANIFESTO.md` — methodology thesis

Formalizes the IDD methodology argument as a standalone document, separating "what the plugin does" (README) from "why this is a methodology not a workflow tool" (MANIFESTO).

### Changed

<!-- (formerly: Thesis) -->

> **TDD writes tests. SDD writes specs. IDD solves bugs.**
> 前兩個是手段，IDD 是目的。

### Document structure

- **三 methodology 各自回答的問題** — TDD/SDD/IDD 對應 verification unit；只有 IDD 給出 DONE definition
- **5-axis 解 bug 能力拆解** — diagnosis quality / fix completeness / verification independence / regression prevention / audit traceability。TDD 覆蓋 1.5/5，SDD 覆蓋 0/5，IDD 覆蓋 5/5
- **Verification × Closure 兩個正交軸** — TDD/SDD 在 verification axis 高，但在 closure axis 是 0；IDD 兩軸都正
- **Falsifiability strict superset** — formal proof: IDD ⊋ TDD ∪ SDD via Step 3 RED→GREEN inheritance + spectra-apply conformance inheritance + Step 1.6 semantic gate
- **TDD/SDD ⊂ IDD 的包含關係** — TDD/SDD 是 IDD 的 special case，不是並列方法論
- **Case study: che-word-mcp #56 cluster** — empirical proof. 30 findings via 6-AI verify, 5 sub-stack rounds, v3.13.0-v3.13.5 共 6 個 patch release, zero zombie issues. 對照假想 TDD-only 路徑會 leak 29/30 findings 成為使用者後續半年才陸續報的獨立 bug。
- **5 個 Skill = 5 個 Checkpoint** — 人決定，AI 執行
- **這個 plugin 不是什麼** — disclaimer (不是 issue tracker、不是 GitHub workflow automation、不是 ceremony for ceremony 的 process)
- **一句話總結** — 「TDD 跟 SDD 都驗證『對』，只有 IDD 驗證『完』」

### Changed
- **NEW** `plugins/issue-driven-dev/MANIFESTO.md` (~1100 字)
- **README.md** — opening 加 thesis blockquote + link 到 MANIFESTO.md
- **CLAUDE.md** — 「設計哲學」段加 link 到 MANIFESTO.md，標明本段是濃縮版

### Changed
No code changes. New artifact, opt-in reading. Plugin behavior identical to v2.32.0.

### Why now

`che-word-mcp` 是第一個用 IDD 從 v3.0 一路打到 v3.15 的大專案，#56 cluster 是 IDD 解 bug 能力的 empirical demo。把抽象論述跟具體 case study 一起寫進 MANIFESTO，讓 IDD 從「個人 plugin 的 README 描述」升級為「可被引用的 methodology 論述」。

## [2.32.0] - 2026-04-28
### NEW two protocols closing real-world workflow gaps

Two recurring failure modes observed in real IDD usage now have explicit, mandatory protocols.

#### Feature 1: `rules/tagging-collaborators.md` — collaborator-list-driven `@`-mention

Any IDD skill that posts `@xxx` to GitHub must follow a 5-step protocol:

1. **Detect intent** — `--mention <login>` flag or natural-language ("tag X" / "ping X" / "通知 X")
2. **Fetch real list** — `gh api repos/$REPO/collaborators` (+ org members for org repos); training-data / chat-history / git-log handles are forbidden
3. **Resolve** — fuzzy match against `login` + `name` field; unique match → use, otherwise fallback
4. **AskUserQuestion fallback** — 0 or 2+ matches → menu populated from the real collaborator list, not guessed
5. **Verify pre-post** — grep `@\w+` from body, every token must be in the verified set, otherwise abort

Skills with explicit `--mention <login>[,<login>...]` flag: `idd-issue`, `idd-comment`. Other skills (`idd-diagnose`, `idd-implement`, `idd-verify`, `idd-close`) reference the rule from their Step 0 task list — the protocol applies whenever prose contains `@xxx` regardless of how it got there.

Why now: in PsychQuant/contact-book#96 the AI happened to resolve "Hardy" → `@Hardy1Yang` correctly via `gh api`, but only because of careful prompting — without the protocol formalized, the next call could pick a hallucinated handle, ping the wrong person, and the notification can't be undone. GitHub mentions are an irreversible side effect; the rule is mandatory not advisory.

#### Feature 2: `rules/spectra-bridge.md` — preserve and resume spectra context across IDD detours

When `spectra-discuss` is interrupted mid-flow to invoke an IDD skill (e.g. "let me capture this finding to the issue"), the user previously had to re-explain the topic and assumptions on return. New bridge protocol:

- **Step 0.7 Detect** in IDD skills: trigger `SPECTRA_BRIDGE_ACTIVE=1` if any signal fires — `--resume-spectra="<topic>"` flag, `--source` contains `spectra-discuss`, `spectra list --json` shows in-flight changes, or `.claude/state/idd-bridge.json` already exists
- **Step N-1 Bookmark**: write `.claude/state/idd-bridge.json` with `spectra_topic` (verbatim), `issue_number`, `idd_action`, `idd_action_url`, `open_questions[]`, `next_step_hint`
- **Step N Resume Prompt**: emit a clearly-delimited `↩ Resume spectra-discuss` block with a copy-pasteable `/spectra-discuss <topic>...` prompt the user can paste back

`idd-comment` is the first skill to implement the bridge end-to-end (Step 0.7 detect, Step 7 bookmark + resume prompt). `idd-issue` and `idd-edit` will gain it in subsequent versions; the rule defines the contract for all skills.

Hard rules: never auto-invoke `/spectra-discuss` (user controls pacing); never paraphrase `spectra_topic` (user's wording carries assumptions); resume prompt is the actual recovery — bookmark file is convenience.

### Changed
- **NEW `rules/tagging-collaborators.md`** — 5-step protocol with examples, hard rules, implementation contract for skill authors
- **NEW `rules/spectra-bridge.md`** — detection signals, bookmark schema, resume prompt format, future-compat with spectra-side complement
- **`skills/idd-comment/SKILL.md`** — Step 0 task list expanded (added `detect_spectra_context`, `resolve_mentions`, `verify_mentions`, `spectra_bridge_resume`); new Step 0.7 (Detect Spectra Context), Step 2.5 (Resolve Mentions), Step 3.5 (Verify mentions), Step 7 (Spectra Bridge Resume Prompt); two new flags `--mention <login>[,<login>...]` and `--resume-spectra="<topic>"`; two new examples (`Note with mention`, `Spectra-bridge resume`); two new 鐵律 entries
- **`skills/idd-issue/SKILL.md`** — Step 0 task list adds `resolve_mentions`; Step 2 gathers `Stakeholders` (point 5); new Step 2.6 (Resolve Mentions); rule reference in 鐵律
- **`skills/idd-diagnose/SKILL.md`** — Step 0 footnote: tagging in diagnosis comment must follow `rules/tagging-collaborators.md`
- **`skills/idd-implement/SKILL.md`** — same footnote for Implementation Plan / Complete comments
- **`skills/idd-verify/SKILL.md`** — same footnote for Verify findings comments
- **`skills/idd-close/SKILL.md`** — same footnote for Closing Summary comments
- **`CLAUDE.md`** — new top-level sections "Tagging Collaborators (v2.32.0+)" and "Spectra ↔ IDD Bridge (v2.32.0+)"
- **No breaking changes**. Existing skills work as before; the new flags are opt-in. Skills without `--mention` flag still scan body for `@xxx` tokens and route through the protocol — but only when tokens are present, so empty-mention flows are unaffected.

### Why now

Two failure modes observed in PsychQuant/contact-book#96 (the ContactBook cloud-data-layer architecture decision):

1. The AI was asked to "tag Hardy" — happened to resolve correctly only because the human had reflexes to verify; the protocol formalizes what was previously ad-hoc luck.
2. The conversation pivoted: spectra-discuss → idd-comment (to capture findings + tag Hardy) → user wanted to resume spectra-discuss but the session state was lost. The bridge fixes this for the next person running the same flow.

Both gaps are skill-level (every IDD skill that posts to GitHub needs them), so they live as rules and are referenced from each skill's Step 0 — same pattern as `sdd-integration.md` for the spectra escalation protocol.

## [2.31.0] - 2026-04-27
### NEW `idd-config` skill — independent entry for config lifecycle

Filling a long-standing gap where `.claude/issue-driven-dev.local.json` setup, inspection, and predicate debugging were only available as side effects of `idd-issue` Step 0.5.

### Changed
- **NEW `skills/idd-config/SKILL.md`** with four subcommands:
  - `show` (default, no args) — prints resolved target + cwd-aware predicate trace from current `.claude/issue-driven-dev.local.json`. Walks up filesystem to find config (eslint/tsconfig pattern). Reports candidates / groups / `ask_each_time` if present.
  - `init` — interactive first-time setup. Equivalent to `idd-issue` Step 0.5.E fork-aware detection, but as a standalone command so users can configure before creating any issue. Detects fork via `gh repo view --json isFork,parent`; for forks, presents three-option AskUserQuestion (Upstream / Own fork / Both). Writes `github_repo` + optional `tracking_upstream`; "Both" mode writes an ad-hoc `groups[]` with primary + tracking entries.
  - `validate` — JSON schema check + `gh repo view` existence verification + predicate-key sanity (warns on unknown `when.*` keys). Validates groups (exactly one primary), `github_repo` regex, etc.
  - `which` — dry-run resolution at current cwd. Shows step-by-step trace of Phase 0.5 (path-class predicates) and optionally Phase 2.5 (with `--title <T>` / `--label <L>` to evaluate content predicates). Helps debug "why did `idd-issue` route to repo X instead of Y?"

- **No breaking changes**. `idd-issue` Step 0.5.E fork-detection is retained for users who prefer creating their first issue immediately. A future v3.0 may delegate to `idd-config init`, but v2.31.0 keeps both entry points functional.

### Why now

The IDD plugin's monorepo + multi-repo support has grown sophisticated since v2.25.0 (six-mechanism resolution, candidates with predicates, groups with cross-link tracking), but config management remained tied to `idd-issue`. Real-world use cases:

- Setting up a new project where you want to verify config before filing the first issue
- Debugging "this issue went to the wrong repo" by replaying the resolution at cwd
- Validating a hand-edited config file
- Inspecting which candidate matches at the current cwd

These all required either side-effect-creating `idd-issue` runs or manual JSON editing. `idd-config` is the missing read/inspect/init layer.

## [2.30.0] - 2026-04-26
### Data preservation hard rule in `idd-issue` + extra-requirements channel in `idd-implement`

Two long-standing gaps surfaced during real-world IDD use on the gukai spondylodiscitis project (`kiki830621/collaboration_gukai#4` and `#5`). Both were fixed as additive changes — existing flows are untouched.

### Changed
- **`idd-issue` — 資料保留鐵律 (HARD RULE)**

  - Step 1 renamed `讀取來源（如果是 .docx）` → `讀取來源並保留所有原始資料` with explicit hardline: "all source attachments uploaded to attachments release by default, without asking; only fall back to manual when MCP extraction is technically impossible".
  - New **Source Type Adapter** table covers `.docx` / `.pdf` / Telegram / Apple Mail / Apple Notes / pasted text / mixed.
  - New **Telegram source 專屬流程**: when chat_id / Telegram URL is referenced, enumerate all attachments via MCP `get_chat_history`, attempt download (or fallback to a specific manual-save prompt listing timestamp + sender + caption + suggested filename — never silently skip).
  - Step 4 renamed `附加圖片（如果有）` → `附加所有原始素材（鐵律：預設全保留）` with mandatory **violation checklist** at the end.
  - **Closes a recurring gap**: SNQ issue (`#5`) PDF + 2 timeline images were originally dropped because skill default was "ask first" — should have been "preserve first".

- **`idd-implement` — `--with-skill` + `--extra` flags**

  - `argument-hint` extended: `[--with-skill <skill>] [--extra '<requirement>']` (e.g., `'#42 --with-skill perspective-writer --extra ''500-800 chars'''`).
  - New **Step 1.5: Resolve Extra Requirements** merges three sources: explicit `--with-skill` flag, `--extra "<text>"` free-text constraint, and auto-detected `透過 X` / `via X` patterns from diagnosis Strategy.
  - Step 2 Implementation Plan template gains optional `### Extra Requirements` section listing the resolved with-skill + extra-text.
  - Step 3 GREEN phase: when `with_skill` set, calls `Skill(skill=...)` instead of direct Edit/Write; sub-skill completes the file write, then idd-implement resumes commit + checklist update.
  - Spectra-warranted complexity (SDD path) ignores `--with-skill` — `spectra-apply` already has sub-skill orchestration; no double-layering.
  - **First-class formalization** of the idd-implement × perspective-writer integration pattern that emerged in `#4` — previously hacked via free-form Implementation Plan bullet, now skill-supported.

### Why these changes

| Gap before 2.30.0 | Failure mode | Fix |
|-------------------|--------------|-----|
| Skill default = "ask before attaching" | Easy to skip when AI plays safe — preservation duty silently shifted to user | Default flipped to "preserve all" with explicit violation checklist |
| No documented way to inject "use skill X for execution" | Each prose deliverable hacks Implementation Plan bullets to mention X-skill — no checklist-level verification that X actually ran | First-class flag + Step 1.5 resolution + Step 5 sync verifies sub-skill invocation |

### Backwards compatibility

- All changes additive. Existing flows without Telegram sources / without `--with-skill` flag behave identically to 2.29.0.
- Configs not touched. `pr_policy`, `candidates`, `groups` semantics unchanged.

---

## [2.29.0] - 2026-04-26
### Two-tier checklist gate in `idd-close`

The structural gate (v2.17.0) catches **honest forgetting** — you can't close an issue with unticked `- [ ]` items. But it can't catch **motivated cheating** — ticking `- [x]` without doing the work. v2.29.0 adds a semantic gate to address the second failure mode.

### Changed
- **`idd-close` Step 1.6 — Semantic Checklist Gate** — for each `- [x]` bullet that passed the structural gate, classify against three keyword patterns and verify the underlying artifact exists:

  | Pattern | Check |
  |---------|-------|
  | Contains test/regression/coverage keywords | `git log --grep="#${N}" -- '**/*test*' ...` must return ≥1 commit |
  | References `openspec/changes/<name>/{proposal,design,tasks,spec}.md` | File must exist |
  | Contains backtick-wrapped file path with extension | Path must appear in `git log --grep="#${N}" --name-only` |
  | No recognized pattern | Skip (counted as "unchecked") |

- **Warn-only behavior** — semantic gate doesn't hard-refuse like the structural gate. Keyword extraction has false positives (e.g. test commit landed in earlier PR), so warnings are presented with AskUserQuestion three-way choice: proceed / investigate / edit checklist.

- **`idd-close` Step 0.5 task list** — added `semantic_gate_check` entry.

- **`idd-close` 鐵律 section** — added "打勾沒做要 warn" rule alongside "沒打勾就不關".

- **`CLAUDE.md` Two-Tier Gate section** — new section comparing structural vs semantic gate, and explicit falsifiability claim that IDD is now strict superset of TDD ∪ SDD on the falsifiability surface (outcome verification inherited from inner methodologies + IDD-only audit-level semantic check).

### Why warn-only and not hard-refuse

The structural gate can hard-refuse because false positives are impossible — either a `- [ ]` exists or it doesn't. The semantic gate works on heuristics: a test commit might legitimately live in a prior PR not referencing #NNN, an external file might be modified by tooling, etc. A hard-refuse on heuristic check would block legitimate closes. The warn + AskUserQuestion approach surfaces the suspicious signal, makes the user explicitly acknowledge it, and lets them either proceed (confirming the heuristic was wrong) or investigate (treating the heuristic as right).

### Changed
No breaking changes. Issues that previously closed cleanly under v2.28.0 still close cleanly under v2.29.0 — the semantic gate adds a warning step but doesn't refuse anything. Issues with semantic mismatches now surface them at close time instead of staying hidden.

## [2.28.0] - 2026-04-26
### `idd-all` SDD path is now unattended

`idd-all` is a fire-and-forget orchestrator — it assumes nobody is watching. Previously the SDD path called `spectra-discuss` and `spectra-apply` directly, with two problems:

1. The middle step `spectra-propose` was missing from the chain.
2. Each spectra skill's built-in `AskUserQuestion` checkpoints would stall the pipeline — `spectra-discuss` paces conversation one question at a time; `spectra-propose` Step 10 asks "Park or Apply?" defaulting to Park; `spectra-apply` Step 4 asks for continue-confirmation.

This release makes the SDD path a true unattended chain.

### Changed
- **`idd-all` Phase 3b** — rewrote as four sub-steps: capture issue context, then call `spectra-discuss` / `spectra-propose` / `spectra-apply` in sequence. Each call passes a long `args` string with explicit instructions to suppress `AskUserQuestion` checkpoints and produce a structured marker line (`Conclusion: ...` / `Change: ...`) that the next step parses.
- **`spectra-propose` chaining** — `idd-all` calls `spectra-apply` itself rather than letting `spectra-propose` chain. This respects the architectural `NEVER invoke /spectra-apply` guardrail in spectra-propose (L267) while still achieving end-to-end automation.
- **New core principle: "Unattended assumption"** — added to idd-all's core principles. Sub-skills' attended-by-default behavior is correct for solo use; idd-all is the one promising "unattended", so it's idd-all's responsibility to override via args, not by modifying sub-skill plugins.
- **Failure modes table** — added entries for spectra-discuss / propose / apply specific failure modes (missing marker line, unrecoverable validation, unfinished tasks).
- **Complexity table footnote** — clarifies that users wanting attended SDD discussion should run `/spectra-discuss` etc. manually, not `idd-all`.
- **CLAUDE.md workflow diagram** — annotated to show idd-all's SDD path is unattended chain; manual SDD path remains attended.

### Changed
No breaking changes for users running `idd-all` from scratch — the SDD path now finishes more reliably (no longer stalls on `Park or Apply` prompt). If you were relying on the prior "abort on user input needed" escape hatch, you now need to run the SDD skills manually instead of `idd-all`. The trade-off matches the orchestrator's stated promise: pick `idd-all` for fire-and-forget, pick manual `/spectra-*` for attended alignment.

## [2.27.0] - 2026-04-26
### PR vs Direct-commit path routing

`idd-implement` now explicitly resolves between two execution paths instead of implicitly following whatever branch the user happens to be on:

- **PR path** — feature branch `idd/<N>-<slug>` + push + `gh pr create`
- **Direct-commit path** — current branch, no push, no PR

Resolution priority (highest first):

1. `--pr` / `--no-pr` flag (per-invocation)
2. Fork detection (`gh repo view --json isFork` true → forced PR path)
3. `pr_policy` config field (`always` / `never` / `ask`, default `ask`)

### Changed
- **`idd-implement`** — added Phase 0.5 PR Decision step; added Phase 5.5 PR creation (idempotent — skips if PR for branch already open). New `--pr` / `--no-pr` flags. argument-hint updated.
- **`idd-close`** — added Step 1.5 PR Gate Check. Refuses close when an open PR references the issue, instructing the user to merge first. Mirrors the "no `--force`" philosophy of the checklist gate.
- **`idd-all`** — explicitly enforces `--pr` when calling `idd-implement` (orchestrator path always = PR path, overriding `pr_policy`). Phase 3a doc clarifies this. Phase 5.5 idempotency means orchestrator's Phase 5 PR creation no longer collides with idd-implement's.
- **Config schema** — new optional `pr_policy` field in `.claude/issue-driven-dev.local.json`. Backward compatible (absent = `ask`).
- **`references/pr-flow.md`** — new canonical contract document. Branch naming, PR body template, decision matrix, all in one place. Three SKILLs link here instead of duplicating.
- **`references/config-protocol.md`** — added `pr_policy` documentation to schema and field reference.
- **`CLAUDE.md`** — new "PR vs Direct-commit Path" section describing the routing.

### Changed
No breaking changes. Existing configs without `pr_policy` default to `ask` (prompts on first `idd-implement`). Existing `idd-all` users see no behavior change — it always was PR-only; this release just makes that contract explicit and consistent with the new flag system.

If you want to opt out of the prompt on a solo / personal repo:

```json
{
  "github_repo": "owner/repo",
  "pr_policy": "never"
}
```

If you want to enforce PR for a team repo:

```json
{
  "github_repo": "owner/repo",
  "pr_policy": "always"
}
```

## [2.26.0] - 2026-04-25
(prior history not migrated to CHANGELOG; see git log)

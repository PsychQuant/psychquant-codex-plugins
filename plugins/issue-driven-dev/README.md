# issue-driven-dev

Human defines the problem, AI solves it.

## What is this?

A Codex plugin that enforces issue-driven development as a complete methodology:

1. **Every change starts with an issue** — the single source of truth
2. **Every issue is diagnosed before implementation** — no guessing
3. **Every implementation is scope-controlled** — no creep
4. **Every completion is independently verified** — no "looks good enough"
5. **Every closure is documented** — knowledge preserved

## Why?

Each skill guards against a specific failure mode:

| Failure | Without this plugin | With this plugin |
|---------|---------------------|-----------------|
| No documentation | Changes with no recorded reason | Every change traces to an issue |
| Surface-level fixes | Patch symptoms, root cause returns | Diagnosis required before implementation |
| Scope creep | Fix #42, refactor 3 unrelated files | Scope guardian flags unrelated changes |
| False confidence | "Should work" → ship broken code | Independent AI verification (Codex) |
| Lost knowledge | "What did we do?" 3 months later | Mandatory closing comment |

## Skills

```
idd-issue → idd-diagnose → idd-implement → idd-verify → idd-close
    ①            ②              ③              ④            ⑤
```

| Skill | Purpose |
|-------|---------|
| `idd-issue` | Create well-documented GitHub Issue with original quotes and images |
| `idd-diagnose` | Find root cause (bug) or analyze requirements (feature/refactor) |
| `idd-implement` | Scope-disciplined implementation with TDD |
| `idd-verify` | Independent verification using Codex CLI (gpt-5.5) |
| `idd-close` | Closing comment documenting problem, root cause, solution, verification |

## Quick Start

```bash
# In Codex CLI
codex
/plugins

# Install `issue-driven-dev`, then start a new thread
```

在新 thread 的用法：

```text
請用 issue-driven-dev:idd-issue 建立 issue：upload button doesn't work on mobile
請用 issue-driven-dev:idd-diagnose #42
請用 issue-driven-dev:idd-implement #42
請用 issue-driven-dev:idd-verify #42
請用 issue-driven-dev:idd-close #42
```

若要讓 Codex 自己挑 plugin，也可以直接描述任務；但要精準指定時，請用完整 skill 名稱 `issue-driven-dev:idd-*`。

## Codex CLI 安裝後會改什麼

實測（2026-04-21）透過 Codex CLI / Plugins 目錄安裝後，會有兩個關鍵變化：

1. `~/.codex/config.toml` 會新增或更新：
   - `[plugins."issue-driven-dev@psychquant-codex-plugins"]`
   - `[marketplaces.psychquant-codex-plugins]`
2. `~/.codex/plugins/cache/psychquant-codex-plugins/issue-driven-dev/<version>/`
   會出現 plugin cache

若只有 `enabled = true` 但沒有 cache，runtime 可能仍顯示：

```text
failed to load plugin: plugin is not installed
```

所以判斷安裝是否真的成功，請看：

- `~/.codex/plugins/cache/psychquant-codex-plugins/issue-driven-dev/`
- 新 thread 是否看得到 `issue-driven-dev:idd-list`、`issue-driven-dev:idd-verify` 等 skills

## Configuration

On first use, creates `.claude/issue-driven-dev.local.md`:

```yaml
---
github_repo: "owner/repo"
github_owner: "owner"
attachments_release: "attachments"
---
```

## Requirements

- `gh` CLI authenticated with GitHub
- [OpenAI Codex CLI](https://github.com/openai/codex) installed (for `idd-verify`)
- ChatGPT Pro account (for Codex gpt-5.5)

# Claude Target Skill Template

這是 `plugin-create` 寫入 Claude plugin 的 literal output template，不是目前
Codex skill runtime 的可執行指令。

```yaml
---
name: "{skill-name}"
description: |
  {skill description}
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash
  - AskUserQuestion
---
```

```markdown
# {Skill Title}

## Purpose

{TODO: describe what this skill does}

## Execution Steps

### Step 1: {TODO}

{TODO}
```

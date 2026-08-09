---
name: checklist-visibility
description: "Make multi-step work visible in a Codex plan so no required step is silently omitted. Use when a task has three or more steps, or when a referenced skill supplies a task table that must be tracked exactly."
---

# Checklist Visibility

When starting any task with three or more steps, create a Codex plan before executing the first step. This skill is a manual planning discipline; Codex does not run it as an automatic hook.

## Rules

1. **Every step equals one plan item.** Do not combine multiple independently verifiable steps into one item.
2. **Create the full plan first, then execute.** Record every known step with `pending` status before starting work.
3. **Creative steps get explicit names.** Name items by their actual output, not a vague label.
   - Bad: “Process content”
   - Good: “Read the full transcript and add missing teaching points to the lecture”
4. **Mark one item `in_progress` before starting it, then `completed` only after verification.** Keep at most one item in progress.
5. **Never mark a skipped or partially completed item as completed.** Leave it pending or revise the plan with a clear explanation.
6. **If a skill provides a task table, copy its task boundaries verbatim.** Do not rephrase, merge, or silently omit those items.

Use Codex's plan/task mechanism (for example, the available plan update tool) to create and maintain the checklist. If that mechanism is unavailable, write the same checklist visibly in the task conversation and keep each status current.

## Why

Steps not placed on a visible checklist are easier to skip. Gawande (2009) documented that surgical checklists reduced mortality by 47%. Hales and Pronovost (2006) reported ICU infection rates falling from 11% to 0% with a five-item checklist. The relevant mechanism is visibility: explicit steps reduce omission errors, especially when routine momentum would otherwise carry work past judgment-heavy checks.

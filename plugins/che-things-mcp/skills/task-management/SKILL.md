---
name: task-management
description: Use when the user asks to review or manage tasks, projects, areas, tags, checklists, scheduling, or a GTD workflow in Things 3.
---

# Things 3 Task Management

Use the `things` server supplied by this plugin's `.mcp.json`. The capability names below describe the Things MCP interface; inspect the currently available MCP tools and call the matching capability instead of assuming a host-specific tool prefix.

## Mutation safety gate

- Reading lists, searching, and opening a view are safe when they are relevant to the user's request.
- Do not infer permission to create, update, complete, cancel, move, or delete an item from a request to review or summarize tasks.
- A direct request such as “add this task” authorizes that exact additive action. For ambiguous, batch, destructive, or cross-project changes, preview the targets and obtain explicit confirmation first.
- `empty_trash` and credential changes such as `set_auth_token` always require a direct request plus final confirmation. Never print, store in chat, or otherwise reveal a token value.
- After writes, report the exact items changed and any partial failures. Do not retry a possibly successful mutation unless its result can be checked safely.

## Things 3 Concepts

### Lists (Built-in)

| List | Description | Tool |
|------|-------------|------|
| Inbox | Unprocessed tasks | `get_inbox` |
| Today | Tasks for today | `get_today` |
| Upcoming | Scheduled for future | `get_upcoming` |
| Anytime | Available anytime | `get_anytime` |
| Someday | Deferred tasks | `get_someday` |
| Logbook | Completed tasks | `get_logbook` |

### Organization

- **Areas**: High-level life categories such as Work, Personal, or Health.
- **Projects**: Goal-oriented containers with tasks.
- **Tags**: Cross-cutting labels for filtering.

## API Patterns

### Creating Tasks

The `project` parameter is required for `add_todo`. Use an empty string `""` when the task is not assigned to a project.

```text
# Task in a project
add_todo(name: "Review report", project: "Work")

# Task without a project (explicit)
add_todo(name: "Buy groceries", project: "")

# Task in an area (not in a project)
add_todo(name: "Call family", project: "", area: "Personal")
```

Apply the mutation safety gate before calling these write capabilities.

### Scheduling (`when` parameter)

| Value | Meaning |
|-------|---------|
| `today` | Show in Today list |
| `tomorrow` | Schedule for tomorrow |
| `evening` | Show in today's Evening section |
| `anytime` | Available anytime (default) |
| `someday` | Defer to Someday list |
| `2026-01-20` | Specific date in `YYYY-MM-DD` form |

### Due Dates vs Scheduling

- `when`: When the user wants to work on it (activation date).
- `due_date`: Hard deadline, shown with a warning if approaching.

Do not convert a natural-language date silently when the weekday or time zone could change the intended date. Show the resolved date and ask when ambiguous.

## Common Workflows

### 1. Daily Review

```text
get_today        → See today's tasks
get_inbox        → Process new items
complete_todo    → Mark explicitly selected items done
```

Reading the lists does not authorize `complete_todo`; apply the mutation safety gate before completing anything.

### 2. Weekly Review

```text
get_projects     → Review all projects
get_someday      → Review deferred items
get_upcoming     → Check scheduled tasks
```

### 3. Quick Capture

```text
add_todo(name: "...", project: "")  → Add to Inbox
show_quick_entry                     → Open Things Quick Entry
```

### 4. Project Planning

```text
add_project(name: "New Project", area: "Work")
add_todo(name: "Task 1", project: "New Project")
add_todo(name: "Task 2", project: "New Project")
add_checklist_items(id: "task-id", items: ["Step 1", "Step 2"])
```

### 5. Batch Operations

Use batch operations for multiple items, but show the complete target set and obtain explicit confirmation first:

```text
create_todos_batch    → Create multiple tasks at once
complete_todos_batch  → Complete multiple tasks
move_todos_batch      → Move multiple tasks
update_todos_batch    → Update multiple tasks
delete_todos_batch    → Delete multiple tasks
```

## Tool Categories

### Reading (Safe)

- `get_*`: Retrieve lists or items.
- `search_todos`: Find tasks by query.
- `get_todos_in_project`: Read tasks in a specific project.
- `get_projects_in_area`: Read projects in a specific area.

### Writing (Modifying)

- `add_*`: Create new items.
- `update_*`: Modify existing items.
- `complete_*`: Mark items as done.
- `delete_*`: Move items to trash.
- `move_*`: Change item location.
- `cancel_*`: Mark items as canceled.

### UI Control

- `show_*`: Open Things 3 to a specific view.
- `edit_*`: Open an item in edit mode; do not save an unintended change.

## Best Practices

1. Use batch operations for multiple items only after target preview and confirmation.
2. Always specify the `project` parameter, even when it is an empty string.
3. Search before creating tasks or projects to avoid duplicates.
4. Process Inbox regularly, but do not modify its contents without permission.
5. Set due dates sparingly and only for real deadlines.

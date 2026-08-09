---
name: list-folders
description: "List all Apple Notes folders grouped by account Use when the user asks for list-folders or needs this workflow's documented capabilities."
---

# List Folders

Call `list_folders` and present the result grouped by account (iCloud / On My Mac).

Show:
- Account name as heading
- Folder names as a list
- Note counts if easy to obtain (or skip — keep it fast)

Hide folders where `is_hidden` is true (system containers).

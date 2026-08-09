---
name: chats
description: "Show recent Telegram conversations Use when the user asks for chats or needs this workflow's documented capabilities."
---

# Recent Telegram Chats

1. Check auth status with `auth_status` — if not "ready", guide the user through authentication
2. Use `get_chats` to list recent conversations (default limit: 20)
3. Present chats grouped by type (private, group, channel) with last message preview

---
name: feed
description: Full feed run for 2ndorder: fetch RSS events, add tweets, render the per-person feed. Use when the user runs /feed [--days N] [--new].
---

# feed

1. `./2ndorder.py fetch --days N` (default 7). Mention any `!` errors at the end.
2. Follow the **tweets** skill (`.agents/skills/tweets/SKILL.md`) with the same window.
3. `./2ndorder.py feed --days N [--new]` and show the output.
4. If people who aren't in `people/` show up repeatedly as guests in the new events, list up to 3 as "worth discovering" (don't write candidates; that's /discover).

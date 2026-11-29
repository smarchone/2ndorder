---
name: feed
description: Full feed run for 2ndorder: fetch RSS events, add tweets, render the per-person feed. Use when the user runs /feed [--days N] [--new].
---

# feed

1. `./2ndorder.py fetch` (add `--days N` only for people never fetched; default 7). Each person resumes from their `last_fetched` (minus a 3-day overlap) and the output prints `since <date>` per person. Mention any `!` errors at the end.
2. Follow the **tweets** skill (`.agents/skills/tweets/SKILL.md`), searching each person from the `since` date fetch printed for them, not a fixed window.
3. `./2ndorder.py feed --days N [--new]`. It renders `people/docs/feed.html`; show the printed items and point to that page.
4. If people who aren't in the roster (`people/index.md`) show up repeatedly as guests in the new events, list up to 3 as "worth discovering" (don't write candidates; that's /discover).

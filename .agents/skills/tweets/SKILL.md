---
name: tweets
description: Best-effort fetch of recent notable tweets for roster people via web search or the last30days X source, appended to their event logs. Use when the user runs /tweets [--days N] [ids], or as part of a full feed run (/feed).
---

# tweets

No X API and no scraping X. Recall is low by design: we only want tweets that got picked up.

For each roster person (`people/<lab>/<id>/`, listed in `people/index.md`) with an `x:` handle (in parallel, default `--days 7`):

1. If the `last30days` tool is installed, try it with that X handle / name first. Otherwise, or if it finds nothing, run one web search with your agent's search tool: `site:x.com/<handle>` limited to recent results.
2. Keep only tweets dated within the window that say something substantive about frontier work (skip replies, promos, jokes).
3. Append each one:

```
./2ndorder.py add <id> '{"kind":"tweet","title":"<first ~80 chars>","url":"https://x.com/<handle>/status/<id>","at":"YYYY-MM-DD","via":"websearch"}'
```

Use `"via":"last30days"` when it came from there. The cli dedups by url.

Finish with one line: `<n> tweets added across <m> people`, plus a note of which source recalled better (this feeds the open question in arch/architecture#tweets-via-websearch).

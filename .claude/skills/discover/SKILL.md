---
name: discover
description: Find new candidate employees (senior/staff/principal engineers, PMs, architects, VPs, researchers; current or past) at frontier AI labs and write them to people/_candidates/ for approval. Use when the user runs /discover, optionally with a lab (anthropic, openai, deepmind, xai) or a source (websearch, youtube, linkedin, events).
---

# discover

Produces **candidates**, never roster entries. The user approves with `./2ndorder.py approve <id>`.

Pilot labs: Anthropic, OpenAI, Google DeepMind (search "DeepMind", not "Gemini"), xAI (search "xAI", not "Grok"). Target ~10 per lab. Not executives (CEO/CTO/president level): they are already visible.

## Sources (run what the user asked for; default: scripts + websearch)

- **scripts** (always first): `./2ndorder.py discover [--days 90]` runs `src/roster/*`: guests on `watch.yaml` shows tied to a pilot lab, and names recurring in `people/*/events.jsonl`. They write unprofiled candidates (`presence.score: null`, `lab` is only a guess from the episode text). New mechanical sources belong there as scripts, not here.
- **websearch**: queries like `"<lab>" engineer talk OR podcast 2026`, `"<lab>" researcher blog`, `"ex-<lab>" engineer`. Collect names with a public appearance attached.
- **new shows**: if a podcast/conference channel keeps coming up, propose adding it to `watch.yaml` so the guests script covers it.
- **linkedin**: only when asked. Use `chrome-devtools-axi` in the user's logged-in browser, people search `"<lab>" staff OR principal OR "member of technical staff"`. **At most 30 profiles per run**, no headless crawling, never automate connection requests or messages.

## For each name (from search/linkedin, and every unprofiled candidate the scripts wrote)

1. For search/linkedin names: skip if `people/<id>/` or `people/_candidates/<id>/` exists (id = lowercase-hyphenated name, e.g. `lauren-tan`). Also check names and aliases in existing profiles.
2. Run the **profile** skill on the name to resolve handles + presence.
3. Keep only candidates with `presence.score >= 5`: public frontier output in the last 6 months. A title alone does not qualify. Delete the folder of anyone below, or anyone not actually at a pilot lab (current or past).
4. Write `people/_candidates/<id>/profile.yaml` with `found_via: <source>` and `evidence_url`.

## Finish

Run `./2ndorder.py candidates` and show its output, then say: run /approve to review them.

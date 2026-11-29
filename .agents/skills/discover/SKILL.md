---
name: discover
description: Find new candidate employees (senior/staff/principal engineers, PMs, architects, VPs, researchers; current or past) at frontier AI labs and write them to people/_candidates/ for approval. Use when the user runs /discover, optionally with a lab (anthropic, openai, deepmind, xai) or a source (websearch, youtube, linkedin, events).
---

# discover

Produces **candidates** and profiles them. Admission is the cli's job: `./2ndorder.py admit` applies `config.yaml` (default `approval: auto`, which admits presence ≥ 6 with high identity confidence). Never move a candidate into `people/` yourself.

Pilot labs: Anthropic, OpenAI, Google DeepMind (search "DeepMind", not "Gemini"), xAI (search "xAI", not "Grok"). Target ~10 per lab. Technically involved executives count (CTO, chief scientist, technical lab CEO, and CEO/co-founder of a foundation-model startup who came from a pilot lab); skip non-technical execs (COO, CFO, CMO, legal, comms, policy).

## Sources (run what the user asked for; default: scripts + websearch)

- **scripts** (always first): `./2ndorder.py discover [--days 90]` runs `src/roster/*`: guests on `watch.yaml` shows tied to a pilot lab, and names recurring in `people/<lab>/*/events.jsonl`. They write unprofiled candidates (`presence.score: null`, `lab` is only a guess from the episode text). New mechanical sources belong there as scripts, not here.
- **websearch**: queries like `"<lab>" engineer talk OR podcast 2026`, `"<lab>" researcher blog`, `"ex-<lab>" engineer`. Collect names with a public appearance attached.
- **new shows**: if a podcast/conference channel keeps coming up, propose adding it to `watch.yaml` so the guests script covers it.
- **linkedin**: only when asked. Drive the user's own logged-in browser (e.g. `chrome-devtools-axi`, or whatever browser tool your agent has), people search `"<lab>" staff OR principal OR "member of technical staff"`. **At most 30 profiles per run**, no headless crawling, never automate connection requests or messages.

## For each name (from search/linkedin, and every unprofiled candidate the scripts wrote)

1. For search/linkedin names: skip if `people/*/<id>/` (any lab), `people/_candidates/<id>/` or `people/_rejected/<id>/` exists (id = lowercase-hyphenated name, e.g. `lauren-tan`). Also check names and aliases in existing profiles.
2. Follow the **profile** skill (`.agents/skills/profile/SKILL.md`) for the name to resolve handles + presence.
3. Keep only candidates with `presence.score >= 5`: public frontier output in the last 6 months. A title alone does not qualify. Delete the folder of anyone below, or anyone not actually at a pilot lab (current or past).
4. Write `people/_candidates/<id>/profile.yaml` with `found_via: <source>` and `evidence_url`.

## Finish

Run `./2ndorder.py admit` and show its output (`+ id` = added to the roster, `? id` = needs review). End with one line, e.g. `12 added · 3 need review → /approve`. With `approval: manual`, admit adds nobody, so say "run /approve to review N candidates".

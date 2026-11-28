# Architect · architecture
## Brief
- shape: roster sources → candidates → people/ → shared fetchers → event logs → feed (arch/architecture#two-plugin-families)
- build: scripts for exact fetchers (rss), Claude Code skills for judgment steps (arch/architecture#hybrid-scripts-and-skills)
- data: folder per person: profile.yaml + append-only events.jsonl; identity resolved once (arch/architecture#folder-per-person)
- hard lines: no continuous LinkedIn scraping, no crawler (arch/architecture#linkedin-occasional); no paid X API (arch/architecture#tweets-via-websearch)

## Decisions

## two-plugin-families
Two kinds of pluggable scripts: roster sources emit candidates (name, lab, role, found_via, evidence_url); fetchers emit events. Fetchers are shared per platform, not per person. Pilot roster sources: linkedin, websearch, youtube. Follow/coauthor graphs: secondary source, later.
- why: add sources without touching the pipeline; one youtube script serves everyone
- not: per-person scrapers
- serves: pm/product#feed-is-events · pm/product#presence-gate · code: src/** · by: dev+agent · 2026-11-28

## folder-per-person
One folder per approved person: `people/<id>/profile.yaml` + `people/<id>/events.jsonl` (append-only, deduped by url, `seen` date per event). Roster = the folders in `people/`; candidates in `people/_candidates/<id>/`, approval moves the folder. Identity (handles) resolved once by websearch, cached in profile.yaml. `fetch` appends events; `feed --days N` renders from the logs, optionally only events new since last run.
- why: per-person history; "new since last run" for free; still plain, hand-editable files
- not: database · re-resolving identity each run · single roster.yaml (replaced 2026-11-28: no history, unwieldy past ~200) · global event log + SQL views (more moving parts; later, for signals)
- serves: pm/product#presence-gate · pm/product#feed-is-events · pm/product#approve-before-roster · code: people/** · by: dev · 2026-11-28

## hybrid-scripts-and-skills
Mechanical steps are scripts: fetchers (youtube, podcast, blog via RSS) and roster sources (`src/roster/*`: watch.yaml guests tied to a pilot lab, names recurring in events) that write unprofiled candidates. Judgment steps are Claude Code skills: discover (runs the roster scripts, adds websearch + linkedin), profile (identity + presence by websearch), tweets (websearch / last30days). Flow: discover → approve (human, profiled only) → fetch → feed.
- why: rss and title parsing are cheap and exact; identity, presence, search and tweets need judgment
- not: all scripts (fuzzy steps brittle) · all agent (token cost, non-deterministic) · discover as a skill only (replaced 2026-11-28: broke two-plugin-families, roster sources are scripts)
- serves: arch/architecture#two-plugin-families · pm/product#presence-gate · code: src/** · .claude/skills/** · by: dev · 2026-11-28

## linkedin-occasional
LinkedIn pulled occasionally, never continuously; via the user's logged-in browser, capped at a few dozen profiles per pull.
- why: LinkedIn bans crawlers; low frequency keeps the account safe
- not: headless crawler · continuous scraping
- serves: arch/architecture#two-plugin-families · code: src/roster/linkedin* · by: dev+agent · 2026-11-28

## tweets-via-websearch
Tweets fetched by websearch (`site:x.com/<handle>`, recent), no X API. Try the installed last30days X source first; keep whichever recalls better.
- why: X API is expensive; search surfaces tweets that got traction
- not: paid X API · scraping X directly
- revisit: recall too low to be useful
- serves: pm/product#feed-is-events · code: src/feed/tweets* · by: dev+agent · 2026-11-28

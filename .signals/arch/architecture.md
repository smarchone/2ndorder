# Architect · architecture
## Brief
- shape: roster sources → candidates → people/ → shared fetchers → event logs → feed (arch/architecture#two-plugin-families); shows + lab blogs in watch.yaml feed both sides (arch/architecture#watch-shows-and-lab-blogs)
- layers: skills → cli → src/; store writes only via cli (arch/architecture#cli-owns-the-store)
- build: scripts for exact fetchers (rss), agent skills (SKILL.md, any agent via AGENTS.md) for judgment steps (arch/architecture#hybrid-scripts-and-skills)
- data: folder per person, bucketed by lab: profile.yaml + append-only events.jsonl + state.yaml (last_fetched); generated people/index.md (arch/architecture#folder-per-person · arch/architecture#fetch-checkpoint)
- hard lines: no continuous LinkedIn scraping, no crawler (arch/architecture#linkedin-occasional); no paid X API (arch/architecture#tweets-via-websearch); people/ never committed here, its own repo published only by /deploy (arch/architecture#people-data-stays-local · arch/architecture#deploy-from-origin)

## Decisions

## two-plugin-families
Two kinds of pluggable scripts: roster sources emit candidates (name, lab, role, found_via, evidence_url); fetchers emit events. Fetchers are shared per platform, not per person. Pilot roster sources: show guests, lab-blog bylines, recurring names (scripts, `src/roster/`); websearch, linkedin (discover skill). Follow/coauthor graphs: secondary source, later.
- why: add sources without touching the pipeline; one youtube script serves everyone
- not: per-person scrapers · pilot roster sources linkedin, websearch, youtube (replaced 2026-11-28: watch list + bylines cover youtube/podcasts as scripts)
- serves: pm/product#feed-is-events · pm/product#presence-gate · code: src/** · by: dev+agent · 2026-11-28

## folder-per-person
One folder per approved person, bucketed by lab: `people/<lab>/<id>/profile.yaml` + `events.jsonl` (append-only, deduped by url, `seen` date per event) + `state.yaml` (cli-owned, `last_fetched`). Lab = the lab someone is known for (`lab` field minus `ex-`: anthropic, openai, deepmind, xai, else other); the cli moves a folder if `lab` changes. Ids stay unique across labs. `people/index.md` is regenerated every cli run (per lab: person, title, last fetched, event count, latest). Roster = `people/<lab>/<id>/`; candidates in `people/_candidates/<id>/` and rejected in `people/_rejected/<id>/` stay flat; approval moves the folder into its lab. Identity (handles) resolved once by websearch, cached in profile.yaml. `fetch` appends events; `feed --days N` renders from the logs, optionally only events new since last run.
- why: per-person history; "new since last run" for free; still plain, hand-editable files
- not: flat `people/<id>/` (replaced 2026-11-29: hard to browse by lab) · bucket by current employer (alumni would move folders) · database · re-resolving identity each run · single roster.yaml (replaced 2026-11-28: no history, unwieldy past ~200) · global event log + SQL views (more moving parts; later, for signals)
- serves: pm/product#presence-gate · pm/product#feed-is-events · pm/product#roster-admission · code: people/** · by: dev · 2026-11-28

## fetch-checkpoint
Each person has one `last_fetched` date (`state.yaml`). `fetch` resumes from `last_fetched − 3 days` (late-indexed items; url dedup absorbs repeats), or `--days N` back if never fetched; `--since D` forces a backfill (e.g. a new source). The date advances only when every fetcher succeeded for that person. Within /feed, tweets search from the same per-person `since`. Pipeline today: fetch → events → feed. Summarize + analysis layers are planned in TODO.
- why: stop refetching what's already in the immutable event log; websearch tweets are the costly part
- not: per-source checkpoints (more state; revisit if one date hurts) · re-fetching a fixed `--days` window every run (replaced 2026-11-29)
- revisit: a new source needs backfill often, or a failing source stalls a person's checkpoint
- serves: arch/architecture#folder-per-person · pm/product#on-command-feed · code: 2ndorder.py · .agents/skills/feed/SKILL.md · by: dev+agent · 2026-11-29

## hybrid-scripts-and-skills
Mechanical steps are scripts: fetchers (youtube, podcast, blog via RSS) and roster sources (`src/roster/*`: watch.yaml guests tied to a pilot lab, names recurring in events) that write unprofiled candidates. Judgment steps are agent skills (`.agents/skills/*/SKILL.md`, runnable by any agent via AGENTS.md): discover (runs the roster scripts, adds websearch + linkedin), profile (identity + presence by websearch), tweets (websearch / last30days). Flow: discover → approve (human, profiled only) → fetch → feed.
- why: rss and title parsing are cheap and exact; identity, presence, search and tweets need judgment
- not: Claude-only skills in .claude/skills (replaced 2026-11-28: operator may use other agents) · all scripts (fuzzy steps brittle) · all agent (token cost, non-deterministic) · discover as a skill only (replaced 2026-11-28: broke two-plugin-families, roster sources are scripts)
- serves: arch/architecture#two-plugin-families · pm/product#presence-gate · code: src/** · .agents/skills/** · by: dev · 2026-11-28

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

## watch-shows-and-lab-blogs
`watch.yaml` lists shows (podcasts) and pilot-lab blogs, one feed call each per run, shared by the roster. Fetch: an item naming a roster person or listing them as author → event. Discover: show guests tied to a pilot lab, and lab-blog byline authors (optional title filter; only non-technical exec titles skipped: COO, CFO, CMO, Chief Operating/Financial/Marketing/Legal/People/Communications/Business/Revenue Officer, General Counsel) → candidates; profile judges technicality. Anthropic and xAI have no rss: public mirrors (alan-turing-institute/ai-rss-feeds, Olshansk/rss-feeds).
- why: one feed serves the whole roster; bylines give name + title for free
- not: news outlets / aggregators (write about people, no bylines; mentions undecided) · non-pilot labs (later)
- revisit: a mirror goes stale, or the pilot widens beyond 4 labs
- serves: arch/architecture#two-plugin-families · ceo/business#pilot-four-labs · code: watch.yaml · src/roster/guests.py · src/feed/appearances.py · by: dev+agent · 2026-11-29

## cli-owns-the-store
Three layers: skills (operator + judgment) → cli `2ndorder.py` → `src/` (deterministic sources). Skills call the cli, never the reverse; store writes (approve, reject, add event, dedup) go through the cli. Exception: the profile skill writes profile.yaml. The cli runs without an agent (discover scripts, fetch, feed).
- why: one place enforces gates and dedup; feed runs from cron without model calls
- not: skills writing events directly (no dedup) · scripts calling skills
- serves: arch/architecture#hybrid-scripts-and-skills · code: 2ndorder.py · .agents/skills/** · by: agent · 2026-11-28

## people-data-stays-local
`people/` (profiles, event logs, candidates, rejected, feed state `.last-feed` + `feed-last.json`, rendered pages in `people/docs/`) is never committed to this repo: gitignored here, it is its own public git repo, hosted as GitHub Pages from `main` /docs.
- why: data about real individuals stays out of the public tool repo; the data repo can version and publish the feed on its own
- not: committing the roster to the tool repo (mixes data with code) · people/ never committed anywhere (replaced 2026-11-29: operator wants the feed hosted) · pages in out/ (replaced 2026-11-29: the feed is hosted from the people repo)
- serves: ceo/business#watch-second-order · code: .gitignore · 2ndorder.py · by: dev · 2026-11-29

## deploy-from-origin
/deploy re-renders `people/docs/`, commits `people/` and pushes to its `origin`; never force-push. Repo-agnostic: no repo named in code or docs; the site URL comes from the GitHub Pages api. First deploy (no remote) asks owner/name (default `<gh login>/2ndorder-feed`) and visibility, then creates the repo and enables Pages from `main` /docs.
- why: publishing is a separate, deliberate step (pm/ui#operator-commands); anyone can point it at their own repo
- not: hardcoded repo (not portable) · publishing inside /feed (operator keeps it separate)
- serves: arch/architecture#people-data-stays-local · pm/ui#operator-commands · code: .agents/skills/deploy/** · by: dev · 2026-11-30

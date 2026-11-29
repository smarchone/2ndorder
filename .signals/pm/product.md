# PM · product
## Brief
- core loop: discover → confident people auto-join the roster, uncertain ones wait → feed for last N days; remove anyone, it sticks (pm/product#roster-admission · pm/product#rejected-never-reproposed · pm/product#on-command-feed)
- profile: who they are (title, about, focus, notable) lives on roster cards and the profile page; the feed shows only name · lab · title (pm/product#profile-about)
- the moment: a per-person list of linked events you hadn't seen, newest first (pm/product#feed-is-events)
- gate: only employees with frontier presence (pm/product#presence-gate)
- non-goals: scheduling, active/inactive checkups, signals format (pm/product#on-command-feed)

## Decisions

## on-command-feed
Feed runs on command with a `--days N` window. No schedule, no active/inactive checkups, no signals/clustering in the pilot.
- why: keep it simple; signals format discussed later (analysis layer: threads over a window, planned in TODO)
- not: scheduled runs · monthly profile checkups (later)
- serves: ceo/business#pilot-four-labs · code: cli · by: dev · 2026-11-28

## feed-is-events
Feed = events grouped per person, each with a link: blog post, video, podcast, tweet, repo activity, appearance. Newest first: people ordered by their newest event, each person's events newest first (the feed page, out/feed.html; the cli also prints it; no markdown file since 2026-11-29: event logs keep history). Pilot feed types: youtube, podcast, blog post, tweet.
- why: per-person watch; links lead to the source; what's new reads first
- not: summaries without links · github in pilot (later) · people in roster/id order (replaced 2026-11-28: recent got buried) · one flat ungrouped list (breaks per-person watch)
- serves: ceo/business#watch-second-order · code: src/feed/* · 2ndorder.py · src/view.py · by: dev · 2026-11-28

## presence-gate
A candidate enters the roster only with frontier presence, checked by a quick websearch on the person (same search resolves their handles).
- why: title alone gives no signal; cuts noise
- not: filter by title/seniority alone
- serves: ceo/business#pilot-four-labs · code: src/roster/* · by: dev · 2026-11-28

## roster-admission
Admission is set in `config.yaml` → `approval: auto | manual`, default `auto`. Auto: a profiled candidate joins the roster when presence ≥ `min_presence` (6) and identity confidence ≥ `min_identity` (high); everyone else stays a candidate for /approve. Manual: every candidate waits for the operator. Gate is applied by the cli (`admit`), never by a skill on its own.
- why: the presence filter already curates; identity mistakes are the remaining risk, so uncertain ones still wait
- not: approve every candidate (replaced 2026-11-28: busywork, presence gate already filters) · auto-add on presence alone (wrong-person handles go straight into the feed)
- revisit: wrong people keep landing in the feed
- serves: pm/product#presence-gate · code: 2ndorder.py · config.yaml · by: dev+agent · 2026-11-28

## rejected-never-reproposed
Rejecting a candidate, or removing someone already in the roster, moves them to `people/_rejected/<id>/` with date + optional reason; discover (scripts and skill) never proposes or admits them again.
- why: guest/byline scripts rediscover the same names every run; with auto-admission, removal is the operator's undo
- not: deleting the folder (re-proposed next run) · a separate blocklist file
- serves: pm/product#roster-admission · code: 2ndorder.py · by: agent · 2026-11-28

## profile-about
Each profile carries `title` (exact job title), `role` (researcher · engineer · pm · architect · manager), `about` (1–2 sentences: current work, why it matters), `focus` (2–5 areas), `notable` (≤4 confirmed accomplishments). Filled by the profile skill from the identity/presence searches; byline titles seed `title`. Shown on approve cards, roster cards and the profile page (out/person.html#<id>). Not in the feed: the feed heading is name · lab · title, and the name links to the profile.
- why: judge candidates and read the feed with context, not just names
- not: separate notes file per person
- serves: pm/product#roster-admission · pm/product#feed-is-events · code: .agents/skills/profile/** · 2ndorder.py · by: dev · 2026-11-28

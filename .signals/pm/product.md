# PM · product
## Brief
- core loop: discover candidates → approve or reject (sticks) → roster → run feed for last N days (pm/product#approve-before-roster · pm/product#rejected-never-reproposed · pm/product#on-command-feed)
- profile: who they are (title, about, focus, notable) travels with every card and feed heading (pm/product#profile-about)
- the moment: a per-person list of linked events you hadn't seen (pm/product#feed-is-events)
- gate: only employees with frontier presence (pm/product#presence-gate)
- non-goals: scheduling, active/inactive checkups, signals format (pm/product#on-command-feed)

## Decisions

## on-command-feed
Feed runs on command with a `--days N` window. No schedule, no active/inactive checkups, no signals/clustering in the pilot.
- why: keep it simple; signals format discussed later
- not: scheduled runs · monthly profile checkups (later)
- serves: ceo/business#pilot-four-labs · code: cli · by: dev · 2026-11-28

## feed-is-events
Feed = events grouped per person, each with a link: blog post, video, podcast, tweet, repo activity, appearance. Pilot feed types: youtube, podcast, blog post, tweet.
- why: per-person watch; links lead to the source
- not: summaries without links · github in pilot (later)
- serves: ceo/business#watch-second-order · code: src/feed/* · by: dev · 2026-11-28

## presence-gate
A candidate enters the roster only with frontier presence, checked by a quick websearch on the person (same search resolves their handles).
- why: title alone gives no signal; cuts noise
- not: filter by title/seniority alone
- serves: ceo/business#pilot-four-labs · code: src/roster/* · by: dev · 2026-11-28

## approve-before-roster
`discover` outputs candidates; the user approves each before it enters the roster (`people/`).
- why: roster stays curated, not auto-grown
- not: auto-add above a score
- serves: pm/product#presence-gate · code: cli · by: agent · 2026-11-28

## rejected-never-reproposed
Rejecting a candidate moves it to `people/_rejected/<id>/` with date + optional reason; discover (scripts and skill) never proposes a rejected person again.
- why: guest/byline scripts rediscover the same names every run; rejection must stick
- not: deleting the folder (re-proposed next run) · a separate blocklist file
- serves: pm/product#approve-before-roster · code: 2ndorder.py · by: agent · 2026-11-28

## profile-about
Each profile carries `title` (exact job title), `role` (researcher · engineer · pm · architect · manager), `about` (1–2 sentences: current work, why it matters), `focus` (2–5 areas), `notable` (≤4 confirmed accomplishments). Filled by the profile skill from the identity/presence searches; byline titles seed `title`. Shown on approve cards and under each person's feed heading.
- why: judge candidates and read the feed with context, not just names
- not: separate notes file per person
- serves: pm/product#approve-before-roster · pm/product#feed-is-events · code: .claude/skills/profile/** · 2ndorder.py · by: dev · 2026-11-28

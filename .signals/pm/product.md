# PM · product
## Brief
- core loop: discover candidates → approve → roster → run feed for last N days (pm/product#approve-before-roster · pm/product#on-command-feed)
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

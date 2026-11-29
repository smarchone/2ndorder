# PM · ui
> Surfaces, feel, user-facing wording.

## operator-commands
Operator surface is two skill commands: /discover → /feed. /approve is optional: it reviews candidates that weren't auto-admitted (one card each: title, about, presence, evidence, feeds → approve · reject · skip) and removes roster people (`/approve remove <id>`). /profile and /tweets are sub-steps; the cli is plumbing. Docs sell discover → feed, not approval.
- why: with auto-admission the human step is the exception, not the loop
- not: cli-only operation · editing yaml by hand · three-step loop with mandatory approval (replaced 2026-11-28: approval is optional)
- serves: pm/product#roster-admission · code: .agents/skills/** · OPERATOR.md · by: dev+agent · 2026-11-28

## local-pages
Two local pages, linked by tabs: out/roster.html (people) and out/feed.html (the last /feed run: one flat list, newest first, two rows per item: the linked title, then age · author · lab; author links to their profile; same column and minimap as the roster). Plus one shared profile page, out/person.html#<id> (data inline, rendered by id): the profile (about, focus, notable, socials) and their scoped feed (whole event log, newest first), linked from feed names and a Profile link on roster cards. Every feed run rebuilds all of them. Roster shows one lab at a time, picked in the minimap (Others = candidates + rejected); the feed page has the same lab minimap, defaulting to All (one newest-first stream), a lab hides the rest; no this-week list on the roster, recent items live on the feed page. Narrow screens (<1000px): the minimap becomes a sticky row of lab tabs, still one lab at a time; text wraps instead of truncating.
- why: roster = who, feed = what's new; one lab keeps the page short
- not: all labs on one long page (replaced 2026-11-28: too long) · this-week list on roster (duplicates the feed page) · all labs on narrow screens (replaced 2026-11-28: long, unusable on phones) · feed grouped per person (replaced 2026-11-29: flat items tagged by author are lighter) · one-row items with author · kind columns (replaced 2026-11-29: cramped, titles truncated)
- serves: pm/ui#operator-commands · pm/product#feed-is-events · code: src/view.py · 2ndorder.py · by: dev · 2026-11-29

## accent-from-docs
Pages use the docs accent (#aab4ff dark, #5b67c9 light) only for what's active or new: current tab and lab, item dates, last-heard ≤7 days, open profile name, focus tags, socials links.
- why: one visual identity with the docs page; color = attention, used sparingly
- not: accent on everything (loses signal)
- serves: pm/ui#local-pages · code: src/view.py · by: dev · 2026-11-28

## profile-card
An expanded roster person is a card: about · focus tags · Notable · Recent (last 3 events, linked) · footer with Profile + socials.
- why: judge who someone is and what they did lately without leaving the roster (pm/product#profile-about)
- not: about + notable only (thin, no recent activity)
- serves: pm/product#profile-about · pm/ui#local-pages · code: src/view.py · by: agent · 2026-11-28

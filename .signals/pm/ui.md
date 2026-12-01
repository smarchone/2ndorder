# PM · ui
> Surfaces, feel, user-facing wording.

## operator-commands
Operator surface is two skill commands: /discover → /feed. /deploy [message] is optional and never part of /feed: it publishes the pages (arch/architecture#deploy-from-origin). /approve is optional: it reviews candidates that weren't auto-admitted (one card each: title, about, presence, evidence, feeds → approve · reject · skip) and removes roster people (`/approve remove <id>`). /profile and /tweets are sub-steps; the cli is plumbing. Docs sell discover → feed, not approval.
- why: with auto-admission the human step is the exception, not the loop
- not: cli-only operation · editing yaml by hand · three-step loop with mandatory approval (replaced 2026-11-28: approval is optional) · publishing at the end of /feed (publishing is a deliberate step)
- serves: pm/product#roster-admission · code: .agents/skills/** · OPERATOR.md · by: dev+agent · 2026-11-30

## local-pages
Two pages, linked by tabs, rendered into the people repo and served by its GitHub Pages (index → feed); tabs: Feed first, then Roster, the feed page titled "Feed"; the brand links to the feed: people/docs/roster.html (people) and people/docs/feed.html (the last /feed run; subtitle "Last updated on <d Mon YYYY>", no date range or item count: one flat list, newest first, two rows per item: the linked title, then age · author, short title · lab (short title = job title or role up to the first , ; or ( — full title on hover); author links to their profile; same column and minimap as the roster). Plus one shared profile page, people/docs/person.html#<id> (data inline, rendered by id): the profile (about, focus, notable, socials) and their scoped feed (whole event log, newest first), linked from feed names and a Profile link on roster cards. Every feed run rebuilds all of them. Roster shows one lab at a time, picked in the minimap (Others = candidates + rejected); the feed page has the same lab minimap, defaulting to All (one newest-first stream), a lab hides the rest; no this-week list on the roster, recent items live on the feed page. Narrow screens (<1000px): the minimap becomes a sticky row of lab tabs, still one lab at a time; text wraps instead of truncating.
- why: roster = who, feed = what's new; one lab keeps the page short
- not: all labs on one long page (replaced 2026-11-28: too long) · this-week list on roster (duplicates the feed page) · all labs on narrow screens (replaced 2026-11-28: long, unusable on phones) · feed grouped per person (replaced 2026-11-29: flat items tagged by author are lighter) · one-row items with author · kind columns (replaced 2026-11-29: cramped, titles truncated) · local-only pages in out/ (replaced 2026-11-29: hosted from the people repo) · Roster tab first, "Last feed" (replaced 2026-11-29: the feed is the main page) · subtitle "<since> → <today> · N items" (replaced 2026-11-30: noisy)
- serves: pm/ui#operator-commands · pm/product#feed-is-events · code: src/view.py · 2ndorder.py · by: dev+agent · 2026-11-30

## accent-from-docs
Pages use the docs accent (#aab4ff dark, #5b67c9 light) only for what's active, hovered or new: current tab and lab, hovered links, item dates, last-heard ≤7 days, open profile name, focus tags, socials links (hover → ink). Links are never underlined; hover is a color shift.
- why: one visual identity with the docs page; color = attention, used sparingly; underlines distract in a quiet list
- not: accent on everything (loses signal) · underline on hover, underlined socials (replaced 2026-11-30: distracting)
- serves: pm/ui#local-pages · code: src/view.py · by: dev+agent · 2026-11-30

## profile-card
An expanded roster person is a card: about · focus tags · Notable · Recent (last 3 events, linked) · footer with Profile + socials.
- why: judge who someone is and what they did lately without leaving the roster (pm/product#profile-about)
- not: about + notable only (thin, no recent activity)
- serves: pm/product#profile-about · pm/ui#local-pages · code: src/view.py · by: agent · 2026-11-28

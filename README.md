# 2ndorder

A per-person feed of what the people building frontier AI are up to.

Executives are easy to follow and mostly PR. 2ndorder watches the people one level down: current and past senior engineers, researchers, PMs and architects at Anthropic, OpenAI, Google DeepMind and xAI. It collects their recent videos, blog posts, podcast appearances and tweets into a single feed.

## Loop

```
discover ─▶ candidates ─▶ approve ─▶ people/ ─▶ fetch ─▶ events ─▶ feed
 (scripts + skill)         (you)               (rss + tweets skill)
```

- **discover**: scripts (`src/roster/`) pull guests tied to a pilot lab from the shows in `watch.yaml`, authors from lab blogs that have bylines, plus names that recur in existing events. The `/discover` skill adds web search and LinkedIn (rarely), then profiles every candidate. A candidate is kept only if they have frontier presence, meaning public frontier output in the last 6 months.
- **approve**: you decide who joins the roster. Nothing gets added automatically, and unprofiled candidates can't be approved.
- **fetch**: scripts pull RSS (each person's YouTube channel and blog, plus mentions and bylines on the shows and lab blogs in `watch.yaml`). Tweets are best-effort, found by web search or last30days.
- **feed**: events from the last N days, grouped by person, each with its link.

## Usage

In Claude Code:

```
/discover anthropic        # scripts + websearch → profiled candidates
/approve                   # one card per candidate: approve · reject · skip
/profile "Lauren Tan"      # resolve one person's handles + presence score
/feed --days 7             # fetch + tweets + render
```

From the CLI (needs [uv](https://docs.astral.sh/uv/)):

```sh
./2ndorder.py discover --days 90     # roster scripts → unprofiled candidates
./2ndorder.py candidates             # list people waiting for approval
./2ndorder.py approve <id> ...       # move them into people/
./2ndorder.py reject <id> --why ...  # move to people/_rejected/ (never re-proposed)
./2ndorder.py fetch --days 7         # append new RSS events
./2ndorder.py feed --days 7 [--new]  # render out/feed-<date>.md
./2ndorder.py add <id> '<json>'      # append one event (used by skills)
```

## Layout

```
people/<id>/profile.yaml     title, about, focus, notable · handles, feeds · presence (resolved once)
people/<id>/events.jsonl     append-only event log, deduped by url
people/_candidates/<id>/     waiting for approval
people/_rejected/<id>/       rejected, with reason (discover skips them)
watch.yaml                   shows + lab blogs (OpenAI, DeepMind, Anthropic, xAI)
src/roster/                  guests · recurring (candidate scripts)
src/feed/                    youtube · blog · appearances (RSS fetchers)
.claude/skills/              discover · approve · profile · tweets · feed
.signals/                    product and architecture decisions
variants/                    the build options that were considered
```

An event:

```json
{"kind":"podcast","title":"Latent Space: …","url":"https://…","at":"2026-11-26","via":["Latent Space"],"seen":"2026-11-28T09:59:51+00:00"}
```

## Limits

- Runs only when you ask: there's no scheduler.
- No X API: tweets have low recall and lag by 1–2 days.
- LinkedIn is pulled only through your logged-in browser, at most 30 profiles per run.
- The same episode on YouTube and in a podcast feed has two different links, so it shows up as two events.

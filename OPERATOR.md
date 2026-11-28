# Operating 2ndorder

You only need three steps. Run them in Claude Code from the repo root.

```
/discover → /approve → /feed
```

## 1. Find people: `/discover [lab]`

```
/discover anthropic
```

It runs the roster scripts (show guests and lab-blog authors from `watch.yaml`, names that recur in events), searches the web, and profiles everyone it finds. Anyone with a presence score below 5 is dropped. The result is a list of candidates:

```
lauren-tan     OpenAI       score 7
jane-doe       Anthropic    score 6
```

Labs: `anthropic`, `openai`, `deepmind`, `xai`. Add `linkedin` to also search LinkedIn through your logged-in browser (max 30 profiles per run, so only every few weeks).

## 2. Choose: `/approve`

```
/approve                # every candidate
/approve lauren-tan     # just these
```

It profiles anyone not yet profiled, then shows one card per candidate (lab, presence score, evidence, which feeds were found) and asks **Approve · Reject · Skip**. Typing a reason rejects with that reason; typing a fix ("lab is Anthropic") corrects the profile first.

- **Approved** people move to `people/<id>/`, and the next `/feed` includes them.
- **Rejected** people move to `people/_rejected/<id>/`, and `/discover` never proposes them again.
- **Skipped** people stay in `people/_candidates/` for the next round.

The cli equivalent is `./2ndorder.py approve <id>` / `reject <id> --why "..."`.

## 3. Read: `/feed [--days N] [--new]`

```
/feed --days 7          # last week
/feed --new             # only what appeared since your last feed
```

It fetches YouTube, personal blogs, podcast appearances, lab-blog posts naming the person, and tweets, then writes the feed to `out/feed-<date>.md`. People with no activity don't appear.

## How it fits together

```
skills    you + judgment        /discover /approve /feed /profile /tweets
cli       one entry point       ./2ndorder.py: approve gate, dedup, reject memory
src/      exact sources         src/feed (rss fetchers) · src/roster (guest + recurring scripts)
```

Skills call the cli, and the cli calls `src/`. Data changes only through the cli. The one exception is `/profile`, which writes `profile.yaml` itself.

**Without Claude** (e.g. from cron), the cli runs on its own:

```sh
./2ndorder.py discover && ./2ndorder.py fetch --days 7 && ./2ndorder.py feed --new
```

You get every RSS event and new guest candidates. You don't get profiling, web search discovery or tweets. Candidates found this way stay `unprofiled` until you run `/approve` or `/profile`.

## When something's off

| symptom | do |
|---|---|
| wrong person, wrong handle or wrong lab | `/profile <id>` (or edit `people/<id>/profile.yaml`) |
| `! <id> blog: HTTP Error 404` in fetch output | `/profile <id>` to find the new feed url |
| someone went quiet | leave them, or `rm -r people/<id>` |
| a show keeps coming up in the feed | add it to `watch.yaml`; its guests become candidates |
| tweets only, no full run | `/tweets --days 3` |

## Good to know

- Nothing joins the roster without your approval.
- Everything about people lives in `people/`, which git ignores and so stays on your machine.
- Tweets are best-effort: no X API, so recall is low and results lag a day or two.
- The same episode on YouTube and in a podcast feed can show up twice.
- Each person's handles are looked up once and cached, so later feeds don't need to search again.

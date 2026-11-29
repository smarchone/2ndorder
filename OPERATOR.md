# Operating 2ndorder

You only need two steps. Run them from the repo root in any coding agent that reads `AGENTS.md` (Claude Code, Codex, Cursor, Gemini CLI, …).

```
/discover → /feed
```

## 1. Find people: `/discover [lab]`

```
/discover anthropic
```

It runs the roster scripts (show guests and lab-blog authors from `watch.yaml`, names that recur in events), searches the web, and profiles everyone it finds. Then it adds the confident ones to your roster:

```
+ jane-doe       added
? alex-chen      identity medium
1 added · 1 needs review
```

Admission follows `config.yaml`:

```yaml
approval: auto         # or manual: every candidate waits for /approve
auto:
  min_presence: 6      # recent frontier work, 0–10
  min_identity: high   # how sure we are the accounts are this person
```

Labs: `anthropic`, `openai`, `deepmind`, `xai`. Add `linkedin` to also search LinkedIn through your logged-in browser (max 30 profiles per run, so only every few weeks).

## 2. Read: `/feed [--days N] [--new]`

```
/feed --days 7          # last week
/feed --new             # only what appeared since your last feed
```

It fetches YouTube, personal blogs, podcast appearances, lab-blog posts naming the person, and tweets, then renders the feed to `people/docs/feed.html` (names link to each person's profile and full history). People with no activity don't appear.

## Optional: `/deploy [message]`

Re-renders `people/docs/`, commits the `people/` folder (its own git repo) and pushes it, so its GitHub Pages site updates and prints the site URL. The first time, it asks for a repo name and visibility, then creates the repo and turns on Pages.

## Optional: `/approve`

```
/approve                       # review whoever wasn't added automatically
/approve remove alex-chen      # take someone off the roster
```

It shows one card per candidate (title, about, presence, evidence, feeds) and asks **Approve · Reject · Skip**. Typing a fix ("lab is Anthropic") corrects the profile first. Rejected and removed people go to `people/_rejected/`, and are never proposed or added again.

## How it fits together

```
skills    you + judgment        /discover /approve /feed /profile /tweets /deploy
cli       one entry point       ./2ndorder.py: admission (config.yaml), dedup, reject memory
src/      exact sources         src/feed (rss fetchers) · src/roster (guest + recurring scripts)
```

Skills call the cli, and the cli calls `src/`. Data changes only through the cli. The one exception is `/profile`, which writes `profile.yaml` itself.

**Without an agent** (e.g. from cron), the cli runs on its own:

```sh
./2ndorder.py discover && ./2ndorder.py admit && ./2ndorder.py fetch --days 7 && ./2ndorder.py feed --new
```

You get every RSS event and new guest candidates. You don't get profiling, web search discovery or tweets. Candidates found this way are unprofiled, so `admit` leaves them waiting until `/discover` or `/profile` scores them.

## When something's off

| symptom | do |
|---|---|
| wrong person, wrong handle or wrong lab | `/profile <id>` (or edit `people/<lab>/<id>/profile.yaml`) |
| `! <id> blog: HTTP Error 404` in fetch output | `/profile <id>` to find the new feed url |
| someone went quiet or is the wrong person | `/approve remove <id>` |
| a show keeps coming up in the feed | add it to `watch.yaml`; its guests become candidates |
| tweets only, no full run | `/tweets --days 3` |

## Good to know

- Only confident matches join on their own. Set `approval: manual` to review everyone.
- Everything about people lives in `people/`, which git ignores and so stays on your machine. It's bucketed by lab (`people/<lab>/<id>/`), and `people/index.md` lists everyone with their last fetch date.
- Tweets are best-effort: no X API, so recall is low and results lag a day or two.
- The same episode on YouTube and in a podcast feed can show up twice.
- Each person's handles are looked up once and cached, so later feeds don't need to search again.

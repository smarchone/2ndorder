---
name: deploy
description: Publish the 2ndorder pages: re-render people/docs/, commit the people repo, push it so its GitHub Pages site updates. Use when the user runs /deploy [message], or asks to deploy, publish or push the feed.
---

# deploy

`people/` is its own git repo, served by GitHub Pages from `main` /docs. This repo ignores it. The repo is whatever `people/`'s `origin` remote points to; nothing here names it.

1. `./2ndorder.py roster` to re-render `people/docs/` from the current roster and last feed run.
2. If `people/` isn't a git repo yet, `git -C people init -b main`.
3. `git -C people status --short`. If nothing changed and the branch isn't ahead of `origin`, say "nothing to deploy" and stop.
4. `git -C people add -A && git -C people commit -m "<message>"`. Use the operator's message if they gave one, otherwise `Deploy <YYYY-MM-DD>: <n> people, last feed <date>` (n = `people/<lab>/*/profile.yaml` count, date from `people/.last-feed`).
5. If `git -C people remote` is empty, this is the first deploy. Ask the operator for the repo (`owner/name`, default `<gh user>/2ndorder-feed` from `gh api user --jq .login`) and for public or private (Pages on a private repo needs a paid plan, and the site is public either way). After they answer, run:
   `cd people && gh repo create <owner/name> --<visibility> --source . --push && gh api -X POST repos/<owner/name>/pages -f 'source[branch]=main' -f 'source[path]=/docs'`
   Otherwise `git -C people push`.
6. Print the commit, the changed files count and the site: `gh api repos/<owner/name>/pages --jq .html_url`, with `<owner/name>` from `gh repo view --json nameWithOwner -q .nameWithOwner` run in `people/` (Pages takes a minute to rebuild).

Never commit `people/` into this repo, and never force-push the people repo.

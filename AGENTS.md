# AGENTS.md · 2ndorder

A per-person feed of what frontier AI lab engineers publish. The operator guide is [OPERATOR.md](OPERATOR.md).

## Commands

When the operator types one of these, read the skill file and follow it exactly:

| operator types | follow |
|---|---|
| `/discover [lab] [source]` | `.agents/skills/discover/SKILL.md` |
| `/approve [ids]` · `/approve remove <id>` | `.agents/skills/approve/SKILL.md` (optional: review uncertain candidates, remove people) |
| `/feed [--days N] [--new]` | `.agents/skills/feed/SKILL.md` |
| `/profile <name or id>` | `.agents/skills/profile/SKILL.md` |
| `/tweets [--days N] [ids]` | `.agents/skills/tweets/SKILL.md` |
| `/deploy [message]` | `.agents/skills/deploy/SKILL.md` (push people/ to its Pages repo) |

A plain request ("find people at OpenAI", "what did they do this week") maps to the same files.

## Tools a skill expects

- **shell**: to run `./2ndorder.py` (needs `uv`) and `curl`.
- **web search**: for discover, profile and tweets. Without it, only the scripts run (discover finds show guests and lab-blog authors; feed covers RSS only).
- **multiple-choice prompt** (optional): /approve falls back to a numbered list.
- **browser** (optional): for LinkedIn in /discover, using the operator's own logged-in session.

## Rules

- Change data only through `./2ndorder.py` (approve, reject, add, fetch, feed). The one exception: the profile skill writes `people/<lab>/<id>/profile.yaml`. `people/index.md` is generated; don't edit it.
- Only `./2ndorder.py admit` adds people on its own, following `config.yaml`. Everywhere else, never approve or reject without the operator's answer.
- Don't commit `people/`. It holds data about real people and is gitignored.
- LinkedIn: at most 30 profiles per run, and only in the operator's own browser.
- Product and architecture decisions are in `.signals/`. Check them before changing behavior.

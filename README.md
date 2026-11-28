# 2ndorder

**See what the people building frontier AI ship, before it's news.**

Executives are easy to follow and mostly PR. The people who actually move the frontier are one level down: the engineers, researchers and PMs at Anthropic, OpenAI, Google DeepMind and xAI. 2ndorder keeps a short, hand-approved list of them and gives you one feed of what they did this week: videos, blog posts, podcast appearances, lab posts and tweets.

```markdown
## Andrej Karpathy · ex-OpenAI · Founder, Eureka Labs
_Teaches and builds LLMs from scratch in public._
- ✍️ post · microgpt (02-12) via blog

## Jane Doe · Anthropic · Member of Technical Staff          (illustrative)
_Works on agent evals._
- 🎙 podcast · Latent Space: evals as product specs (11-22) via Latent Space
- 🐦 tweet · "the eval is the spec…" (11-24) via websearch
```

## Three commands

```
/discover → /approve → /feed
```

| command | what you do | what you get |
|---|---|---|
| `/discover [lab]` | find new people | candidates with evidence of recent frontier work |
| `/approve` | approve · reject · skip, one card each | a hand-picked roster; rejected people aren't proposed again |
| `/feed [--days 7] [--new]` | read | one section per person who did something |

More detail is in [OPERATOR.md](OPERATOR.md).

## Your data

Everything is plain files in `people/`. It stays on your machine and is never committed.

```
people/
├── <person>/
│   ├── profile.yaml        who they are and where they publish
│   └── events.jsonl        everything they've done that the feed has seen
├── _candidates/<person>/   waiting for /approve
└── _rejected/<person>/     turned down, with your reason
```

**Profile**: looked up once, then cached.

```yaml
name: Andrej Karpathy
lab: ex-OpenAI
title: Founder, Eureka Labs
about: Teaches and builds LLMs from scratch in public.
focus: [llm training, education, agents]
notable: [founding member of OpenAI, nanoGPT / nanochat, coined "vibe coding"]
x: karpathy  ·  yt: <channel>  ·  blog: <feed>
presence: {score: 9, evidence: [nanochat repo, Zero to Hero videos]}
```

**Event**: one thing a person did, with a link. The link is what's used to spot duplicates.

```json
{"kind":"podcast","title":"Latent Space: …","url":"https://…","at":"2026-11-26","via":["Latent Space"]}
```

**Watch list**: `watch.yaml` lists the podcasts and lab blogs that are checked for everyone at once. Guests on those shows and authors of lab posts become candidates.

## Limits

- It runs only when you ask.
- Tweets are best-effort and found through web search (no X API).
- LinkedIn is used rarely, and only through your own browser.

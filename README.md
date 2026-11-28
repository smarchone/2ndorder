# 2ndorder

**See what the people building frontier AI ship, before it's news.**

Executives are easy to follow and mostly PR. The people who actually move the frontier are one level down: the engineers, researchers and PMs at frontier labs like Anthropic, OpenAI, Google DeepMind and xAI. 2ndorder finds them, checks that they publish real frontier work, and gives you one feed of what they did this week: videos, blog posts, podcast appearances, lab posts and tweets.

```markdown
## Andrej Karpathy · ex-OpenAI · Founder, Eureka Labs
_Teaches and builds LLMs from scratch in public._
- ✍️ post · microgpt (02-12) via blog

## Jane Doe · Anthropic · Member of Technical Staff          (illustrative)
_Works on agent evals._
- 🎙 podcast · Latent Space: evals as product specs (11-22) via Latent Space
- 🐦 tweet · "the eval is the spec…" (11-24) via websearch
```

## Two commands

**1. Find people**

```
> /discover anthropic

+ jane-doe       Anthropic   presence 7   Latent Space guest · 2 talks this year
+ sam-lee        Anthropic   presence 6   author: Anthropic Engineering
? alex-chen      Anthropic   identity unsure
2 added · 1 needs review
```

People with recent frontier work and a confident identity match join your roster on their own. Anyone uncertain waits for `/approve`. To review everyone yourself, set `approval: manual` in `config.yaml`.

**2. Read**

```
> /feed --days 7
```

You get one section per person who did something that week, like the sample above. Add `--new` to see only what's appeared since your last read.

More detail is in [OPERATOR.md](OPERATOR.md).

## Your data

Everything is plain files in `people/`. It stays on your machine and is never committed.

```
people/
├── <person>/
│   ├── profile.yaml        who they are and where they publish
│   └── events.jsonl        everything they've done that the feed has seen
├── _candidates/<person>/   not sure yet: review with /approve
└── _rejected/<person>/     removed by you; never added again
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
- Someone you don't want? `/approve remove <person>`.

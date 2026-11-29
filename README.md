# 2ndorder

**See what the people building frontier AI ship, before it's news.**

Most executive output is PR. The people who actually move the frontier are the engineers, researchers and PMs at frontier labs like Anthropic, OpenAI, Google DeepMind and xAI, plus the technical leaders and alumni founders who still do the work. 2ndorder finds them, checks that they publish real frontier work, and gives you one feed of what they did this week: videos, blog posts, podcast appearances, lab posts and tweets.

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

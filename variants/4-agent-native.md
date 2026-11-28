# Variant 4 · Agent-native (Claude does the fetching)

> No fetcher code. Each person is a markdown note, and a Claude Code skill reads the note, searches the web, and appends what it finds. The "pipeline" is a prompt.

This leans on tools you already have: WebSearch, `last30days`, `chrome-devtools-axi` for LinkedIn.

## File structure

```
2ndorder/
├── people/
│   ├── karpathy.md            # profile + running log, human-readable
│   └── lauren-tan.md
├── candidates.md              # proposed people, checkbox to approve
├── .claude/skills/
│   ├── discover/SKILL.md      # "find frontier people at <lab>"
│   ├── profile/SKILL.md       # "resolve handles + presence for <name>"
│   └── feed/SKILL.md          # "what did each person do in last N days"
└── out/feed-2026-11-28.md
```

## Storage

`people/karpathy.md`: frontmatter for the machine, body for you and the agent.

```markdown
---
name: Andrej Karpathy
lab: ex-OpenAI
x: karpathy
gh: karpathy
yt: "@AndrejKarpathy"
blog: karpathy.bearblog.dev
presence: 9
last_checked: 2026-11-28
---

## Why
Builds in public; nanochat, Zero to Hero videos. Sets the vocabulary ("vibe coding", "software 3.0").

## Log
- 2026-11-20 · video · Let's build nanochat · https://youtube.com/…
- 2026-11-24 · tweet · on LLM OS framing · https://x.com/karpathy/… (via last30days)
```

`candidates.md`

```markdown
- [ ] Jane Doe · Anthropic · evals · guest on Latent Space 11-22, 2 talks this year
- [x] Sam Lee · xAI · infra · keynote at NeurIPS workshop      ← approved, moves to people/
```

## "Fetcher" contract

A fetcher is a paragraph in the skill rather than a script:

```markdown
<!-- .claude/skills/feed/SKILL.md -->
For each file in people/ (run in parallel):
1. Check yt channel RSS and blog RSS with curl (cheap, exact).
2. Run one WebSearch: "<name>" <lab> after:<today-N> (talks, podcasts, posts).
3. Run last30days for the X handle.
4. Append new items to ## Log (skip urls already there).
Then write out/feed-<date>.md: one section per person with new items, skip silent people.
```

## Pipeline

```
/discover openai ─▶ candidates.md ─▶ [x] ─▶ /profile ─▶ people/*.md
                                                         │
                         /feed --days 7 ◀────────────────┘
                              │
                    appends to each ## Log + writes out/feed.md
```

## Compounding loop

The agent reads the log it wrote last time, so judgment builds up as well as data:

```
/feed ──▶ "Jane Doe appeared next to 2 roster people" ──▶ candidates.md
/feed ──▶ "no activity in 60d, last talk was 2025" ──▶ suggests inactive
/feed ──▶ "## Why" gets sharper each run ("now mostly posting on evals")
```

## Example run

```
> /feed --days 7
  checked 40 people · 14 with activity · 3 new candidates
  → out/feed-2026-11-28.md
```

```markdown
## Lauren Tan · OpenAI
- 🎙 Latent Space: shipping agents (11-22) — first podcast since joining OpenAI
- ✍️ Evals are product specs (11-26) — echoes Karpathy's 11-24 tweet

## 3 people to consider → candidates.md
```

Notice the agent adds context ("first podcast since…", "echoes…") that a script can't.

## Feel

| good | bad |
|---|---|
| fastest to start: write 3 skills, no code | non-deterministic, two runs can differ |
| best at fuzzy work: identity, presence, "why" | token cost scales with people × days |
| a context-aware feed from day one | hard to test; bugs live in prose |

**Pick it when** your bottleneck is judgment (who matters, what's new to *you*) rather than volume.

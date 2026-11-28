# Variant 2 · A folder per person

> Each person gets a folder with a profile and that person's own event log. The roster is just a directory listing. History builds up per person.

This is Variant 1 with memory. The person is the unit for storage as well as for display.

## File structure

```
2ndorder/
├── people/
│   ├── karpathy/
│   │   ├── profile.yaml       # handles, presence, notes
│   │   └── events.jsonl       # append-only, one event per line
│   ├── lauren-tan/
│   │   ├── profile.yaml
│   │   └── events.jsonl
│   └── _candidates/           # same shape, not yet approved
│       └── jane-doe/profile.yaml
├── sources/{roster,feed}/*.py
└── out/feed-2026-11-28.md
```

Approving someone is `mv people/_candidates/jane-doe people/`.

## Storage

`people/karpathy/profile.yaml`

```yaml
name: Andrej Karpathy
lab: ex-OpenAI
status: active                     # later: inactive after monthly check
sources: {x: karpathy, gh: karpathy, yt: UCXUPK…, blog: https://karpathy.bearblog.dev/feed/}
presence:
  score: 9
  evidence: [nanochat repo, yt video 2w ago]
  checked: 2026-11-28
identity: {confidence: high, resolved_via: websearch}
```

`people/karpathy/events.jsonl`

```json
{"kind":"video","title":"Let's build nanochat","url":"https://youtube.com/watch?v=…","at":"2026-11-20","via":["youtube"],"seen":"2026-11-28"}
{"kind":"tweet","title":"the hottest new programming language…","url":"https://x.com/karpathy/status/…","at":"2026-11-24","via":["websearch"],"seen":"2026-11-28"}
```

`seen` is the date your run first saw the event. That gives you **"new since last run"** at no extra cost.

## Fetcher contract

Same as Variant 1: `fetch(person, days) -> [event]`. Only the writer changes:

```python
def save(person_dir, events):
    known = {json.loads(l)["url"] for l in open(person_dir / "events.jsonl")}
    with open(person_dir / "events.jsonl", "a") as f:
        for e in events:
            if e["url"] not in known:
                f.write(json.dumps({**e, "seen": today}) + "\n")
```

## Pipeline

```
people/*/profile.yaml ─▶ fetchers ─▶ append new → people/*/events.jsonl
                                              │
                    feed --days 7 ◀── read jsonl, filter at/seen ──┘
```

Fetching and rendering are now **two separate steps**. You can re-render the feed without fetching anything again.

## Compounding loop

The event logs give the system something to learn from:

```
events.jsonl ──"guest on Latent Space: X"──▶ _candidates/X/  (auto-proposed)
events.jsonl ──0 events in 60 days──▶ status: inactive         (auto-demoted)
```

```
$ 2ndorder discover --from-events
proposed 3 candidates from guests/co-authors in last 30d:
  _candidates/jane-doe     (guest on Latent Space with lauren-tan)
  _candidates/sam-lee      (co-host on Dwarkesh ep with karpathy)
```

## Example run

```
$ 2ndorder fetch && 2ndorder feed --days 7 --new
```

```markdown
# Feed · new since 2026-11-21

## Lauren Tan · OpenAI  ·  2 new
- 🎙 Latent Space: shipping agents (11-22) via podcast, youtube
- ✍️ blog · Evals are product specs (11-26)

## Andrej Karpathy · ex-OpenAI  ·  1 new
- 🐦 "the hottest new programming language…" (11-24)
```

## Feel

| good | bad |
|---|---|
| still just files, you can `cat` a person | many small files (fine for 40, ok for 500) |
| per-person history, "new" is free | queries across people mean scanning every folder |
| one person can be resolved or deleted in isolation | dedup across people (the same podcast for 2 guests) needs a global pass |

**Pick it when** you've run Variant 1 and want "what's new" plus a roster that grows itself.

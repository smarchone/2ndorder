# Variant 1 · Flat files

> Everything is a YAML or markdown file you can open in an editor. Each script reads files and writes files. No database, no stored state.

The simplest version that works. You could build the pilot in a weekend.

## File structure

```
2ndorder/
├── roster.yaml              # approved people (the asset)
├── candidates.yaml          # output of discover, waiting for your approval
├── sources/
│   ├── roster/              # people in
│   │   ├── websearch.py
│   │   ├── youtube.py
│   │   └── linkedin.py
│   └── feed/                # events in
│       ├── youtube.py
│       ├── podcast.py
│       ├── blog.py
│       └── tweet.py
├── 2ndorder.py              # cli: discover | feed
└── out/
    └── feed-2026-11-28.md   # one file per run
```

## Storage

`roster.yaml`: one list, and each person is one entry.

```yaml
- id: karpathy
  name: Andrej Karpathy
  lab: ex-OpenAI
  role: researcher
  sources:
    x: karpathy
    gh: karpathy
    yt: UCXUPKJO5MZQN11PqgIvyuvQ      # channel id → rss
    blog: https://karpathy.bearblog.dev/feed/
    pods: []
  presence: {score: 9, evidence: ["nanochat repo", "yt video 2w ago"]}
  found_via: seed
```

`candidates.yaml` has the same shape plus `status: pending`. You approve someone by changing it to `status: ok`, or by moving the entry into `roster.yaml`.

Events are **never written to disk**. They live in memory for one run and end up as markdown.

## Fetcher contract

A fetcher is one function: it takes a person and a number of days and returns a list of events.

```python
# sources/feed/youtube.py
def fetch(person, days):
    ch = person["sources"].get("yt")
    if not ch: return []
    feed = feedparser.parse(f"https://www.youtube.com/feeds/videos.xml?channel_id={ch}")
    return [
        {"person": person["id"], "kind": "video", "title": e.title,
         "url": e.link, "at": e.published[:10], "via": ["youtube"]}
        for e in feed.entries if age(e.published) <= days
    ]
```

## Pipeline

```
roster.yaml ─▶ for each person × each fetcher ─▶ events[] ─▶ dedup(url) ─▶ group(person) ─▶ feed.md
```

```python
events = [e for p in roster for f in FETCHERS for e in f.fetch(p, days)]
events = merge_by_url(events)          # union the via[] lists
write_md(group_by(events, "person"))
```

## Compounding loop

You run it by hand, and the only thing that builds up over time is `roster.yaml`.

```
discover ─▶ candidates.yaml ─▶ (you edit) ─▶ roster.yaml ─▶ feed
```

Guests on podcasts don't come back in on their own. You notice a name in the feed and add it yourself.

## Example run

```
$ 2ndorder feed --days 7
```

```markdown
# Feed · 2026-11-21 → 2026-11-28

## Andrej Karpathy · ex-OpenAI
- 🎥 video · Let's build nanochat — youtube.com/watch?v=… (11-20)
- 🐦 tweet · "the hottest new programming language is…" — x.com/karpathy/… (11-24) via websearch

## Lauren Tan · OpenAI
- 🎙 podcast · Latent Space: shipping agents — latent.space/p/… (11-22) via podcast, youtube
```

## Feel

| good | bad |
|---|---|
| readable, diffable, git is your history | no memory: you can't tell "new since last run" |
| zero infra | refetches everything every run |
| a fetcher is ~20 lines | roster.yaml gets unwieldy past ~200 people |

**Pick it when** you want to see a feed this week and decide later.

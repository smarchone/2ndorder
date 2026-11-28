# Variant 3 · One event log, everything is a view

> Every fetch adds raw events to one global log. The roster, the feed and the candidates are all queries over that log plus a small roster file.

This one is built around events rather than people, and it prepares for the "signals" / clustering stage.

## File structure

```
2ndorder/
├── roster.yaml                 # small: id + handles only
├── data/
│   ├── events/
│   │   ├── 2026-11-27.jsonl    # one file per fetch day, append-only
│   │   └── 2026-11-28.jsonl
│   └── 2ndorder.duckdb         # optional: query layer over the jsonl
├── sources/{roster,feed}/*.py
├── views/
│   ├── feed.sql                # per-person feed
│   ├── candidates.sql          # people mentioned but not in roster
│   └── stale.sql               # roster people with no events in 60d
└── out/feed-2026-11-28.md
```

## Storage

The raw event is the fetcher's output, unchanged, plus `fetched_at`:

```json
{"person":"lauren-tan","kind":"podcast","title":"Latent Space: shipping agents","url":"https://latent.space/p/…","at":"2026-11-22","via":"podcast","fetched_at":"2026-11-28T08:01"}
{"person":"lauren-tan","kind":"video","title":"Latent Space: shipping agents","url":"https://latent.space/p/…","at":"2026-11-22","via":"youtube","fetched_at":"2026-11-28T08:01"}
{"person":null,"kind":"mention","title":"guest: Jane Doe (Anthropic)","url":"https://latent.space/p/…","at":"2026-11-22","via":"podcast","fetched_at":"2026-11-28T08:01"}
```

Duplicates are **kept** in the raw log. Dedup happens in the view, so you can always reprocess from scratch.

`person: null` + `kind: mention` is how a fetcher says "I saw a name I don't know".

## Fetcher contract

Fetchers can now run **per source** instead of per person. One podcast RSS call covers every guest:

```python
# sources/feed/podcast.py
FEEDS = ["https://www.latent.space/feed", "https://www.dwarkesh.com/feed"]

def fetch(roster, days):
    for url in FEEDS:
        for ep in feedparser.parse(url).entries:
            for name in guests(ep):                       # parse title/description
                yield {"person": roster.match(name), "kind": "podcast", ...}
```

## Pipeline

```
fetchers ──append──▶ data/events/*.jsonl
                           │
          ┌────────────────┼──────────────────┐
     feed.sql         candidates.sql       stale.sql
   (dedup url,      (person null,        (roster − people
    group person)    count ≥ 2)           with events 60d)
          │                │                  │
       feed.md     candidates to approve   mark inactive
```

`views/feed.sql`

```sql
select person, url, any_value(title) title, min(at) at, list(distinct via) via
from read_json('data/events/*.jsonl')
where person is not null and at >= today() - interval 7 day
group by person, url
order by person, at desc;
```

## Compounding loop

The log is the flywheel, and every view feeds back into the roster:

```
         ┌──────────── roster.yaml ◀── approve ◀── candidates.sql
         ▼                                              ▲
     fetchers ─▶ events log ─▶ mentions of unknown people ┘
                     │
                     └─▶ later: embed + cluster ─▶ signals ("3 people on same eval repo")
```

Clustering (from turn 1 of the research) plugs in as just one more view over the same log, with no new data to collect.

## Example run

```
$ 2ndorder fetch
  youtube   38 events   podcast  12   blog  9   tweet  21
$ 2ndorder view feed --days 7
$ 2ndorder view candidates
  jane-doe   3 mentions  (Latent Space guest, co-author w/ lauren-tan, quoted by karpathy)
```

## Feel

| good | bad |
|---|---|
| replayable: change dedup or scoring, rerun the views | the most moving parts of the four |
| per-source fetchers are cheaper (1 rss call, not 40) | name matching (`roster.match`) becomes a real problem |
| clustering/signals come almost for free later | you need DuckDB/SQL comfort to tweak views |

**Pick it when** you're sure signals/clusters are the end goal and want the data shaped for that from day one.

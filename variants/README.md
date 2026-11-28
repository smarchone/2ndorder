# Variants · how to build 2ndorder

Four ways to build it, from simplest to most capable. All of them share the same pieces: **roster sources → profiles → fetchers → events → feed**.

| | storage | memory | fetchers | compounding | effort |
|---|---|---|---|---|---|
| [1 · flat files](1-flat-files.md) | `roster.yaml` + feed.md | none | py, per person | manual | weekend |
| [2 · folder per person](2-file-per-person.md) | `people/<id>/{profile.yaml, events.jsonl}` | per person | py, per person | auto-propose guests, auto-demote silent people | +1 day |
| [3 · event log](3-event-log.md) | global `events/*.jsonl` + SQL views | global, replayable | py, per source | every view feeds the roster; clusters later | +1 week |
| [4 · agent-native](4-agent-native.md) | `people/<id>.md` | the log inside each note | skills (prompts) | agent judgment sharpens with each run | hours |

## How they relate

```
1 ──add per-person log──▶ 2 ──merge logs, add views──▶ 3
                          ▲
4 ── scripts for the cheap parts (rss) ──┘   (hybrid: scripts fetch, agent judges)
```

## A likely path

Start with **2** for the deterministic fetchers (YouTube, podcast and blog RSS) and borrow from **4** for the fuzzy steps (discover, profile/identity, tweets via websearch/last30days). Move to **3** only once signals/clustering are on the table.

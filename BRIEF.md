pain:
- exec feeds (altman, pichai) are mostly PR; the real signal is the people actually building things
- 2ndorder people (senior/staff/principal engineers, VPs, PMs, architects at labs, current + ex) are scattered across blogs, github, youtube, podcasts, x
- 500 people x 6 sources = ~3000 items/week; nobody reads that
- goal: stay current on frontier work, ideally before it shows up in the news

ideas:
- per-person feed (not topic clusters yet); signal formats discussed later
- 3 stages, each rerunnable on its own: roster -> profile -> feed
- roster gate = "frontier presence": public frontier output in the last 6 months (talk, repo with real stars, paper they led, podcast spot); a big title alone isn't enough
- every roster entry says why the person is there (presence score + evidence)
- feed = stream of events: who, kind, title, url, when, via
- url is the dedup key; one podcast found on yt + rss + x = 1 event via 3 sources
- collapse noisy github activity into one event per repo ("12 commits + 3 PR comments on nanochat")
- one-off items (blog post, talk, podcast) stay as their own line
- roster sources and fetchers plug in the same way; podcast guests seen by fetchers become roster candidates
- `2ndorder discover` -> candidate list -> you approve -> roster.yaml (nothing joins without your OK)
- tweets via websearch: low recall, high signal (picks up tweets that got quoted/discussed)
- one websearch per profile resolves identity (handles), fills the presence score, and filters candidates

main components:
- roster sources (sources/roster/*): linkedin, websearch, youtube channels (podcasts/talks/confs); later model cards, lab blogs, arxiv, x lists
  - common candidate output: name, lab, role, found_via, evidence_url
- candidate pipeline: dedup -> websearch (identity + presence) -> score -> approve -> roster.yaml
- roster.yaml: name, lab, role, sources {x, gh, yt, blog, pods}, presence {score, evidence}, found_via
- fetchers (sources/feed/*): youtube (rss), podcast (rss), blog (rss), tweet (websearch / last30days); github later
- event schema: person, kind (video|post|repo_activity|podcast|talk|paper|mention), title, url, at, via[]
- feed: `2ndorder feed --days N` -> filter to last N days, dedup by url, group by person -> feed.md
  - people with no activity don't appear

directions:
- pilot: 4 labs (anthropic, openai, google deepmind, xai) x ~10 people = ~40 profiles
- pilot roster: linkedin + websearch + youtube, filtered by internet presence
- pilot feed: youtube, podcast, blog post, tweet
- pilot success = one `feed --days 7` run turns up something you hadn't seen; if not, fix the roster, not the fetchers
- next steps (pick one):
  - test last30days X source vs websearch on 3 handles for tweet recall
  - write the profile websearch (filter candidates + fill handles + presence)
  - scaffold repo: sources/roster/*, sources/feed/*, roster.yaml
- later: active/inactive labels + monthly checkups, signal/cluster format, more roster sources, github fetcher

constraints:
- run on command only; no scheduler, no stored state yet (each run filters by --days N)
- keep it simple; small pilot (40 good profiles > 400 rough ones)
- linkedin: no continuous crawling; pull every few weeks through the logged-in browser (chrome-devtools), a few dozen profiles per pull, to stay under the ban threshold
- x api is expensive and scraping breaks often -> tweets are best-effort via websearch; 1-2 day indexing lag, so --days 1 may miss some
- identity: resolve once via websearch, cache in profile (~1 search per person)
- search names: "gemini" -> google deepmind, "grok" -> xai

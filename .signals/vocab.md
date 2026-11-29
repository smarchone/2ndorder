# Vocab
| Term | What it is | Why it must exist |
|---|---|---|
| **Employee** | a current or past engineer, manager or expert (senior/staff/principal eng, PM, architect, VP) at a frontier AI lab, with frontier presence | the unit being watched; includes technically involved executives, not non-technical ones |
| **Frontier presence** | recent public output on frontier work (talks, podcasts, blogs, repos, papers, tweets), checked by a quick websearch | keeps the roster small and signal-heavy |
| **Candidate** | a person surfaced by a roster source, not yet in the roster (unprofiled, uncertain, or `approval: manual`) | separates discovery from admission |
| **Roster** | the folders in `people/`: the admitted employees being watched | the feed reads only from it |
| **Profile** | `people/<id>/profile.yaml`: title, about, focus, notable, name, lab, role, handles (x, gh, yt, blog, podcasts, portfolio), presence evidence | where each person publishes; resolved once |
| **Roster source** | a script that emits candidates (linkedin, websearch, youtube, …) | pluggable way to grow the roster |
| **Fetcher** | a shared script per platform that emits events for profiles | one script serves every person |
| **Event** | one thing a person did: kind, title, url, date | the unit of the feed |
| **Feed** | events in the last N days, grouped per person | the output |
| **Event log** | `people/<id>/events.jsonl`: every event seen for one person, append-only, with a `seen` date | gives history and "new since last run" |
| **Watch list** | `watch.yaml`: shows and pilot-lab blogs polled once per run for the whole roster | appearances become events; guests and bylines become candidates |
| **Rejected** | `people/_rejected/<id>/`: a candidate the operator turned down, with reason | discover never proposes them again |

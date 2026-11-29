---
name: profile
description: Resolve one person's identity (X, GitHub, YouTube channel id, blog feed, podcasts they host) and frontier-presence score by web search, and write their profile.yaml. Use when the user runs /profile <name or id>, or when discover needs a candidate profiled.
---

# profile

One person, resolved once. The result is cached in `profile.yaml`; don't re-resolve unless asked or `identity.confidence` is low.

## Steps

1. 1–3 web searches (your agent's search tool): `"<name>" <lab>`, then `"<name>" github OR youtube OR blog OR podcast` if needed. The same results give the handles and the presence evidence.
2. **Identity**: confirm that each handle belongs to *this* person (bio mentions the lab, links between the accounts). Common names ("Alex Chen") need two independent links, otherwise leave the field out and set `confidence: low`.
3. **Feeds**, which must be machine-readable for the fetchers:
   - `yt`: channel id `UC...`. Get it from the channel page: `curl -sL https://www.youtube.com/@handle | grep -o '"channelId":"UC[^"]*"' | head -1`.
   - `blog`: an RSS/Atom URL that returns 200 (try `/feed`, `/rss`, `/feed.xml`, `/atom.xml`, `/index.xml`). Verify with curl.
   - `hosts`: RSS feeds of podcasts they host (not ones they guested on).
4. **Presence** 0–10, judged on the last 6 months of public frontier output:
   - 9–10: regular widely-followed output (talks + repos + posts)
   - 6–8: several appearances or one major one (podcast guest, led paper, starred repo)
   - 3–5: occasional, thin
   - 0–2: title only
5. **About**, from the same search results (no extra searches unless thin):
   - `title`: exact current job title ("Member of Technical Staff", "Research Scientist, Gemini"). A byline title from discover counts.
   - `role`: coarse bucket: researcher · engineer · pm · architect · manager.
   - `about`: 1–2 plain sentences on what they work on now and why they matter to the frontier.
   - `focus`: 2–5 short areas of interest (e.g. `[evals, agents, interpretability]`).
   - `notable`: up to 4 accomplishments a reader would recognize: papers led, products shipped, repos, roles held. Cite nothing you couldn't confirm.
6. Write the file (candidates → `people/_candidates/<id>/`, roster updates → `people/<lab>/<id>/`; if you change `lab`, the cli moves the folder on its next run):

```yaml
name: Lauren Tan
aliases: []
lab: OpenAI
role: engineer
title: Member of Technical Staff
about: Builds agent tooling at OpenAI; talks often about shipping agents and evals as product specs.
focus: [agents, evals, developer tools]
notable:
  - led <project>
  - author of <widely-read post>
x: <handle>
gh: <handle>
yt: UC...
blog: https://.../feed.xml
hosts: []
presence:
  score: 7
  evidence: ["Latent Space guest 2026-10", "talk at AI Engineer Summit"]
  checked: <today>
identity: {confidence: high | medium | low, resolved_via: websearch}
found_via: <source>
evidence_url: https://...
```

Omit any field you could not confirm rather than guessing.

# Research · 2ndorder

Intuition-panel conversation (CEO, PM, Architect) that shaped the idea, 2026-11-28.
Decisions from it are stored in `.signals/`.

---

## Turn 1

**User:**

> influential people in ai are the one driving the ai labs.
> the key influencers like sam altman, sundar pichai etc... are easy to spot what they are up to. but they are executives and not the on ground thinkers/engineers etc..
>
> i want to generate a feed of recent activities of people that are close to such influencers.
> engineers, managers, experts working in ai labs - openai, anthropic, google deepmind, ....etc.
> current, past engineers, managers, experts -- lets call them employees.
>
> the frontier engineers - like andrej karpathy, peter Steinberger, Lauren Tan spacex engineer by name potato etc...
>
> adding these second order influencers - scrape linkedin to get the employees.
> generating feed - scrape for blog posts, github, youtube, podcasts, news for anything new in last N days by them.
>
> this feed is to keep me current about the ai frontier work.
> a surveillance of sorts.
>
> WDYT ?

**CEO:** The idea holds up. Exec feeds are mostly PR, and the useful signal comes from the people actually building things. But don't think of this as surveillance. Think of it as a radar for where the frontier is moving, about 30 days before it shows up in the news. What you want out of it is a picture of what's shifting, more than a log of what each person did.

**PM:** The hard part is that 500 people × 6 sources gives you 3,000 items a week and you'll read none of them. Your morning should look like "3 Anthropic ex-researchers starred the same eval repo; Karpathy's new video riffs on it." So what do you actually open each day: a list of people, or clusters of topics?

**Architect:** LinkedIn will kill this project. It blocks scraping aggressively, it's legally hostile to it, and the data goes stale. Build the list of people from public graphs instead: GitHub orgs, arXiv author lists, X follow graphs of seed people, and podcast guest lists. After that, each source is just a cheap RSS or API poll, and all the real work happens in dedup and clustering.
```
seeds(20) ──follow/coauthor graph──▶ people(~500)
people ──poll gh/yt/blog/x/arxiv──▶ raw items
raw ──embed+cluster──▶ 5 "signals"/day
```

**Your move:** Choose one of these: (a) a topic-cluster digest or a per-person feed, (b) how to grow the list of people from a handful of seeds without LinkedIn, or (c) what N should be and how often the digest lands.

---

## Turn 2

**User:**

> surveil will be per person. the scripts can be shared (youtube, medium etc..).
> first lets get the feed. later we can discuss the format of signals.
> for now ill run on command. lets not complicate things.
>
> we will not scrape linkedin continuously -- just will be less frequent.
> we will consider senior, staff engineers. VP, PM, Architect, principle engineers etc... -- anyone working on forntier and has some 2ndorder signal to contribute.
>
> once we get the people to surveil, we can create profile - their blog site, youtube channel, x handles, podcasts, github repo, portfolio etc..
>
> also seeding prople from follow/coauthor graphs is also good -- secondary source of adding people.

**CEO:** Good, that gives three separate stages: roster, profile, feed. Each can be rerun on its own. The asset that compounds over time is the profile, a YAML file per person that lists everywhere they publish. The feed is just a cheap pass over those files.

**PM:** On command it runs `2ndorder feed --days 7`, and each person who did something gets a card: "Lauren Tan: 2 commits to repo X, 1 podcast guest spot, 1 blog post." People with no activity don't appear at all. Which title levels you filter on matters less than the "has public output" test: a staff engineer with zero blogs, repos or talks adds nothing to the feed. Do we drop people like that from the roster?

**Architect:** Connecting a LinkedIn name to their X, GitHub and YouTube accounts is the hard part. "Alex Chen, OpenAI" matches 40 handles. Resolve identity once and record it with a confidence level, and you confirm the uncertain ones by hand. Infrequent LinkedIn pulls work best as a logged-in export or search results, not a crawler, or the account gets banned.
```
roster.csv ──resolve(once)──▶ people/karpathy.yaml {x, gh, yt, blog, pods}
people/*.yaml ──fetchers/{yt,gh,rss,x,pod}──▶ items ──group by person──▶ feed.md
```

**Your move:** Pick one: (a) the profile YAML schema and how confidence is recorded, (b) which fetchers to build first (my guess: GitHub, YouTube, RSS), or (c) a seed list of ~20 people to bootstrap from.

---

## Turn 3

**User:**

> we can label profiles as active/inactive and do monthly check ups -- later; not now.
> identity can be solved with a quick web search.
> im open to get the roster from any mechanism, not fixated on linkedin

**CEO:** Then build the roster from what the labs publish about themselves. Model cards and technical reports list every contributor by name: the Gemini report alone has about 1,000 authors, and OpenAI's system cards list hundreds more. That gives you a roster with lab affiliation already attached.

**PM:** That list is too big, though. A thousand Gemini authors would bury Karpathy. Rank by how visible each person already is: lead or core contributor, invited onto a podcast like Latent Space or Dwarkesh, or included in a curated X list. The first run should land around 150 people you'd actually want to read.

**Architect:** Each roster source gets its own small adapter that outputs the same fields: `name, lab, role, source, evidence_url`. Identity checks by web search cost one call per person, so 150 people is 150 searches. Cache the results in the profile and you only pay once.
```
model cards ─┐
lab blogs ───┤
arXiv ───────┼─▶ roster.csv ─▶ websearch ─▶ people/*.yaml ─▶ feed
pod guests ──┤    (dedup)     (once, cached)
X lists ─────┘
```

**Your move:** Should I (a) start building with model cards plus podcast guests as the first two roster adapters, (b) settle the profile YAML fields first, or (c) agree on the visibility rank that cuts the list to ~150?

---

## Turn 4

**User:**

> good frontier presence can be a good filter to cut down the noise.
> roster can be yaml (easier to read)

**CEO:** "Frontier presence" should be the gate for getting into the roster, and it should be something you can count. Someone qualifies when they've published something public about frontier work in the last 6 months: a talk, a repo with real stars, a paper they led, a podcast appearance. A big title alone isn't enough.

**PM:** Every entry in the roster says why the person is there. "Lauren Tan, OpenAI → 3 podcast guest spots + an active repo" earns a place. "Staff Eng, DeepMind → paper author #412" does not. Each night you'd see five cards worth reading, not 150 names you have to skim.

**Architect:** The presence score comes for free during the identity web search, because the same search that finds the handles also shows activity. Store it in `roster.yaml` with the evidence, set a threshold, and you're done. The feed then reads only from people in the roster who passed.
```yaml
- name: Andrej Karpathy
  lab: ex-OpenAI, ex-Tesla
  role: researcher
  sources: {x: karpathy, gh: karpathy, yt: "@AndrejKarpathy", blog: karpathy.bearblog.dev}
  presence: {score: 9, evidence: [yt video 2w ago, nanochat repo]}
  found_via: seed
```

**Your move:** Do you want (a) the scoring rubric spelled out (what counts as a 1 and what counts as a 9), (b) to lock this shape in and start building the roster with 20 seeds, or (c) to talk about what one person's feed card looks like?

---

## Turn 5

**User:**

> feed is basically events. blog post link, or PR/comment on github repo, or internet appearance. etc..

**CEO:** Agreed, the feed is just a stream of events. Each event is one thing that happened: who did it, what kind of thing it was, where, and when, plus the link. Your source scripts pull events in, and the feed groups and sorts them.

**PM:** GitHub will drown everything else, because one engineer can leave 40 comments in a day. Group the noisy kinds into one event per repo: "Karpathy: 12 commits + 3 PR comments on nanochat," shown with a single link. One-off items like blog posts, talks and podcasts each stay as their own line.

**Architect:** Each fetcher outputs the same event schema, and the link (`url`) is the key for removing duplicates. Say the same podcast turns up on YouTube, in the podcast RSS, and in a tweet: it's one event, found through three sources. Each run keeps only events newer than `--days N`, so no stored state is needed yet.
```yaml
- person: karpathy
  kind: video | post | repo_activity | podcast | talk | paper | mention
  title: "Let's build nanochat"
  url: https://youtube.com/...
  at: 2026-11-20
  via: [youtube, x]
```

**Your move:** Should I (a) fix the full list of `kind` values, (b) decide whether "mentions" (articles about them) count or only things they made, or (c) start building: a 20-seed roster plus the YouTube, GitHub and RSS fetchers?

---

## Turn 6

**User:**

> lets add support for roster sources as well.
> youtube channels - podcasts, talks, conferences etc...
> linkedin
> websearch - eg: influential engineers from anthropic with public appearances
> and more...

**CEO:** The system now mirrors itself. Roster sources take in people and fetchers take in events, and both are small scripts that plug in the same way. Even better, each feeds the other: a guest who shows up on a podcast your fetchers already watch becomes a candidate for the roster.

**PM:** Running `2ndorder discover` gives you a candidate list to review: "14 new people: 6 from Latent Space guests, 5 from a web search for 'Anthropic engineers talks', 3 from LinkedIn." You approve them and they go into `roster.yaml`. Nothing joins without your OK, so the feed stays something you've curated.

**Architect:** Every roster source outputs the same candidate format (`name, lab, role, found_via, evidence_url`). Candidates then go through one shared pipeline: dedup, then identity check by web search, then presence score. For LinkedIn, pull every few weeks through your logged-in browser (driven by a tool like chrome-devtools) rather than a headless crawler, and cap it at a few dozen profiles per pull so it stays under the ban threshold.
```
roster sources              fetchers
yt channels ─┐            ┌─ youtube
linkedin ────┼▶ candidates ▶ dedup ▶ websearch ▶ score ▶ [you approve] ▶ roster.yaml
websearch ───┤                                                         │
pods/confs ──┘      ◀──────── guests/mentions ◀── events ◀─────────────┘
```

**Your move:** Want to (a) lock the shape and scaffold the repo (`sources/roster/*`, `sources/feed/*`, `roster.yaml`), (b) choose the first 3 roster sources to build, or (c) decide where "approve" happens (editing the YAML by hand or a quick yes/no step in the CLI)?

---

## Turn 7

**User:**

> pilot :
> initial roster : linkedin, websearch, youtube (filtered by internet presence)
> labs : anthropic, openai, gemini, grok
> create profiles (influential), generate feed (youtube, podcast, blogpost, tweet)
>
> WDYT ?

**CEO:** Ship it, but keep it small: about 10 people per lab, so 40 profiles in total. Note that Gemini really means Google DeepMind and Grok means xAI, so search under those names. Forty good profiles will tell you whether the feed feels right; 400 rough ones won't.

**PM:** For the pilot to count as a success, one run of `feed --days 7` should give you something you hadn't seen yet, like "xAI engineer gave a talk at a conference you missed" or "an Anthropic PM wrote a blog post about evals." If week one turns up nothing new, the roster is wrong, not the fetchers.

**Architect:** Tweets are the weak spot. X's API is expensive and scraping it breaks constantly, so treat tweets as best-effort for the pilot, through web search or a browser session. YouTube and podcasts are mostly the same pipeline (YouTube RSS plus podcast RSS), and blog posts are plain RSS. That makes three of the four feed types cheap and reliable.
```
pilot: 4 labs × ~10 people = 40 profiles
roster:  linkedin | websearch | youtube  ─▶ presence filter ─▶ roster.yaml
feed:    yt+pods (rss) ✓  blogs (rss) ✓  tweets (best-effort) ~
```

**Your move:** Want me to (a) scaffold the repo and build the roster step for one lab first, (b) decide how tweets get pulled (web search, browser, or a paid API), or (c) write the 40-person target list by hand as seeds?

---

## Turn 8

**User:**

> agreed. a quick websearch on profile can help filter candidates as well.
> if tweets are expensive, can we not just do websearch ??

**CEO:** Yes, and it's arguably the better filter anyway. Web search finds the tweets that got picked up, quoted or discussed, and skips the throwaway ones. You lose completeness but keep the signal.

**PM:** A tweet card would read "Karpathy tweet on X, quoted in 3 articles," and that's the one you'd have wanted anyway. The catch is lag: a tweet may take a day or two to show up in search results, so a `--days 1` run might miss it. That's acceptable for a feed you run on demand.

**Architect:** Search engines index only a small share of tweets, and they skew toward ones that already went viral. Use one query per person per run, something like `site:x.com/<handle>` limited to recent results, and that's about 40 searches for the pilot. You already have the `last30days` tool set up with X as a source, so check whether it gives better coverage before writing a new fetcher.
```
tweets:  websearch site:x.com/<handle> (recent)  ── low recall, high signal
   or    last30days X source (already installed) ── try first
```

**Your move:** Do you want to (a) lock in the pilot and scaffold the repo now, (b) first test `last30days` against 3 handles to compare its recall with web search, or (c) write the profile-level web search that both filters candidates and fills in their handles?



--


What already exists
- Following people across platforms: Fraidycat (https://github.com/illuminautical/fraidycat) follows people across blogs, YouTube and Twitter, though it hasn't been updated much since 2025. 1Feed (https://www.ghacks.net/?p=169404) and Inoreader (https://jp.inoreader.com/blog/2026/01/follow-different-sources.html) are feed readers that also handle podcasts, YouTube and GitHub. All of them make you build the list of people by hand.
- Feeds for the labs themselves: OpenAI and DeepMind publish RSS feeds (https://feeder.co/knowledge-base/rss-content/ai-news-rss-feeds/), and community repos (https://github.com/alan-turing-institute/ai-rss-feeds) collect more. These cover the companies, not their people.
- Lists curated by people: for example high-signal AI creators to follow in 2026 (https://laoujin.github.io/Atlas/research/2026-04-28-high-signal-ai-software-creators-to-follow-in-2026/), LessWrong's "who I follow" (https://www.lesswrong.com/posts/9nMvhXvceaiKEzkB3/who-i-follow), and 80,000 Hours' picks (https://www.sequenzy.com/email-examples/brands/80-000-hours/emails/the-ai-writers-we-actually-follow). They're static and go stale.
- Newsletters such as Latent Space, Import AI, AlphaSignal (https://alphasignalai.substack.com/about) and Ahead of AI (https://daily.dev/agentic-ai-hub/blogs-publications/) aggregate around topics, not people.
- Do-it-yourself: one write-up describes a workflow that pulls notable OpenAI and Anthropic employees' recent posts and summarizes them (https://daily.dev/blog/best-ai-news-sources/). That's close in spirit, but it's limited to X and hand-built.

What nobody seems to have built is the roster side: finding lab employees automatically and keeping only those with frontier presence. Every tool above assumes you already know who to follow, and that's the hard part you're solving. The thesis also has backing from investors: Gavin Baker has made the point that tracking a few hundred well-chosen people shows you the field moving (https://tw.linkedin.com/in/daniel-yang-7862a750).

"""Render the roster (people/docs/roster.html) and the last feed run (people/docs/feed.html) as quiet linked pages.

Static files, a little JS for the lab picker (roster: one lab at a time; feed: All or one lab), no server, no network. People data never leaves the machine.
Built for a glance: people by lab (this week's items live on the feed page)
(click a name: why they matter + their socials; right edge = last heard from). One lab shows at a time, picked
in the minimap; candidates and rejected people are under Others.
"""
import json
import re
from datetime import date, datetime
from html import escape as e

LAB = {"Google DeepMind": "DeepMind"}

_CSS = """:root{--bg:#fdfdfc;--ink:#1a1a1a;--mute:#8a8a85;--faint:#c9c9c4;--hover:#f3f3f1;--accent:#5b67c9}
@media(prefers-color-scheme:dark){:root{--bg:#141414;--ink:#ececea;--mute:#8d8d88;--faint:#4a4a47;--hover:#1e1e1e;--accent:#aab4ff}}
*{box-sizing:border-box}
html{scrollbar-width:none}html::-webkit-scrollbar{display:none}
body{margin:0;background:var(--bg);color:var(--ink);font:14.4px/1.55 -apple-system,BlinkMacSystemFont,"Inter",system-ui,sans-serif;-webkit-font-smoothing:antialiased}
main{max-width:620px;margin:0 auto;padding:72px 24px 120px}
h1{font-size:19.8px;font-weight:600;margin:0;letter-spacing:-.01em}
.sub{color:var(--mute);margin:4px 0 0}
h2{font-size:11.7px;font-weight:500;color:var(--mute);margin:48px 0 10px}h2 .c{color:var(--faint);margin-left:4px}
a{color:inherit;text-decoration:none;transition:color .12s,opacity .12s}a:hover{color:var(--accent)}
ul{list-style:none;margin:0;padding:0}
.new li{display:flex;gap:14px;align-items:baseline;margin:8px 0}
.d,.t{color:var(--mute);font-size:12.6px;font-variant-numeric:tabular-nums}.new .d{flex:0 0 40px;color:var(--accent)}.t.hot{color:var(--accent)}
.it{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.ps li{margin:0 0 4px}
.ps summary,.ps .row{list-style:none;padding:7px 10px;margin:0 -10px;border-radius:8px}.ps summary{cursor:pointer}
.ps summary::-webkit-details-marker{display:none}.ps summary:hover{background:var(--hover)}
.ps details[open] summary .s{white-space:normal}.ps details[open] summary .n{color:var(--accent)}
.ps details[open]{background:var(--hover);border-radius:10px;margin:6px -10px 10px;padding:0 10px}
.ps details[open] summary{margin:0 -10px;background:none}
.b{padding:0 0 14px;font-size:13.5px}
.b .ab{margin:4px 0 12px;line-height:1.6}
.tags{display:flex;flex-wrap:wrap;gap:6px;margin:0 0 14px}
.tag{font-size:11.7px;color:var(--accent);background:color-mix(in srgb,var(--accent) 12%,transparent);padding:2px 8px;border-radius:999px}
.lbl{font-size:10.8px;letter-spacing:.08em;text-transform:uppercase;color:var(--mute);margin:14px 0 6px}
.b .new li{margin:5px 0;font-size:12.6px}
.nb{margin:0;padding-left:0}.nb li{color:var(--ink);opacity:.85;font-size:12.6px;margin:4px 0;padding-left:14px;position:relative}
.nb li::before{content:"–";position:absolute;left:0;color:var(--accent)}
.so{font-size:12.6px;margin:14px 0 0;padding-top:10px;border-top:1px solid color-mix(in srgb,var(--mute) 20%,transparent)}.so a{color:var(--accent)}.so a:hover{color:var(--ink)}.r{display:flex;justify-content:space-between;gap:12px;align-items:baseline}
.s{color:var(--mute);font-size:12.6px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.l{color:var(--mute)}
section.lab{display:none}section.lab.on{display:block}
.others{color:var(--mute);font-size:12.6px}.others li{margin:0 0 12px}.others li .n{color:var(--ink)}
nav{position:fixed;top:72px;left:calc(50% - 310px - 190px);width:150px;display:flex;flex-direction:column;gap:2px;font-size:12.6px}
nav a{display:flex;justify-content:space-between;padding:4px 10px;border-radius:6px;color:var(--mute)}
nav a:hover{color:var(--ink);background:var(--hover)}
nav a.ex{padding-left:22px;font-size:11.7px}nav a.o{margin-top:10px}
nav a.on{color:var(--accent);background:var(--hover)}nav .c{color:var(--faint);font-variant-numeric:tabular-nums}
.brand{position:fixed;top:76px;left:calc(50% - 310px - 190px);width:150px;padding:0 10px;display:inline-flex;align-items:center;gap:7px;font-size:14.4px;font-weight:600;letter-spacing:-.02em;color:var(--ink)}
.brand:hover{opacity:.85}
.brand svg{width:20px;height:20px;display:block;flex:none}
.head{display:flex;align-items:baseline;justify-content:space-between;gap:16px}
.tabs{display:flex;gap:16px;margin:0;flex:none;font-size:12.6px;color:var(--mute)}.tabs a.on{color:var(--accent)}
@media(max-width:1000px){
nav{position:sticky;top:0;left:auto;width:auto;z-index:2;flex-direction:row;gap:6px;overflow-x:auto;scrollbar-width:none;
  margin:20px -18px 0;padding:10px 18px;background:var(--bg);font-size:12.6px}
nav::-webkit-scrollbar{display:none}
nav a{flex:0 0 auto;gap:6px;padding:5px 12px;border-radius:999px;background:var(--hover)}nav a.o{margin-top:0}
section.lab h2{margin-top:18px}
.brand{position:static;width:auto;padding:0;margin:0 0 14px}
}
@media(max-width:600px){
main{padding:28px 18px 80px}
.head{flex-wrap:wrap;gap:8px 16px}
.tabs{font-size:13.5px;gap:20px}
.s,.ps details[open] summary .s{white-space:normal}
.new li{gap:10px}.new .d{flex:0 0 28px}
.it{white-space:normal;overflow:visible}
.new .k{display:none}
.ps details[open]{margin-left:-12px;margin-right:-12px;padding:0 12px}
}
.ff{margin-top:36px}.ff li{display:block;margin:0 0 16px}.ff li.off{display:none}
.ff .it{display:block;white-space:normal}
.mt{color:var(--mute);font-size:12.6px;margin-top:2px}.mt a{color:var(--ink);opacity:.8}.mt a:hover{opacity:1;color:var(--accent)}.mt .d{color:var(--accent)}
.pf{margin-top:28px}.k{color:var(--faint);font-size:12.6px;white-space:nowrap}
"""

_LOGO = (
    '<a class="brand" href="feed.html" aria-label="2ndorder">'
    '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true">'
    '<circle cx="6" cy="18" r="2.2" fill="currentColor"/>'
    '<path d="M6 11.5 A6.5 6.5 0 0 1 12.5 18" stroke="currentColor" stroke-width="2" stroke-linecap="round" opacity=".32"/>'
    '<path d="M6 5.5 A12.5 12.5 0 0 1 18.5 18" stroke="var(--accent)" stroke-width="2.2" stroke-linecap="round"/>'
    '</svg><span>2ndorder</span></a>'
)


def _header(on, title, sub):
    links = "".join(f'<a href="{f}.html"{' class="on"' if f == on else ""}>{t}</a>' for f, t in [("feed", "Feed"), ("roster", "Roster")])
    return f'{_LOGO}<header class="head"><div><h1>{title}</h1><p class="sub">{sub}</p></div><p class="tabs">{links}</p></header>'


def _text(x):  # yaml turns "a: b" list items into dicts; show them as written
    return ", ".join(f"{k}: {v}" for k, v in x.items()) if isinstance(x, dict) else str(x)


def _lab(p):
    lab = p.get("lab") or "?"
    ex = lab.startswith("ex-")
    base = lab[3:] if ex else lab
    return ("ex-" if ex else "") + LAB.get(base, base)


def _base_lab(p):  # the lab someone is grouped under: current, else the one they left
    base = (p.get("lab") or "?").removeprefix("ex-")
    return LAB.get(base, base)


def _gid(lab):
    return re.sub(r"[^a-z0-9]+", "-", lab.lower())


def _ago(at, today):
    if not at:
        return ""
    d = (today - date.fromisoformat(at[:10])).days
    return "today" if d <= 0 else f"{d}d" if d < 60 else f"{d // 30}mo"


def _site(feed):  # a blog feed url → the blog itself
    for tail in ("/feed.xml", "/rss.xml", "/atom.xml", "/index.xml", "/feed", "/rss"):
        if feed.endswith(tail):
            return feed[: -len(tail)] or feed
    return feed


def _socials(p):
    return " · ".join(f'<a href="{e(u)}">{k}</a>' for k, u in _links(p))


def _links(p):
    """Their online presence only (never the evidence url discover found them by): [(label, url)]."""
    out = []
    if p.get("x"):
        out.append(("X", f'https://x.com/{p["x"]}'))
    if p.get("gh"):
        out.append(("GitHub", f'https://github.com/{p["gh"]}'))
    if p.get("blog"):
        out.append(("Blog", _site(p["blog"])))
    if p.get("yt"):
        out.append(("YouTube", f'https://www.youtube.com/channel/{p["yt"]}'))
    return out


def _person(pid, p, ev, today):
    lab = p.get("lab") or ""
    title = p.get("title") or p.get("role") or ""
    if lab.startswith("ex-") and title.lower().startswith("former "):
        title = title[7:]
    sub = " · ".join(x for x in [_lab(p) if lab.startswith("ex-") else "", title] if x)
    hot = " hot" if ev and (today - date.fromisoformat(ev[0]["at"][:10])).days <= 7 else ""
    last = f'<span class="t{hot}">{_ago(ev[0]["at"], today)}</span>' if ev else ""
    notable = "".join(f"<li>{e(_text(n))}</li>" for n in p.get("notable") or [])
    focus = "".join(f'<span class="tag">{e(_text(f))}</span>' for f in p.get("focus") or [])
    recent = "".join(f'<li><span class="d">{_ago(x["at"], today)}</span><a class="it" href="{e(x["url"])}">{e(x["title"])}</a>'
                     f'<span class="k">{e(x["kind"])}</span></li>' for x in ev[:3])
    socials = " · ".join(x for x in [f'<a href="person.html#{e(pid)}">Profile</a>', _socials(p)] if x)
    body = (f'<p class="ab">{e(p["about"])}</p>' if p.get("about") else "") + \
           (f'<div class="tags">{focus}</div>' if focus else "") + \
           (f'<div class="lbl">Notable</div><ul class="nb">{notable}</ul>' if notable else "") + \
           (f'<div class="lbl">Recent</div><ul class="new">{recent}</ul>' if recent else "") + \
           (f'<p class="so">{socials}</p>' if socials else "")
    head = f'<div class="r"><span class="n">{e(p.get("name", pid))}</span>{last}</div><div class="s">{e(sub)}</div>'
    return f'<li><details><summary>{head}</summary><div class="b">{body}</div></details></li>' if body else f'<li><div class="row">{head}</div></li>'


def page(roster, candidates, rejected, today=None):
    """roster: [(id, profile, events)], candidates/rejected: [(id, profile)] → html str."""
    today = date.fromisoformat(today) if isinstance(today, str) else today or date.today()
    people = [(pid, p, sorted(ev, key=lambda x: x["at"], reverse=True)) for pid, p, ev in roster]

    # everyone, grouped by their most recent lab: where they are now, else the lab they left (row says ex-<lab>)
    groups = {}
    for pid, p, ev in people:
        groups.setdefault(_base_lab(p), []).append((pid, p, ev))
    blocks, nav = "", []
    for lab, ps in sorted(groups.items(), key=lambda g: (-len(g[1]), g[0])):
        gid = _gid(lab)
        ps.sort(key=lambda r: r[1].get("name", ""))
        ps.sort(key=lambda r: r[2][0]["at"] if r[2] else "", reverse=True)
        blocks += f'<section class="lab" data-lab="{gid}"><h2>{e(lab)} <span class="c">{len(ps)}</span></h2><ul class="ps">{"".join(_person(*r, today) for r in ps)}</ul></section>'
        nav.append(f'<a href="#{gid}">{e(lab)}<span class="c">{len(ps)}</span></a>')
    n_others = len(candidates) + len(rejected)
    minimap = ("<nav>" + "".join(nav) +
               (f'<a href="#others" class="o">Others<span class="c">{n_others}</span></a>' if n_others else "") + "</nav>")

    def other(pid, p, note):
        return f'<li><span class="n">{e(p.get("name", pid))}</span> <span class="l">· {e(_lab(p))}</span><div class="s">{e(note)}</div></li>'
    others = "".join(other(pid, p, "waiting for /approve") for pid, p in candidates) + \
             "".join(other(pid, p, (p.get("rejected") or {}).get("why", "")) for pid, p in rejected)

    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Roster</title>
<style>
{_CSS}</style></head><body><main>
{_header("roster", "Roster", f"{len(people)} people")}
{minimap}
{blocks}
{f'<section class="lab others" data-lab="others"><h2>Others <span class="c">{n_others}{f" · {len(candidates)} waiting" if candidates else ""}</span></h2><ul>{others}</ul></section>' if others else ""}
</main>
<script>
// one lab at a time: the minimap picks which section shows (no scrolling, the hash remembers it)
const links = [...document.querySelectorAll("nav a")], secs = [...document.querySelectorAll("section.lab")];
const show = id => {{
  if (!secs.some(s => s.dataset.lab === id)) id = secs[0]?.dataset.lab;
  secs.forEach(s => s.classList.toggle("on", s.dataset.lab === id));
  links.forEach(a => a.classList.toggle("on", a.hash === "#" + id));
}};
links.forEach(a => a.addEventListener("click", ev => {{ ev.preventDefault(); history.replaceState(null, "", a.hash); show(a.hash.slice(1)); place(); }}));
const nav = document.querySelector("nav");
const narrow = matchMedia("(max-width:1000px)");
const place = () => {{ if (narrow.matches) {{ if (nav) nav.style.top = ""; return; }} const cur = document.querySelector("section.lab.on"); if (nav && cur) nav.style.top = Math.max(112, cur.getBoundingClientRect().top - 4) + "px"; }};
addEventListener("scroll", place, {{passive: true}}); addEventListener("resize", place); addEventListener("load", place);
show(location.hash.slice(1)); place();
</script></body></html>
"""


def _short(title):  # "Staff Engineer, AI Developer Experience" → "Staff Engineer"
    return re.split(r"\s*[,;(]", title, 1)[0].strip() or title


def feed_page(last, today=None):
    """last: the saved feed run {title, at, people: [{id, profile, events}]} (or None) → html str.
    One flat list, newest first. Each item is two rows: the title (linked), then age · author, short title · lab; the author links to
    their profile;
    an item shared by two roster people (e.g. one podcast) shows once with both authors."""
    today = date.fromisoformat(today) if isinstance(today, str) else today or date.today()
    items = {}  # url → (event, [(id, profile)])
    for g in (last or {}).get("people", []):
        for x in g["events"]:
            items.setdefault(x["url"], (x, []))[1].append((g["id"], g["profile"]))
    rows, counts = "", {}
    for x, who in sorted(items.values(), key=lambda r: r[0]["at"], reverse=True):
        labs = list(dict.fromkeys(_base_lab(p) for _, p in who))
        for lab in labs:
            counts[(_gid(lab), lab)] = counts.get((_gid(lab), lab), 0) + 1
        authors = "; ".join(f'<a href="person.html#{e(pid)}">{e(p.get("name", pid))}</a>'
                            + (f', <span title="{e(t)}">{e(_short(t))}</span>' if (t := p.get("title") or p.get("role")) else "")
                            for pid, p in who)
        meta = " · ".join([f'<span class="d" title="{e(x["at"])}">{_ago(x["at"], today)}</span>', authors, e(", ".join(labs))])
        rows += (f'<li data-lab="{" ".join(_gid(l) for l in labs)}"><a class="it" href="{e(x["url"])}" target="_blank" rel="noopener">{e(x["title"])}</a>'
                 f'<div class="mt">{meta}</div></li>')
    n = len(items)
    blocks = f'<ul class="new ff">{rows}</ul>' if rows else ""
    sub = f'Last updated on {datetime.fromisoformat(last["at"]):%-d %b %Y}' if last else "No feed run yet. Run /feed."
    # lab filter: All first (the feed is one newest-first stream), then labs by item count
    labs = sorted(counts.items(), key=lambda c: (-c[1], c[0][1]))
    minimap = ("<nav>" + f'<a href="#all">All<span class="c">{n}</span></a>' +
               "".join(f'<a href="#{gid}">{e(lab)}<span class="c">{c}</span></a>' for (gid, lab), c in labs) + "</nav>") if len(labs) > 1 else ""
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Feed</title>
<style>
{_CSS}</style></head><body><main>
{_header("feed", "Feed", sub)}
{minimap}
{blocks or ('<p class="sub">Nothing in that window.</p>' if last else "")}
</main>
<script>
// lab filter: All shows everyone, a lab hides the rest (the hash remembers it)
const links = [...document.querySelectorAll("nav a")], secs = [...document.querySelectorAll(".ff li")];
const show = id => {{
  const has = s => s.dataset.lab.split(" ").includes(id);
  if (!secs.some(has)) id = "all";
  secs.forEach(s => s.classList.toggle("off", id !== "all" && !has(s)));
  links.forEach(a => a.classList.toggle("on", a.hash === "#" + id));
}};
links.forEach(a => a.addEventListener("click", ev => {{ ev.preventDefault(); history.replaceState(null, "", a.hash); show(a.hash.slice(1)); place(); }}));
const nav = document.querySelector("nav");
const narrow = matchMedia("(max-width:1000px)");
const place = () => {{ if (!nav) return; if (narrow.matches) {{ nav.style.top = ""; return; }} const cur = document.querySelector(".ff"); if (cur) nav.style.top = Math.max(112, cur.getBoundingClientRect().top - 4) + "px"; }};
addEventListener("scroll", place, {{passive: true}}); addEventListener("resize", place); addEventListener("load", place);
show(location.hash.slice(1)); place();
</script></body></html>
"""


def person_page(roster, today=None):
    """One shared page for every person: people/docs/person.html#<id> shows that profile and its scoped feed (whole log,
    newest first). Data sits inline as JSON (works from file://, no fetch); a little JS renders the one in the hash."""
    today = date.fromisoformat(today) if isinstance(today, str) else today or date.today()
    data = {}
    for pid, p, ev in roster:
        data[pid] = {"name": p.get("name", pid), "sub": " · ".join(x for x in [_lab(p), p.get("title") or p.get("role")] if x),
                     "about": p.get("about") or "", "focus": [_text(f) for f in p.get("focus") or []],
                     "notable": [_text(n) for n in p.get("notable") or []], "socials": _links(p),
                     "events": [{"at": x["at"], "ago": _ago(x["at"], today), "title": x["title"], "url": x["url"], "kind": x["kind"]}
                                for x in sorted(ev, key=lambda x: x["at"], reverse=True)]}
    blob = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Person</title>
<style>
{_CSS}</style></head><body><main>
{_header("", '<span id="name"></span>', '<span id="sub"></span>')}
<div class="b pf" id="body"></div>
</main>
<script id="data" type="application/json">{blob}</script>
<script>
const P = JSON.parse(document.getElementById("data").textContent);
const h = s => String(s).replace(/[&<>"']/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}})[c]);
const show = () => {{
  const id = decodeURIComponent(location.hash.slice(1)), p = P[id];
  const $ = x => document.getElementById(x);
  if (!p) {{ $("name").textContent = "Not in roster"; $("sub").textContent = id; $("body").innerHTML = ""; document.title = "Person"; return; }}
  document.title = p.name; $("name").textContent = p.name; $("sub").textContent = p.sub;
  const items = p.events.map(x => `<li><span class="d" title="${{h(x.at)}}">${{h(x.ago)}}</span><a class="it" href="${{h(x.url)}}">${{h(x.title)}}</a><span class="k">${{h(x.kind)}}</span></li>`).join("");
  $("body").innerHTML =
    (p.about ? `<p class="ab">${{h(p.about)}}</p>` : "") +
    (p.focus.length ? `<div class="tags">${{p.focus.map(f => `<span class="tag">${{h(f)}}</span>`).join("")}}</div>` : "") +
    (p.notable.length ? `<div class="lbl">Notable</div><ul class="nb">${{p.notable.map(n => `<li>${{h(n)}}</li>`).join("")}}</ul>` : "") +
    (p.socials.length ? `<p class="so">${{p.socials.map(([k, u]) => `<a href="${{h(u)}}">${{h(k)}}</a>`).join(" · ")}}</p>` : "") +
    `<div class="lbl">Feed · ${{p.events.length}}</div>` + (items ? `<ul class="new">${{items}}</ul>` : `<p class="sub">Nothing fetched yet.</p>`);
}};
addEventListener("hashchange", show); show();
</script></body></html>
"""

"""Render the roster as one quiet HTML page (out/roster.html).

Static file, no JS, no server, no network. People data never leaves the machine.
Built for a glance, nothing to open or toggle: this week's items first, then people by lab
(click a name: why they matter + their socials; right edge = last heard from), others folded at the bottom.
"""
import re
from datetime import date
from html import escape as e

LAB = {"Google DeepMind": "DeepMind"}


def _text(x):  # yaml turns "a: b" list items into dicts; show them as written
    return ", ".join(f"{k}: {v}" for k, v in x.items()) if isinstance(x, dict) else str(x)


def _lab(p):
    lab = p.get("lab") or "?"
    ex = lab.startswith("ex-")
    base = lab[3:] if ex else lab
    return ("ex-" if ex else "") + LAB.get(base, base)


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
    """Their online presence only (never the evidence url discover found them by)."""
    out = []
    if p.get("x"):
        out.append(("X", f'https://x.com/{p["x"]}'))
    if p.get("gh"):
        out.append(("GitHub", f'https://github.com/{p["gh"]}'))
    if p.get("blog"):
        out.append(("Blog", _site(p["blog"])))
    if p.get("yt"):
        out.append(("YouTube", f'https://www.youtube.com/channel/{p["yt"]}'))
    return " · ".join(f'<a href="{e(u)}">{k}</a>' for k, u in out)


def _person(pid, p, ev, today):
    lab = p.get("lab") or ""
    title = p.get("title") or p.get("role") or ""
    if lab.startswith("ex-") and title.lower().startswith("former "):
        title = title[7:]
    sub = " · ".join(x for x in [_lab(p) if lab.startswith("ex-") else "", title] if x)
    last = f'<span class="t">{_ago(ev[0]["at"], today)}</span>' if ev else ""
    notable = "".join(f"<li>{e(_text(n))}</li>" for n in p.get("notable") or [])
    socials = _socials(p)
    body = (f'<p>{e(p["about"])}</p>' if p.get("about") else "") + \
           (f'<ul class="nb">{notable}</ul>' if notable else "") + \
           (f'<p class="so">{socials}</p>' if socials else "")
    head = f'<div class="r"><span class="n">{e(p.get("name", pid))}</span>{last}</div><div class="s">{e(sub)}</div>'
    return f'<li><details><summary>{head}</summary><div class="b">{body}</div></details></li>' if body else f'<li><div class="row">{head}</div></li>'


def page(roster, candidates, rejected, today=None):
    """roster: [(id, profile, events)], candidates/rejected: [(id, profile)] → html str."""
    today = date.fromisoformat(today) if isinstance(today, str) else today or date.today()
    people = [(pid, p, sorted(ev, key=lambda x: x["at"], reverse=True)) for pid, p, ev in roster]

    # this week: a flat list of items, newest first
    items = sorted(((x, pid, p) for pid, p, ev in people for x in ev
                    if (today - date.fromisoformat(x["at"][:10])).days <= 7), key=lambda t: t[0]["at"], reverse=True)
    new = "".join(f'<li><span class="d">{_ago(x["at"], today)}</span><a class="it" href="{e(x["url"])}">{e(x["title"])}</a>'
                  f'<span class="who">{e(p.get("name", pid))}</span></li>' for x, pid, p in items)

    # everyone, grouped by their most recent lab: where they are now, else the lab they left (row says ex-<lab>)
    groups = {}
    for pid, p, ev in people:
        base = (p.get("lab") or "?").removeprefix("ex-")
        groups.setdefault(LAB.get(base, base), []).append((pid, p, ev))
    blocks, nav = "", []
    for lab, ps in sorted(groups.items(), key=lambda g: (-len(g[1]), g[0])):
        gid = re.sub(r"[^a-z0-9]+", "-", lab.lower())
        ps.sort(key=lambda r: r[1].get("name", ""))
        ps.sort(key=lambda r: r[2][0]["at"] if r[2] else "", reverse=True)
        blocks += f'<h2 id="{gid}">{e(lab)} <span class="c">{len(ps)}</span></h2><ul class="ps">{"".join(_person(*r, today) for r in ps)}</ul>'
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
:root{{--bg:#fdfdfc;--ink:#1a1a1a;--mute:#8a8a85;--faint:#c9c9c4;--hover:#f3f3f1}}
@media(prefers-color-scheme:dark){{:root{{--bg:#141414;--ink:#ececea;--mute:#8d8d88;--faint:#4a4a47;--hover:#1e1e1e}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 -apple-system,BlinkMacSystemFont,"Inter",system-ui,sans-serif;-webkit-font-smoothing:antialiased}}
main{{max-width:620px;margin:0 auto;padding:72px 24px 120px}}
h1{{font-size:22px;font-weight:600;margin:0;letter-spacing:-.01em}}
.sub{{color:var(--mute);margin:4px 0 0}}
h2{{font-size:13px;font-weight:500;color:var(--mute);margin:48px 0 10px}}h2 .c{{color:var(--faint);margin-left:4px}}
a{{color:inherit;text-decoration:none}}a:hover{{text-decoration:underline;text-underline-offset:3px}}
ul{{list-style:none;margin:0;padding:0}}
.new li{{display:flex;gap:14px;align-items:baseline;margin:8px 0}}
.d,.t{{color:var(--mute);font-size:14px;font-variant-numeric:tabular-nums}}.new .d{{flex:0 0 40px}}
.it{{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}
.who{{color:var(--mute);font-size:14px;white-space:nowrap}}
.ps li{{margin:0 0 4px}}
.ps summary,.ps .row{{list-style:none;padding:7px 10px;margin:0 -10px;border-radius:8px}}.ps summary{{cursor:pointer}}
.ps summary::-webkit-details-marker{{display:none}}.ps summary:hover{{background:var(--hover)}}
.ps details[open] summary .s{{white-space:normal}}
.b{{padding:2px 0 16px;font-size:15px}}.b p{{margin:6px 0}}
.nb{{margin:8px 0;padding-left:0}}.nb li{{color:var(--mute);font-size:14px;margin:3px 0;padding-left:14px;position:relative}}
.nb li::before{{content:"–";position:absolute;left:0}}
.so{{font-size:14px}}.so a{{border-bottom:1px solid var(--faint)}}.so a:hover{{text-decoration:none;border-color:var(--ink)}}.r{{display:flex;justify-content:space-between;gap:12px;align-items:baseline}}
.s{{color:var(--mute);font-size:14px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}}

.l{{color:var(--mute)}}
footer{{margin-top:56px;color:var(--mute);font-size:14px;border-top:1px solid var(--hover);padding-top:20px}}
footer summary{{cursor:pointer;list-style:none}}footer summary::-webkit-details-marker{{display:none}}
footer summary:hover{{color:var(--ink)}}
footer ul{{margin-top:14px}}footer li{{margin:0 0 12px}}footer li .n{{color:var(--ink)}}
nav{{position:fixed;top:72px;left:calc(50% - 310px - 190px);width:150px;display:flex;flex-direction:column;gap:2px;font-size:14px}}
nav a{{display:flex;justify-content:space-between;padding:4px 10px;border-radius:6px;color:var(--mute)}}
nav a:hover{{text-decoration:none;color:var(--ink);background:var(--hover)}}
nav a.ex{{padding-left:22px;font-size:13px}}nav a.o{{margin-top:10px}}
nav a.on{{color:var(--ink);background:var(--hover)}}nav .c{{color:var(--faint);font-variant-numeric:tabular-nums}}
@media(max-width:1000px){{nav{{display:none}}}}
html{{scroll-behavior:smooth}}h2,footer{{scroll-margin-top:24px}}
</style></head><body>{minimap}<main>
<h1>Roster</h1>
<p class="sub">{len(people)} people · {len(items)} new this week</p>
<h2 id="week">This week</h2>
{f'<ul class="new">{new}</ul>' if new else '<p class="sub">Nothing new.</p>'}
{blocks}
<footer id="others">
{f'<details><summary>Others · {len(candidates) + len(rejected)}{f" · {len(candidates)} waiting" if candidates else ""} ›</summary><ul>{others}</ul></details>' if others else ""}
</footer>
</main>
<script>
// highlight the section in view; clicking Others also unfolds it
const links = [...document.querySelectorAll("nav a")];
const on = id => links.forEach(a => a.classList.toggle("on", a.hash === "#" + id));
const heads = [...document.querySelectorAll("h2[id]:not(#week), footer[id]")];
const nav = document.querySelector("nav"), first = heads[0];
const place = () => {{ nav.style.top = Math.max(24, first.getBoundingClientRect().top - 4) + "px"; }};
addEventListener("scroll", place, {{passive: true}}); addEventListener("resize", place); place();
let pinned = 0;  // after a click, keep the clicked section lit while smooth-scroll settles (short sections can't reach the top)
links.forEach(a => a.addEventListener("click", () => {{ pinned = Date.now(); on(a.hash.slice(1)); }}));
const spy = () => {{ if (Date.now() - pinned < 1200) return; let cur = heads[0]; for (const h of heads) if (h.getBoundingClientRect().top <= 120) cur = h; on(cur.id); }};
addEventListener("scroll", spy, {{passive: true}}); spy();
document.querySelector('nav a[href="#others"]')?.addEventListener("click", () => document.querySelector("footer details").open = true);
</script></body></html>
"""

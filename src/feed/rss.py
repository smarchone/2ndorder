"""Shared RSS/Atom reader. Stdlib only. Handles RSS 2.0 and Atom (YouTube, Jekyll)."""
import gzip
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime

NS = {
    "a": "http://www.w3.org/2005/Atom",
    "media": "http://search.yahoo.com/mrss/",
    "dc": "http://purl.org/dc/elements/1.1/",
}
UA = "Mozilla/5.0 (2ndorder feed reader)"
_cache = {}


def _date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        try:
            d = parsedate_to_datetime(s)
        except (TypeError, ValueError):
            return None
    return d if d.tzinfo else d.replace(tzinfo=timezone.utc)


def _text(el, path):
    x = el.find(path, NS)
    return (x.text or "").strip() if x is not None else ""


def _authors(e):
    """[{name, title}] from Atom <author><name>, RSS <author><name><title> (blog.google), or dc:creator."""
    out = []
    for a in [*e.findall("a:author", NS), *e.findall("author")]:
        name = _text(a, "a:name") or _text(a, "name")
        if name:
            out.append({"name": name, "title": _text(a, "title")})
    out += [{"name": c.text.strip(), "title": ""} for c in e.findall("dc:creator", NS) if c.text]
    return out


def entries(url):
    """Return [{title, url, at (datetime), text, authors}] for a feed url. Cached per run."""
    if url in _cache:
        return _cache[url]
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as r:
        body = r.read()
    if body[:2] == b"\x1f\x8b":  # some servers (deepmind.google) gzip without saying so
        body = gzip.decompress(body)
    root = ET.fromstring(body)
    out = []
    if root.tag.endswith("feed"):  # Atom
        for e in root.findall("a:entry", NS):
            link = e.find("a:link[@rel='alternate']", NS)
            if link is None:  # Element truthiness is about children, so no `or`
                link = e.find("a:link", NS)
            out.append({
                "title": _text(e, "a:title"),
                "url": link.get("href") if link is not None else "",
                "at": _date(_text(e, "a:published") or _text(e, "a:updated")),
                "text": _text(e, "media:group/media:description") or _text(e, "a:summary"),
                "authors": _authors(e),
            })
    else:  # RSS 2.0
        for e in root.iter("item"):
            out.append({
                "title": _text(e, "title"),
                "url": _text(e, "link"),
                "at": _date(_text(e, "pubDate")),
                "text": _text(e, "description"),
                "authors": _authors(e),
            })
    _cache[url] = out
    return out


_warned = set()


def recent(url, days):
    """Entries newer than `days`. A broken feed warns once per run and yields nothing,
    so one bad feed never blocks the others."""
    try:
        es = entries(url)
    except Exception as ex:
        if url not in _warned:
            _warned.add(url)
            print(f"  ! feed {url}: {ex}", file=sys.stderr)
        es = _cache[url] = []
    now = datetime.now(timezone.utc)
    return [e for e in es if e["at"] and (now - e["at"]).days < days]

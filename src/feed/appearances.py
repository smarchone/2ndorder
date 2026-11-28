"""Appearances on what we watch: podcasts, talk/conference channels, lab blogs.

watch.yaml lists the shows once; every episode whose title or description names
the person (name or alias), or lists them as an author, becomes an event. One feed call serves the whole roster.
Shows the person hosts go in their profile as `hosts: [<feed url>]`: every episode counts.
"""
import re

from . import rss

WATCH = []  # filled by the cli from watch.yaml: [{name, kind, feed}]


def _names(person):
    return [person["name"], *person.get("aliases", [])]


def _mentions(person, e):
    hay = "\n".join([e["title"], e["text"], *(a["name"] for a in e["authors"])])
    return any(re.search(rf"\b{re.escape(n)}\b", hay, re.I) for n in _names(person))


def fetch(person, days):
    out = []
    for show in WATCH:
        for e in rss.recent(show["feed"], days):
            if _mentions(person, e):
                out.append({"kind": show.get("kind", "podcast"), "title": f'{show["name"]}: {e["title"]}',
                            "url": e["url"], "at": e["at"], "via": show["name"]})
    for feed in person.get("hosts", []):
        for e in rss.recent(feed, days):
            out.append({"kind": "podcast", "title": e["title"], "url": e["url"], "at": e["at"], "via": "host"})
    return out

"""Posts from the person's blog(s). profile: blog: <feed url> or [<feed url>, ...]"""
from . import rss

KIND = "post"


def fetch(person, days):
    feeds = person.get("blog") or []
    if isinstance(feeds, str):
        feeds = [feeds]
    return [
        {"kind": KIND, "title": e["title"], "url": e["url"], "at": e["at"], "via": "blog"}
        for f in feeds
        for e in rss.recent(f, days)
    ]

"""Videos from the person's own YouTube channel. profile: yt: <channel id, UC...>"""
from . import rss

KIND = "video"


def fetch(person, days):
    ch = person.get("yt")
    if not ch:
        return []
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={ch}"
    return [
        {"kind": KIND, "title": e["title"], "url": e["url"], "at": e["at"], "via": "youtube"}
        for e in rss.recent(url, days)
    ]

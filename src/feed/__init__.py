"""Fetchers: fetch(profile, days) -> [event]. Exact, script-based (RSS).
Tweets are not here: the `tweets` skill appends them via `2ndorder.py add`."""
from . import appearances, blog, youtube

FETCHERS = [youtube, blog, appearances]

"""Candidates from what we watch (watch.yaml).

- shows (podcasts, talk channels): guest names from episode titles. The title or
  description must mention a pilot lab, otherwise every founder and COO on the
  show would become a candidate.
- lab blogs (`lab:` set): post authors from the feed's byline. The lab comes from the
  feed and the job title from the byline. Non-technical executives are skipped (COO, CFO,
  comms...); technical ones (CEO, CTO, Chief Scientist) pass and the profile step judges them.
"""
import re

from src.feed import rss

from . import names

WATCH = []  # filled by the cli from watch.yaml
EXEC = re.compile(r"\b(COO|CFO|CMO|CRO|General Counsel|Chief (Operating|Financial|Marketing|Legal|People|Communications|Business|Commercial|Revenue|Policy) Officer)\b", re.I)
NOT_PERSON = re.compile(r"\b(Team|Staff|Editors?|Newsroom|Blog)\b", re.I)  # "Blog Team", "The Keyword Team"


def discover(days):
    out = []
    for w in WATCH:
        for e in rss.recent(w["feed"], days):
            if w.get("lab"):
                for a in e["authors"]:
                    if EXEC.search(a["title"]) or NOT_PERSON.search(a["name"]) or not names.NAME.fullmatch(a["name"]):
                        continue
                    if w.get("author_title") and w["author_title"].lower() not in a["title"].lower():
                        continue
                    out.append({"name": a["name"], "lab": w["lab"], "title": a["title"] or None,
                                "found_via": f'author: {w["name"]}', "evidence_url": e["url"], "evidence": e["title"]})
                continue
            lab = names.lab(f'{e["title"]}\n{e["text"]}')
            if not lab:
                continue
            for n in names.names(e["title"]):
                out.append({"name": n, "lab": lab, "found_via": f'guest: {w["name"]}',
                            "evidence_url": e["url"], "evidence": e["title"]})
    return out

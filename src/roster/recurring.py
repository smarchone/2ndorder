"""Names that show up in 2+ events already in the roster's logs, e.g. co-guests next to roster people."""
import json
from collections import defaultdict
from pathlib import Path

from . import names

PEOPLE = Path(__file__).parents[2] / "people"
MIN_HITS = 2


def discover(days):
    hits = defaultdict(list)
    for f in PEOPLE.glob("[!_]*/*/events.jsonl"):
        for line in f.read_text().splitlines():
            e = json.loads(line)
            for n in names.names(e["title"]):
                hits[n].append(e)
    return [
        {"name": n, "lab": names.lab(" ".join(e["title"] for e in es)), "found_via": "recurring in events",
         "evidence_url": es[0]["url"], "evidence": f"{len(es)} events, e.g. {es[0]['title']}"}
        for n, es in hits.items() if len(es) >= MIN_HITS
    ]

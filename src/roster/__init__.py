"""Roster sources: discover(days) -> [candidate {name, lab, found_via, evidence_url, evidence}].
Mechanical sources only. Web search and LinkedIn need judgment or a browser, so they live in
the /discover skill, which runs `2ndorder.py discover` first."""
from . import guests, recurring

SOURCES = {"guests": guests, "recurring": recurring}

#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml"]
# ///
"""2ndorder: discover → approve → fetch → feed.

  ./2ndorder.py discover [--days 90]       run roster scripts → unprofiled candidates
  ./2ndorder.py candidates                 list people waiting for approval
  ./2ndorder.py admit                      apply config.yaml: auto-admit confident candidates
  ./2ndorder.py approve <id> [<id> ...]    move profiled candidates into the roster
  ./2ndorder.py reject <id> [--why ...]    candidate or roster person → people/_rejected/ (never back)
  ./2ndorder.py fetch [--days 7] [--only id]   run fetchers, append new events
  ./2ndorder.py add <id> '<event json>'    append one event (used by skills, e.g. tweets)
  ./2ndorder.py feed [--days 7] [--new]    render out/feed-<date>.md
  ./2ndorder.py roster [--open]            render out/roster.html (local page: roster, candidates, rejected)

The /discover skill runs `discover`, adds websearch + linkedin, and profiles candidates.
profile and tweets are skills too (.agents/skills/, any agent; see AGENTS.md).
"""
import argparse
import json
import re
import shutil
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

import yaml

from src import roster as roster_sources
from src.feed import FETCHERS, appearances
from src.roster import guests
from src import view

ROOT = Path(__file__).parent
PEOPLE = ROOT / "people"
CANDS = PEOPLE / "_candidates"
REJECTED = PEOPLE / "_rejected"  # kept so discover never proposes them again
CONFIG = ROOT / "config.yaml"
IDENTITY = {"low": 0, "medium": 1, "high": 2}


def config():
    c = yaml.safe_load(CONFIG.read_text()) if CONFIG.exists() else {}
    auto = c.get("auto") or {}
    return {"approval": c.get("approval", "auto"),
            "min_presence": auto.get("min_presence", 6), "min_identity": auto.get("min_identity", "high")}
OUT = ROOT / "out"
LAST = OUT / ".last-feed"
ICON = {"video": "🎥", "post": "✍️", "podcast": "🎙", "talk": "🎤", "tweet": "🐦", "paper": "📄", "mention": "📰"}


def now():
    return datetime.now(timezone.utc).replace(microsecond=0)


def roster():
    for d in sorted(PEOPLE.iterdir()):
        if d.is_dir() and not d.name.startswith("_") and (d / "profile.yaml").exists():
            yield d.name, d, yaml.safe_load((d / "profile.yaml").read_text())


def log(d):
    f = d / "events.jsonl"
    return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []


def append(d, events):
    """Append events not yet in the log (by url). Same url from a new source → recorded in via."""
    old = log(d)
    by_url = {e["url"]: e for e in old}
    new, touched = [], False
    for e in events:
        at = e["at"].date().isoformat() if isinstance(e["at"], datetime) else str(e["at"])[:10]
        via = e["via"] if isinstance(e["via"], list) else [e["via"]]
        if e["url"] in by_url:
            known = by_url[e["url"]]
            extra = [v for v in via if v not in known["via"]]
            if extra:
                known["via"] += extra
                touched = True
            continue
        rec = {"kind": e["kind"], "title": e["title"], "url": e["url"], "at": at, "via": via, "seen": now().isoformat()}
        by_url[e["url"]] = rec
        new.append(rec)
    f = d / "events.jsonl"
    if touched:  # rewrite only to merge via lists; otherwise append
        f.write_text("".join(json.dumps(r) + "\n" for r in [*old, *new]))
    elif new:
        with f.open("a") as fh:
            fh.writelines(json.dumps(r) + "\n" for r in new)
    return new


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def known_names():
    seen = set()
    for d in [*PEOPLE.glob("[!_]*/profile.yaml"), *CANDS.glob("*/profile.yaml"), *REJECTED.glob("*/profile.yaml")]:
        p = yaml.safe_load(d.read_text()) or {}
        seen |= {n.lower() for n in [p.get("name", ""), *p.get("aliases", [])]}
        seen.add(d.parent.name)
    return seen


def cmd_discover(a):
    guests.WATCH = yaml.safe_load((ROOT / "watch.yaml").read_text()) or []
    CANDS.mkdir(parents=True, exist_ok=True)
    seen, added = known_names(), 0
    for name, src in roster_sources.SOURCES.items():
        if a.source and name not in a.source:
            continue
        try:
            cands = src.discover(a.days)
        except Exception as ex:
            print(f"  ! {name}: {ex}", file=sys.stderr)
            continue
        for c in cands:
            pid = slug(c["name"])
            if pid in seen or c["name"].lower() in seen:
                continue
            seen |= {pid, c["name"].lower()}
            (CANDS / pid).mkdir()
            prof = {"name": c["name"], "lab": c.get("lab"), **({"title": c["title"]} if c.get("title") else {}), "found_via": c["found_via"],
                    "evidence_url": c["evidence_url"], "presence": {"score": None, "evidence": [c["evidence"]]}}
            (CANDS / pid / "profile.yaml").write_text(yaml.safe_dump(prof, sort_keys=False, allow_unicode=True))
            print(f'+ {pid:24} {c.get("lab") or "?":16} {c["found_via"]}')
            added += 1
    print(f"{added} new candidates (unprofiled: run /profile or /discover to score them)")


def cmd_candidates(a):
    CANDS.mkdir(parents=True, exist_ok=True)
    rows = [(d.name, yaml.safe_load((d / "profile.yaml").read_text()))
            for d in sorted(CANDS.iterdir()) if (d / "profile.yaml").exists()]
    if not rows:
        print("no candidates. run the discover skill.")
    for pid, p in rows:
        pr = p.get("presence", {})
        score = pr.get("score")
        print(f'{pid:24} {p.get("lab") or "?":18} {"score " + str(score) if score is not None else "unprofiled"}  {"; ".join(pr.get("evidence", []))[:70]}')


def cmd_approve(a):
    for pid in a.ids:
        src, dst = CANDS / pid, PEOPLE / pid
        if not src.exists():
            sys.exit(f"no candidate {pid}")
        if dst.exists():
            sys.exit(f"{pid} already in roster")
        score = (yaml.safe_load((src / "profile.yaml").read_text()).get("presence") or {}).get("score")
        if score is None and not a.force:  # presence gate: no roster entry without a presence check
            sys.exit(f"{pid} is unprofiled; run /profile {pid} first (or --force)")
        shutil.move(src, dst)
        print(f"approved {pid}")


def cmd_admit(a):
    """Apply config.yaml. Deterministic: the only place auto-admission happens."""
    c = config()
    if c["approval"] != "auto":
        print("approval: manual, nothing auto-admitted. run /approve.")
        return
    CANDS.mkdir(parents=True, exist_ok=True)
    admitted, waiting = [], []
    for d in sorted(CANDS.iterdir()):
        if not (d / "profile.yaml").exists():
            continue
        p = yaml.safe_load((d / "profile.yaml").read_text())
        score = (p.get("presence") or {}).get("score")
        ident = (p.get("identity") or {}).get("confidence", "low")
        if score is None:
            waiting.append((d.name, "unprofiled"))
        elif score < c["min_presence"]:
            waiting.append((d.name, f"presence {score} < {c['min_presence']}"))
        elif IDENTITY.get(ident, 0) < IDENTITY[c["min_identity"]]:
            waiting.append((d.name, f"identity {ident}"))
        elif not a.dry_run:
            shutil.move(d, PEOPLE / d.name)
            admitted.append(d.name)
        else:
            admitted.append(d.name)
    for pid in admitted:
        print(f"+ {pid}")
    for pid, why in waiting:
        print(f"? {pid:24} {why}")
    print(f"{len(admitted)} {'would be ' if a.dry_run else ''}added · {len(waiting)} need review")


def cmd_reject(a):
    REJECTED.mkdir(parents=True, exist_ok=True)
    for pid in a.ids:
        src = CANDS / pid if (CANDS / pid).exists() else PEOPLE / pid  # candidate, or remove from roster
        if pid.startswith("_") or not (src / "profile.yaml").exists():
            sys.exit(f"no candidate or roster person {pid}")
        prof = yaml.safe_load((src / "profile.yaml").read_text())
        prof["rejected"] = {"on": date.today().isoformat(), **({"why": a.why} if a.why else {})}
        (src / "profile.yaml").write_text(yaml.safe_dump(prof, sort_keys=False, allow_unicode=True))
        shutil.move(src, REJECTED / pid)
        print(f"rejected {pid}")


def cmd_fetch(a):
    appearances.WATCH = yaml.safe_load((ROOT / "watch.yaml").read_text()) or []
    total = 0
    for pid, d, p in roster():
        if a.only and pid not in a.only:
            continue
        events = []
        for f in FETCHERS:
            try:
                events += f.fetch(p, a.days)
            except Exception as ex:  # one broken feed must not stop the run
                print(f"  ! {pid} {f.__name__.split('.')[-1]}: {ex}", file=sys.stderr)
        new = append(d, events)
        total += len(new)
        print(f"{pid:24} {len(new)} new")
    print(f"{total} new events")


def cmd_add(a):
    d = PEOPLE / a.id
    if not d.exists():
        sys.exit(f"{a.id} not in roster")
    e = json.loads(a.event)
    missing = {"kind", "title", "url", "at", "via"} - e.keys()
    if missing:
        sys.exit(f"event missing {sorted(missing)}")
    print("added" if append(d, [e]) else "already known")


def cmd_feed(a):
    since = (date.today() - timedelta(days=a.days)).isoformat()
    last = LAST.read_text().strip() if LAST.exists() else ""
    lines = [f"# Feed · {since} → {date.today()}" + (f" · new since {last[:16]}" if a.new and last else ""), ""]
    count = 0
    for pid, d, p in roster():
        ev = [e for e in log(d) if e["at"] >= since and (not a.new or e["seen"] > last)]
        if not ev:
            continue
        ev.sort(key=lambda e: e["at"], reverse=True)
        head = " · ".join(x for x in [p["name"], p.get("lab"), p.get("title") or p.get("role")] if x)
        lines.append(f"## {head}")
        if p.get("about"):
            lines.append(f'_{p["about"]}_')
        for e in ev:
            via = ", ".join(e["via"])
            lines.append(f'- {ICON.get(e["kind"], "•")} {e["kind"]} · [{e["title"]}]({e["url"]}) ({e["at"][5:]}) via {via}')
        lines.append("")
        count += len(ev)
    if not count:
        lines.append("_nothing in this window._")
    OUT.mkdir(exist_ok=True)
    out = OUT / f"feed-{date.today()}.md"
    out.write_text("\n".join(lines) + "\n")
    LAST.write_text(now().isoformat())
    print("\n".join(lines))
    print(f"→ {out.relative_to(ROOT)}")


def cmd_roster(a):
    def folder(base):
        return [(d.name, yaml.safe_load((d / "profile.yaml").read_text()) or {})
                for d in sorted(base.glob("*")) if (d / "profile.yaml").exists()] if base.exists() else []
    OUT.mkdir(exist_ok=True)
    out = OUT / "roster.html"
    out.write_text(view.page([(pid, p, log(d)) for pid, d, p in roster()], folder(CANDS), folder(REJECTED)))
    print(f"→ {out.relative_to(ROOT)}")
    if a.open:
        import webbrowser
        webbrowser.open(out.resolve().as_uri())


def main():
    ap = argparse.ArgumentParser(prog="2ndorder")
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("discover"); s.add_argument("--days", type=int, default=90); s.add_argument("--source", nargs="*", choices=list(roster_sources.SOURCES)); s.set_defaults(fn=cmd_discover)
    sub.add_parser("candidates").set_defaults(fn=cmd_candidates)
    s = sub.add_parser("approve"); s.add_argument("ids", nargs="+"); s.add_argument("--force", action="store_true"); s.set_defaults(fn=cmd_approve)
    s = sub.add_parser("admit"); s.add_argument("--dry-run", action="store_true"); s.set_defaults(fn=cmd_admit)
    s = sub.add_parser("reject"); s.add_argument("ids", nargs="+"); s.add_argument("--why"); s.set_defaults(fn=cmd_reject)
    s = sub.add_parser("fetch"); s.add_argument("--days", type=int, default=7); s.add_argument("--only", nargs="*"); s.set_defaults(fn=cmd_fetch)
    s = sub.add_parser("add"); s.add_argument("id"); s.add_argument("event"); s.set_defaults(fn=cmd_add)
    s = sub.add_parser("feed"); s.add_argument("--days", type=int, default=7); s.add_argument("--new", action="store_true"); s.set_defaults(fn=cmd_feed)
    s = sub.add_parser("roster"); s.add_argument("--open", action="store_true"); s.set_defaults(fn=cmd_roster)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()

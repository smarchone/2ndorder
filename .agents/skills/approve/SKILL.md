---
name: approve
description: Review 2ndorder candidates that weren't auto-admitted (approve, reject or skip, one card each), or remove someone from the roster. Use when the user runs /approve [ids], /approve remove <id>, or asks to review candidates or drop a person.
---

# approve

Optional. With `approval: auto` (config.yaml), confident candidates already joined via `./2ndorder.py admit`; this reviews the rest. With `approval: manual`, it reviews everyone. Show what's needed to decide, ask, then act through the cli. Never move folders by hand, and never approve or reject without the operator's answer.

**Remove** (`/approve remove <id> [reason]`): show the person's card, confirm once, then `./2ndorder.py reject <id> --why "<reason>"`. They leave the roster and are never re-admitted. Their event log goes with them to `people/_rejected/`.

## 1. Load

Run `./2ndorder.py candidates`. If it's empty, say "no candidates, run /discover" and stop. If the operator gave ids, review only those.

## 2. Profile anything unprofiled

Candidates showing `unprofiled` can't be approved. Ask once: "N candidates are unprofiled. Profile them now?" If yes, follow the **profile** skill (`.agents/skills/profile/SKILL.md`) for each one. A candidate that scores below 5 or turns out not to be at a pilot lab gets rejected automatically (`./2ndorder.py reject <id> --why "<reason>"`), and you say so in the summary. If no, skip them for this round.

## 3. One card per candidate

Read `people/_candidates/<id>/profile.yaml` and show:

```
### Lauren Tan · OpenAI · Member of Technical Staff     presence 7 · identity high
Builds agent tooling at OpenAI; talks often about shipping agents.
focus: agents · evals · developer tools
notable: led <project> · <widely-read post>
- Latent Space guest, 2026-10: shipping agents
- talk at AI Engineer Summit
found via guest: Latent Space · https://latent.space/p/…
feeds: yt ✓ · blog ✓ · x @handle · gh handle
```

Flag what weakens the case: `identity: low`, no feeds (nothing for the fetchers to read, so their feed stays empty except for appearances), a lab that was only guessed.

## 4. Ask

Ask the operator, one question per candidate. If your agent has a multiple-choice prompt tool, use it (up to 4 candidates per prompt); otherwise print a numbered list and accept a reply like `1 approve, 2 reject: not at a lab, 3 skip`. Each question: "Lauren Tan (OpenAI, presence 7)?" with the options **Approve** · **Reject** · **Skip**. Put the strongest evidence line in the option description. Any free-text answer is treated as the rejection reason, or as a fix to apply first (e.g. "lab is Anthropic" → edit the profile, then approve).

## 5. Act

```sh
./2ndorder.py approve <id> ...
./2ndorder.py reject <id> --why "<reason, if given>"
```

Skipped candidates stay in `people/_candidates/`. Rejected ones go to `people/_rejected/`, and discover never proposes them again.

## 6. Summary

One line: `approved 3 · rejected 1 · skipped 1 · roster now 14`. If anyone approved has no feeds, add: "run /profile <id> to find feeds."

# PM · ui
> Surfaces, feel, user-facing wording.

## operator-three-commands
Operator surface is three skill commands: /discover → /approve → /feed. /approve shows one card per candidate (title, about, presence, evidence, feeds) and asks approve · reject · skip; unprofiled candidates are profiled first. /profile and /tweets are sub-steps; the cli is plumbing.
- why: approval is the only human step, so it gets the friendliest surface
- not: cli-only operation · editing yaml by hand to approve
- serves: pm/product#approve-before-roster · code: .claude/skills/** · OPERATOR.md · by: dev+agent · 2026-11-28

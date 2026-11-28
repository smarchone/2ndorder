# PM · ui
> Surfaces, feel, user-facing wording.

## operator-commands
Operator surface is two skill commands: /discover → /feed. /approve is optional: it reviews candidates that weren't auto-admitted (one card each: title, about, presence, evidence, feeds → approve · reject · skip) and removes roster people (`/approve remove <id>`). /profile and /tweets are sub-steps; the cli is plumbing. Docs sell discover → feed, not approval.
- why: with auto-admission the human step is the exception, not the loop
- not: cli-only operation · editing yaml by hand · three-step loop with mandatory approval (replaced 2026-11-28: approval is optional)
- serves: pm/product#roster-admission · code: .agents/skills/** · OPERATOR.md · by: dev+agent · 2026-11-28

# Morning Brief Workflow — Narrative

This file intentionally stays thin. Full specs live in one place each so they
don't drift out of sync:

- **Scenario / example request / skill chain:** `COOKBOOK.md` → Workflow 1
- **Full command spec** (inputs, ask-if-missing, output contract, risk, standard log, cadence): `.thclaws/commands/morning-brief.md`
- **Skill definition** (with completeness-check loop): `.thclaws/skills/morning-brief/SKILL.md`
- **Runs on:** orchestrator directly (Medium risk due to private-source reading; draft + owner review, no subagent delegation)
- **Short syntax:** `/morning-brief YYYY-MM-DD HH:MM`; command/skill auto-discover approved sources and expose the resolution record
- **Recommended cadence:** daily — see README "Recurring Automation"

Edit the canonical files above, not this one.

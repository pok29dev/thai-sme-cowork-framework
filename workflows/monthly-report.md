# Monthly Executive Report Workflow — Narrative

This file intentionally stays thin. Full specs live in one place each so they
don't drift out of sync:

- **Scenario / example request / skill chain:** `COOKBOOK.md` → Workflow 8
- **Full command spec** (inputs, output contract, risk, standard log, cadence): `.thclaws/commands/monthly-report.md`
- **Skill definition** (with cross-check step between finance/marketing data): `.thclaws/skills/monthly-report/SKILL.md`
- **Delegated subagents:** `finance-operator` + `marketing-operator` (orchestrator merges both)
- **Recommended cadence:** monthly, after `/close-month` — see README "Recurring Automation"

Edit the canonical files above, not this one.

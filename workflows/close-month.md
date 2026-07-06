# Month-End Close Workflow — Narrative

This file intentionally stays thin. Full specs live in one place each so they
don't drift out of sync:

- **Scenario / example request:** `COOKBOOK.md` → Workflow 5
- **Full chain spec, including the reconciliation checkpoint gate:** `.thclaws/commands/close-month.md`
- **Skills used:** `bank-reconciliation`, `expense-report`, `supplier-summary`, `monthly-report` (all in `.thclaws/skills/`)
- **Subagents:** `finance-operator` (chain owner), `marketing-operator` (monthly-report step)
- **Checkpoint thresholds:** `.thclaws/settings.json` → `close_month`

Edit the canonical files above, not this one.

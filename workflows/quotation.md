# Quotation Workflow — Narrative

This file intentionally stays thin. Full specs live in one place each so they
don't drift out of sync:

- **Scenario / example request / skill chain:** `COOKBOOK.md` → Workflow 3
- **Full command spec** (inputs, form questions, output contract, risk, standard log): `.thclaws/commands/quotation.md`
- **Skill definition** (with arithmetic-verification loop): `.thclaws/skills/quotation-generator/SKILL.md`
- **Delegated subagent:** `finance-operator`
- **Sending requires:** an `approval-gate` ledger record — see `.thclaws/hooks/approval-gate.md`

Edit the canonical files above, not this one.

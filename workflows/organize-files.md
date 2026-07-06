# Content-Aware File Organizer Workflow — Narrative

This file intentionally stays thin. Full specs live in one place each so they
don't drift out of sync:

- **Scenario / example request / skill chain:** `COOKBOOK.md` → Workflow 7
- **Full command spec** (inputs, output contract, risk, standard log): `.thclaws/commands/organize-files.md`
- **Skill definition** (with Plan→Approve→Execute→Log loop): `.thclaws/skills/organize-files/SKILL.md`
- **Delegated subagent:** `ops-file-manager`
- **Execution requires:** an `approval-gate` ledger record — see `.thclaws/hooks/approval-gate.md`

Edit the canonical files above, not this one.

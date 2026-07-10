# Content-Aware File Organizer Workflow — Narrative

This file intentionally stays thin. Full specs live in one place each so they
don't drift out of sync:

- **Scenario / example request / skill chain:** `COOKBOOK.md` → Workflow 7
- **Full command spec** (inputs, output contract, risk, standard log): `.thclaws/commands/organize-files.md`
- **Skill definition** (with Plan→Approve→Pre-check→Execute→Post-check→Log loop): `.thclaws/skills/organize-files/SKILL.md`
- **Delegated subagent:** `ops-file-manager` (verified by `qa-reviewer`)
- **Execution requires:** owner-granted approval via `approve.py` — see `.thclaws/hooks/approval-gate.md`
- **Verification:** `plan.json` + `verify_file_plan.py --pre` / `--post` — see `.thclaws/hooks/scripts/verify_file_plan.py`

Edit the canonical files above, not this one.

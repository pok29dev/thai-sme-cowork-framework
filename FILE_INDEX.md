# File Index

## Core

- `README.md` — overview and quick start
- `AGENTS.md` — main orchestrator rules
- `BUSINESS_CONTEXT.md` — editable business context สำหรับข้อมูลบริษัท/ธุรกิจ
- `GOVERNANCE.md` — approval, risk, data, file operation rules
- `COOKBOOK.md` — practical workflow cookbook
- `SETUP-GUIDE.md` — how-to-setup guide: เตรียมข้อมูล + ขั้นตอนเริ่มใช้งานระบบครั้งแรก (คู่กับ `/setup-business`)
- `WORKSPACE-SETUP.md` — recommended SME workspace structure
- `package-manifest.json` — machine-readable package metadata
- `CHANGELOG.md` — version history (human-readable; sync กับ `changelog` ใน manifest)

## thClaws (canonical — edit here, not the root-level duplicates)

- `.thclaws/agents/` — real subagents (`name`/`description`/`tools` frontmatter + operating loop): `sme-owner-orchestrator`, `customer-success-operator`, `finance-operator`, `marketing-operator`, `ops-file-manager`, `qa-reviewer` (independent Layer-B verifier)
- `.thclaws/commands/` — slash command specs, single source of truth (includes `/setup-business`, `/review-logs`)
- `.thclaws/skills/` — reusable skill folders with `SKILL.md`, each with a verify/exception-resolution loop where relevant (includes `setup-business`, `review-logs`)
- `.thclaws/kms/` — filled-in business knowledge (real data, created by `/setup-business`; `index.md` lists expected files)
- `.thclaws/templates/` — blank KMS templates (`business-context`, `finance-rules`, `pricing-policy`, `tone-of-voice`, `customer`) — source material for `/setup-business`; never fill these in directly
- `.thclaws/hooks/` — approval gate (real `PreToolUse` enforcement v2), Thai quality review (bounded revise loop), and `subagent-return-contract.md` (Layer-A return schema)
  - `.thclaws/hooks/scripts/approval_gate.py` — enforcement hook: default-deny Bash, MCP coverage, owner-only ledger
  - `.thclaws/hooks/scripts/approve.py` — owner-run approval CLI (TTL, single-use, revoke) — agent hard-blocked from running it
  - `.thclaws/hooks/scripts/validate_return.py` — Layer-A contract validator for subagent returns
  - `.thclaws/hooks/scripts/verify_file_plan.py` — pre/post verifier for bulk file operations (`plan.json`)
  - `.thclaws/hooks/scripts/pii_scan.py` — Thai PII scanner for external-facing drafts
- `.thclaws/approvals/` — owner-only approval ledger (`approvals.json`) — agent ห้ามเขียนเด็ดขาด (hook hard-block)
- `.thclaws/evals/` — golden fixtures + `run_evals.py` (deterministic runner) + agent-in-the-loop eval criteria
- `.thclaws/settings.json` — settings, hook wiring, approval ledger path + TTL, verification config, close-month checkpoint thresholds
- `.thclaws/mcp.json` — connector policy placeholder

## Workflows (thin narrative pointers — full specs live in `.thclaws/commands/`)

- `workflows/morning-brief.md`
- `workflows/client-brief.md`
- `workflows/quotation.md`
- `workflows/expense-report.md`
- `workflows/close-month.md` (includes reconciliation checkpoint reference)
- `workflows/competitor-scan.md`
- `workflows/monthly-report.md`
- `workflows/organize-files.md`

## Templates

- `templates/morning-brief-template.md`
- `templates/client-brief-template.md`
- `templates/quotation-template.md`
- `templates/expense-report-schema.csv`
- `templates/bank-reconciliation-schema.csv`
- `templates/supplier-summary-schema.csv`
- `templates/monthly-report-template.md`
- `templates/competitor-report-template.md`
- `templates/file-operation-plan-template.md`

## Examples

- `examples/use-cases.md`
- `examples/example-requests.md`
- `examples/sample-data-structure.md`
- `examples/sample-workspace/` — demo workspace ของธุรกิจสมมติ (VVC) ที่ setup เสร็จแล้ว ใช้อ้างอิง format / test data เท่านั้น (ย้ายมาจาก `workspace/` เดิม — ลบได้เมื่อใช้งานจริง)

## Scripts

- `scripts/validate_package.py`

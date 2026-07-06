# Changelog

All notable changes to `thai-sme-owner-cowork-framework`.

## 1.2.0 — 2026-07-06

### Added
- `/setup-business` command + `setup-business` skill — first-run onboarding: สัมภาษณ์ owner 5 phase (บริษัท → การเงิน → ราคา → โทนภาษา → ลูกค้าหลัก), pre-fill จากเอกสารใน `08-Inbox/` ได้, สร้างไฟล์ KMS จริง, verify field วิกฤต, และออก setup-readiness report
- `SETUP-GUIDE.md` — คู่มือ how-to-setup สำหรับคน: ข้อมูลที่ต้องเตรียม, 4 ขั้นตอนเริ่มใช้งาน, ลำดับทดลอง workflow ตาม risk, go-live checklist และ FAQ
- `examples/sample-workspace/README.md` — ระบุชัดว่า demo data ห้ามใช้เป็น workspace จริง

### Changed
- ย้าย KMS template ทั้งหมด (`business-context`, `finance-rules`, `pricing-policy`, `tone-of-voice`, `customer`) จาก `.thclaws/kms/` → `.thclaws/templates/` — `kms/` เก็บเฉพาะไฟล์ที่กรอกข้อมูลจริงแล้ว (`kms/index.md` เขียนใหม่เพื่ออธิบาย)
- ย้าย demo workspace ของธุรกิจสมมติ VVC จาก `workspace/` → `examples/sample-workspace/` — workspace จริงให้สร้างใหม่จาก `WORKSPACE-SETUP.md` ผ่าน `/setup-business`
- README Quick Start ชี้ไป `/setup-business` + `SETUP-GUIDE.md`; `/review-logs` อ้าง path ใหม่ `.thclaws/kms/*.md`

## 1.1.1

- Removed the deprecated root-level `commands/` and `skills/` duplicate folders entirely (previously kept as redirect stubs). `.thclaws/commands/` and `.thclaws/skills/` are now the only copies.

## 1.1.0

- Agents in `.thclaws/agents/` now have real name/description/tools frontmatter and an explicit delegation/operating loop (not prose-only).
- Approval gate enforced by a real PreToolUse hook (`.thclaws/hooks/scripts/approval_gate.py`) backed by an approval ledger, not just a convention.
- Thai quality review is a bounded Generate → Review → Revise loop (max 1 revise round).
- Finance skills gained an independent arithmetic-verification step; expense-report / bank-reconciliation / organize-files gained a capped (1-round) exception-resolution loop.
- `/close-month` gained a hard checkpoint after bank reconciliation with configurable thresholds (`.thclaws/settings.json` → `close_month`).
- Added `review-logs` skill/command — weekly improvement-feedback loop that proposes (never auto-applies) KMS/BUSINESS_CONTEXT updates.
- Deduplicated commands/skills into `.thclaws/` as the single canonical source; added Recurring Automation guidance.

## 1.0.1

- Rename the previous editable business context file to `BUSINESS_CONTEXT.md`. `AGENTS.md` remains the only root agent instruction file.

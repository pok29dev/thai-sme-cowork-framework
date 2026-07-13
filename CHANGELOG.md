# Changelog

All notable changes to `thai-sme-owner-cowork-framework`.

## Unreleased — 2026-07-13

### Changed — Morning Brief source discovery
- `/morning-brief` รองรับ positional syntax `/morning-brief YYYY-MM-DD HH:MM`
- เพิ่ม deterministic read-only resolver สำหรับ VAVAC Demo: exact calendar/tasks/email snapshot, SHA-256 discovery manifest และ explicit rejection ของ full-day/post-cut-off sources
- เพิ่ม discovery eval ครอบ happy path และ invalid date/time; missing exact snapshot คืน `BLOCKED_SOURCE_DISCOVERY`
- อัปเดต command/skill/demo/walkthrough/book/expected contracts ให้ผู้ใช้ระบุเพียงวันที่กับ cut-off และให้ AI ค้น approved sources เอง

### Added — Canonical discovery profiles for Demo commands
- เพิ่ม `.thclaws/discovery-profiles.json` และ generic read-only resolver สำหรับ Client Brief, Expense Report, Competitor Scan, Monthly Report, Organize Files, Quotation และ Close Month
- Canonical commands รับ business parameters เป็น default; typed `--source role=workspace/path` แทน default ของ role ที่ระบุ พร้อม path boundary และ SHA-256 discovery manifest
- เพิ่ม deterministic eval ครบ 7 profiles รวม happy path, typed override และ invalid/unsafe override cases

## 1.3.0 — 2026-07-07

### Added — Verification loops (2 ชั้น + gate)
- **Subagent Return Contract** (`.thclaws/hooks/subagent-return-contract.md`) — ทุก specialist ต้องคืน JSON block มาตรฐาน (artifacts, data_split, exceptions, risk_flag, files_read/written, self_check)
- `validate_return.py` — Layer A: ตรวจ contract ด้วย script (artifact มีจริง, เขียนไฟล์เฉพาะ `09-Outputs/`); FAIL → re-dispatch 1 ครั้ง แล้ว ship เป็น marked exception
- **`qa-reviewer` subagent** — Layer B: ตัวตรวจอิสระ (read-only + verification scripts) สำหรับงาน external-facing / Medium+ risk — ผู้ผลิตไม่ได้ review งานตัวเองเป็นรอบสุดท้ายอีกต่อไป; verdict `PASS/REVISE/BLOCK`, REVISE ≤ 1 รอบ
- `verify_file_plan.py` — pre/post-check สำหรับ `/organize-files`: ก่อนทำ (source มีจริง, ไม่ overwrite) และหลังทำ (แถว approved ถูก execute ครบ, แถว unapproved ต้องไม่ถูกแตะ)
- `pii_scan.py` — สแกน PII ไทย (เลขบัตร ปชช. 13 หลักพร้อม checksum, เบอร์โทร, อีเมล) ใน draft ก่อนออกนอกองค์กร
- **Eval scaffold** (`.thclaws/evals/`) — golden fixtures + `run_evals.py` (deterministic) + เกณฑ์ agent-in-the-loop: skill การเงินต้องผ่าน 3 รอบติดก่อนถือว่า production-ready

### Changed — Guardrails (อุดช่องโหว่ v1)
- **ปิดช่อง self-approve**: ย้าย approval ledger จาก `09-Outputs/Logs/` (agent เขียนได้เสมอ) → `.thclaws/approvals/`; hook hard-block ทุก tool call ที่แตะโฟลเดอร์นี้หรือ gate scripts โดยไม่มีทาง approve ได้
- **การอนุมัติออกนอก agent**: เพิ่ม `approve.py` — เจ้าของรันเองใน terminal (refuse ถ้ารันใน agent session); record มี TTL 15 นาที + ใช้ครั้งเดียว + revoke ได้
- **Bash เปลี่ยนจาก blocklist → default-deny**: allowlist คำสั่ง read-only ต่อ segment, เขียนได้เฉพาะ `09-Outputs/`, inline interpreter (`python -c`, `bash -c`, `eval`) ต้องขอ approval (`opaque_execution` ใหม่)
- **ครอบ MCP tools**: matcher เพิ่ม `mcp__.*` — send/write verbs ต้องมี approval (`mcp_write_action` ใหม่), verb ไม่รู้จัก = write
- orchestrator: delegation loop เพิ่มขั้น Verify Layer A/B + ได้ `Bash` (จำกัด verification scripts); ops-file-manager ต้องออก `plan.json` machine-readable; finance-operator เพิ่ม cross-total check; agent ทุกตัวคืนงานตาม Return Contract
- docs sync: `GOVERNANCE.md` 1.1.0, `AGENTS.md` 1.1.0, `approval-gate.md` v2 (พร้อม documented residual risks), `thai-quality-review.md` ระบุ qa-reviewer เป็นผู้ตรวจตัวจริง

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

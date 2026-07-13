# Thai SME Owner Cowork Framework

**Version:** 1.3.0
**Package name:** `thai-sme-owner-cowork-framework`  
**Purpose:** ชุด framework สำหรับสร้าง AI Agent / Skills / Workflows ให้เจ้าของกิจการ SME ใช้เป็น “ระบบผู้ช่วยทำงาน” ไม่ใช่แค่ chatbot

## Positioning

`thai-sme-owner-cowork-framework` คือ SME Owner Agent OS สำหรับธุรกิจไทยที่ต้องการให้ AI ช่วยทำงานซ้ำที่กินเวลา เช่น การสรุปอีเมล การทำใบเสนอราคา การจัดใบเสร็จ การกระทบยอดบัญชี การเตรียม brief ลูกค้า การวิเคราะห์คู่แข่ง และการสร้างรายงานผู้บริหาร

เป้าหมายคือเปลี่ยนงานที่เคยอยู่ในหัวเจ้าของกิจการให้กลายเป็น workflow ที่ทำซ้ำได้ มีไฟล์ผลลัพธ์ ตรวจสอบได้ และมี human approval ก่อนงานเสี่ยง

## Core Outcomes

1. ลดเวลางาน back office ของเจ้าของกิจการ
2. ทำให้กระบวนการขาย การเงิน การตลาด และลูกค้าเป็นระบบ
3. สร้าง output เป็นไฟล์จริง เช่น MD, DOCX outline, PPTX outline, XLSX schema, CSV template
4. ใช้เป็นฐานสร้าง thClaws / AI Agent CLI package ได้ทันที
5. แยก context, skill, workflow, governance และ templates อย่างชัดเจน

## Recommended Workspace

```text
sme-owner-framework/
├── BUSINESS_CONTEXT.md
├── .thclaws/kms/
└── workspace/
    ├── 01-Customers/
    ├── 02-Finance/
    ├── 03-Suppliers/
    ├── 04-Marketing/
    ├── 05-HR/
    ├── 06-Operations/
    ├── 07-Reports/
    ├── 08-Inbox/
    ├── 09-Outputs/
    └── 99-Templates/
```

ดูรายละเอียดใน `WORKSPACE-SETUP.md`

โครงสร้างนี้คือ **executable repository layout** ส่วน `context/input/working/output` ในหนังสือบทที่ 9 เป็น conceptual lifecycle architecture ดูตาราง mapping ที่ `WORKSPACE-SETUP.md` ก่อนแปลงตัวอย่างจากหนังสือเป็น path จริง

## Main Commands

| Command | Purpose | Output |
|---|---|---|
| `/setup-business` | สัมภาษณ์ + สร้างไฟล์ KMS จาก template ก่อนเริ่มใช้งานจริง (รันครั้งแรกหลังติดตั้ง) | `.thclaws/kms/*.md` + readiness report |
| `/morning-brief` | สรุปอีเมล แชท ปฏิทิน และงานสำคัญของวัน | `today-brief.md` |
| `/client-brief` | เตรียม brief ก่อนพบลูกค้า | `client-brief.md` |
| `/quotation` | สร้างใบเสนอราคาและ draft email | `quotation.md/pdf-outline` |
| `/expense-report` | สรุปใบเสร็จ/ค่าใช้จ่าย | `expense-report.csv/xlsx-schema` |
| `/close-month` | ปิดบัญชีเดือนแบบ skill chain | finance reports |
| `/competitor-scan` | วิเคราะห์คู่แข่งและ market movement | `competitor-report.md` |
| `/monthly-report` | สร้างรายงานผู้บริหารรายเดือน | `monthly-report.md` |
| `/organize-files` | จัดไฟล์ตามเนื้อหา rename และ move | organized folder + log |
| `/review-logs` | ทบทวน log ที่ผ่านมา หา pattern แล้วเสนอปรับปรุง KMS | `improvement-review.md` |

## Agents (Subagents)

Real, invokable subagents live in `.thclaws/agents/` (each has `name`/`description`/`tools` frontmatter). `sme-owner-orchestrator` is the entry point; it delegates to the specialists below via `Task` and enforces the delegation loop (dispatch → observe → decide → close) documented in that file.

| Subagent | Handles |
|---|---|
| `customer-success-operator` | client briefs, customer emails, complaint escalation |
| `finance-operator` | quotations, expense reports, bank reconciliation, close-month chain |
| `marketing-operator` | competitor scans, market/content drafts |
| `ops-file-manager` | file inventory, classification, move/rename planning |
| `qa-reviewer` | independent verification of other subagents' artifacts (Layer B) |

## Real Enforcement, Not Just Instructions

- **Approval gate (v2):** `.thclaws/hooks/scripts/approval_gate.py`, wired as a `PreToolUse` hook in `.thclaws/settings.json` (matcher includes `mcp__.*`). Default-deny Bash policy; blocks risky calls unless the owner has granted a scoped, time-limited approval by running `approve.py` in their own terminal. The ledger (`.thclaws/approvals/`) is hard-blocked from the agent — no self-approve. See `.thclaws/hooks/approval-gate.md`.
- **Two-layer subagent verification:** every delegated task returns a Return Contract JSON validated by `validate_return.py` (Layer A), and external-facing / Medium+ risk artifacts are reviewed by the independent `qa-reviewer` subagent (Layer B). See `.thclaws/hooks/subagent-return-contract.md`.
- **Thai quality review:** a bounded Generate → Review → Revise loop (`max_revise_rounds: 1`); the delivery-gating review is run by `qa-reviewer`, not the producer. See `.thclaws/hooks/thai-quality-review.md`.
- **Finance verify loop:** every finance skill recomputes totals independently before presenting them — see the "Verify" step in each `.thclaws/skills/*/SKILL.md`.
- **Close-month checkpoint:** the reconciliation step in `/close-month` is a hard stop, not just another chain step — see `.thclaws/commands/close-month.md`.

## Recurring Automation

> **RUNTIME-DEPENDENT EXTENSION:** ตารางนี้เป็น cadence/policy recommendation; package ไม่ได้ติดตั้ง scheduler ให้โดยอัตโนมัติ

Some commands are inherently periodic. Rather than relying on the owner to remember to ask, schedule them (e.g. via your runtime's task scheduler):

| Command | Cadence |
|---|---|
| `/morning-brief` | Daily, morning |
| `/competitor-scan` | Weekly |
| `/close-month` → `/monthly-report` | Monthly, after books close |
| `/review-logs` | Weekly (improvement feedback loop) |

Each scheduled run still writes its Standard Log to `workspace/09-Outputs/Logs/` and still respects the approval gate — automation changes *when* a workflow runs, not the governance rules it runs under.

## Folder Structure

```text
thai-sme-owner-cowork-framework/
├── README.md
├── AGENTS.md
├── BUSINESS_CONTEXT.md
├── GOVERNANCE.md
├── COOKBOOK.md
├── CHANGELOG.md
├── SETUP-GUIDE.md
├── WORKSPACE-SETUP.md
├── package-manifest.json
├── .thclaws/                  ← canonical, maintained definitions
│   ├── agents/                (real subagents: frontmatter + operating loop)
│   ├── commands/               (slash command specs, single source of truth)
│   ├── skills/                (SKILL.md with verify/exception loops)
│   ├── kms/                   (filled-in business knowledge — created by /setup-business)
│   ├── templates/             (blank KMS templates — source for /setup-business)
│   ├── hooks/
│   │   └── scripts/           (approval_gate.py — real PreToolUse enforcement)
│   ├── mcp.json
│   └── settings.json           (hooks wiring, approval ledger, checkpoints)
├── workflows/                  ← thin narrative pointers only, not full specs
├── templates/
├── examples/
└── scripts/
```

The legacy duplicate `commands/` and `skills/` folders that used to sit at the
repo root have been removed — `.thclaws/commands/` and `.thclaws/skills/` are
now the only copies. Edit only under `.thclaws/`.

## Quick Start

1. Copy โฟลเดอร์นี้ไปเป็น working directory ของ agent
2. ตั้ง permission mode เป็น `ask` ก่อนเสมอ
3. รัน `/setup-business` — ระบบจะสัมภาษณ์แล้วสร้างไฟล์ KMS จริงใน `.thclaws/kms/` จาก template ใน `.thclaws/templates/` (คู่มือเต็ม: `SETUP-GUIDE.md`)
4. ปรับ `BUSINESS_CONTEXT.md` ให้ตรงกับธุรกิจจริง (หรือให้ `/setup-business` sync ให้)
5. เริ่มจาก workflow ที่ reversible และเป็น draft เช่น `/morning-brief` (Medium — owner review) หรือ `/organize-files` แบบ plan-only; ห้ามใช้คำว่า “เริ่มง่าย” แทนการประเมิน risk
6. งานที่แตะการเงิน ลูกค้า อีเมลออกนอกองค์กร หรือการแก้ไขไฟล์จำนวนมาก ต้องผ่าน approval

## Demo Workspace

ข้อมูลสมมติแม่แบบอยู่ใน `examples/sample-workspace/` และเป็น read-only fixture
สำหรับสาธิตให้คัดลอกมาไว้ใต้ `workspace/` ด้วย `scripts/prepare_demo.py --apply`
แล้วรันคำสั่งด้วยพาธปกติ เช่น `workspace/02-Finance/Receipts/` ดูขั้นตอนและ scenario ที่
`DEMO-GUIDE.md` ห้ามรัน workflow เขียนผลลัพธ์ลงใน fixture โดยตรง

Morning Brief Demo ใช้คำสั่งสั้น `/morning-brief 2026-06-26 08:30`; ระบบ resolve calendar/tasks/email snapshot จาก approved source root เองและแสดง discovery manifest

Demo commands อื่นใช้หลักเดียวกันผ่าน `.thclaws/discovery-profiles.json`: canonical syntax ค้น source จาก workspace เป็น default และรองรับ `--source role=workspace/path` เพื่อ override เฉพาะแหล่งข้อมูลที่ผู้ใช้กำหนด

## Design Rules

- ทำงานแบบ draft-first ก่อน action จริง
- ห้ามส่งอีเมล แก้ไฟล์สำคัญ ย้าย/ลบไฟล์ หรือเปิดเผยข้อมูลลูกค้าโดยไม่ขออนุมัติ — **บังคับจริงผ่าน approval-gate hook** ไม่ใช่แค่คำแนะนำ
- ทุก output สำหรับลูกค้าต้องผ่าน Thai business quality review (bounded loop, max 1 revise round)
- งานการเงิน ภาษี กฎหมาย ให้เป็น advisory / checklist ไม่ใช่คำตัดสินสุดท้าย
- ตัวเลขทุกตัวในงานการเงินต้องผ่าน independent verify pass ก่อนส่งออก
- ทุก workflow ต้องสร้าง log หรือ summary หลังทำงานเสร็จ
- แก้ไขเฉพาะไฟล์ canonical ใน `.thclaws/` เท่านั้น — ห้ามแก้ duplicate stub

## Suggested First 5 Workflows

1. Morning Brief
2. Client Meeting Flash Brief
3. Quotation Generator
4. Expense Report
5. Content-Aware File Organizer

หลังจากนั้นค่อยขยายไปสู่ Month-End Close, Competitor Monitoring และ Monthly Executive Report

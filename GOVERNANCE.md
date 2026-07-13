# Governance and Safety Rules

## Version
1.3.0

## Purpose

เอกสารนี้กำหนดกฎความปลอดภัย การอนุมัติ และการจัดการข้อมูลสำหรับ `thai-sme-owner-cowork-framework`

## Default Mode

- Read-only by default
- Draft-first for all external-facing work
- Ask before write / move / send / delete
- Preserve source files
- Keep audit summary for every workflow

## Risk Levels

### Low Risk

ตัวอย่าง:

- สรุปบทความ
- draft content ภายใน
- meeting notes
- content calendar draft

Control:

- Review optional
- Can generate output directly

### Medium Risk

ตัวอย่าง:

- ใบเสนอราคา draft
- client brief
- competitor report
- file organization plan
- sales report

Control:

- User review required before external use
- Do not send or publish directly

### High Risk

ตัวอย่าง:

- bank reconciliation
- month-end close
- finance report used for decision
- customer email sending
- bulk rename/move/archive
- personal data processing

Control:

- Approval gate required
- Create exception report
- Do not make irreversible changes without explicit approval

### Critical Risk

ตัวอย่าง:

- legal/tax decision
- regulated finance advice
- medical or employment decision
- final contract commitment

Control:

- Advisory only
- Recommend review by qualified professional
- Do not present as final advice

## Enforcement (v2)

The rules below are enforced by a real `PreToolUse` hook
(`.thclaws/hooks/scripts/approval_gate.py`, wired in `.thclaws/settings.json`),
not just an instruction the agent has to remember:

- **Default-deny Bash**: ทุก segment ของคำสั่งต้องเป็นคำสั่ง read-only ใน allowlist,
  เขียนเฉพาะใน `workspace/09-Outputs/`, หรือมี approval ที่ match — inline interpreter
  (`python -c`, `bash -c`, `eval`) ต้องขอ approval (`opaque_execution`)
- **ครอบ MCP tools** (`mcp__*`): tool ที่เป็น send/write ต้องมี approval
  (`send_external_email` / `mcp_write_action`); verb ที่ไม่รู้จัก = write
- **Ledger เป็นของเจ้าของเท่านั้น**: อยู่ที่ `.thclaws/approvals/approvals.json`
  (นอก `workspace/09-Outputs/` ที่ agent เขียนได้เสมอ) — hook **hard-block** ทุก tool call
  ที่แตะ `.thclaws/approvals/` หรือ gate scripts โดยไม่มีทางขอ approval ได้
  (ปิดช่อง self-approve ของ v1)
- **การอนุมัติทำนอก agent**: เจ้าของรัน
  `python3 .thclaws/hooks/scripts/approve.py <action_type> --path-prefix <scope>`
  ใน terminal ของตัวเอง — ทุก record มี TTL (default 15 นาที) และใช้ได้ครั้งเดียว

See `.thclaws/hooks/approval-gate.md` for the exact contract, including
documented residual risks.

## Verification Loops (subagent output)

การตรวจงาน subagent เป็น 2 ชั้น + gate (สรุป — spec เต็มอยู่ใน
`.thclaws/hooks/subagent-return-contract.md` และ `.thclaws/agents/qa-reviewer.md`):

| Layer | ผู้ตรวจ | ตรวจอะไร |
|---|---|---|
| A | `validate_return.py` (script) | Return Contract JSON ครบ, artifact มีจริง, เขียนไฟล์เฉพาะ `workspace/09-Outputs/` |
| B | `qa-reviewer` (subagent อิสระ — ห้ามเป็นตัวเดียวกับผู้ผลิต) | Thai quality, claim-to-source, PII scan, sample-check ตัวเลขกับ source |
| Gate | `approval_gate.py` (hook) | action เสี่ยงต้องมี approval จากเจ้าของ |

Loop bounds: contract retry ≤ 1, qa REVISE ≤ 1, exception re-dispatch ≤ 1 —
เกิน cap ให้ ship พร้อม marked exception ไม่วนต่อ ผล verify ทุกรอบลง
`workspace/09-Outputs/Logs/` เพื่อให้ `/review-logs` วัด pass-rate ต่อ skill

งานไฟล์ bulk ต้องมี `plan.json` + `verify_file_plan.py --pre` ก่อนทำ และ
`--post` หลังทำ; ผล FAIL = hard exception ห้ามทำ chain ต่อ

## Mandatory Approval Cases

ต้องขออนุมัติก่อน:

1. ส่งอีเมลหรือข้อความออกนอกองค์กร
2. แก้ไข ลบ ย้าย rename หรือ archive ไฟล์ต้นฉบับ
3. ทำ bulk action มากกว่า 10 ไฟล์
4. ใช้ข้อมูลส่วนบุคคลของลูกค้า พนักงาน หรือคู่ค้า
5. สร้างรายงานการเงินที่ใช้ตัดสินใจจริง
6. สรุปภาษี กฎหมาย สัญญา หรือ HR ที่มีผลผูกพัน
7. เผยแพร่ claim ด้านรายได้ ROI compliance legal medical finance

## Approval Request Template

```markdown
## Approval Required

Action: 
Reason: 
Risk level: 
Files/Data affected: 
Expected output: 
Rollback plan: 

To approve, run in YOUR terminal:
python3 .thclaws/hooks/scripts/approve.py <action_type> --path-prefix <scope> --note "<reason>"
```

หมายเหตุ: การพิมพ์ `approve` ในแชทอย่างเดียวไม่ปลดล็อก hook — ต้องรัน `approve.py`
ใน terminal ของเจ้าของเอง (agent ถูก hard-block จากการเขียน ledger)

## Data Handling Rules

- ใช้ข้อมูลเท่าที่จำเป็น
- แยก source data และ generated output
- ห้ามคัดลอกข้อมูลส่วนบุคคลไปยัง output ถ้าไม่จำเป็น
- รายงานต้องระบุ data source และ assumptions
- ถ้าไม่แน่ใจว่าเป็นข้อมูลส่วนบุคคลหรือไม่ ให้ถือว่า sensitive ก่อน

## File Operation Rules

- ก่อนย้ายหรือ rename ไฟล์ ให้สร้าง `file-operation-plan.md`
- ถ้าเป็น bulk operation ให้สร้าง mapping table: old path → new path
- ห้าม overwrite ไฟล์เดิม ให้สร้าง version ใหม่
- ทุก operation ต้องมี log

## Finance Rules

- ไม่เดาตัวเลขที่ขาดหาย
- แยก confirmed / inferred / missing
- รายการที่ match ไม่ได้ต้องอยู่ใน exception report
- ตัวเลขสำคัญต้องมี source file reference
- รายงานการเงินเป็น draft เพื่อ review ไม่ใช่งบการเงินที่รับรองแล้ว

## Customer Communication Rules

- สร้างเป็น draft ก่อนเสมอ
- ห้ามส่งแทนเจ้าของกิจการโดยไม่ได้รับคำสั่งชัดเจน
- ข้อความลูกค้าต้องสุภาพ ชัดเจน ไม่รับปากเกินขอบเขต
- Complaint/refund/legal threat ต้อง escalate ให้เจ้าของตรวจ

## Audit Summary Format

หลังทำงานเสร็จ ให้สรุป:

- Task name
- Date/time
- Inputs used
- Outputs created
- Actions performed
- Assumptions
- Exceptions
- Approval status
- Recommended next step

# Governance and Safety Rules

## Version
1.0.0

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

## Enforcement

The rules below are enforced by a real `PreToolUse` hook
(`.thclaws/hooks/scripts/approval_gate.py`, wired in `.thclaws/settings.json`),
not just an instruction the agent has to remember. It blocks risky file/Bash
operations unless a matching record exists in `09-Outputs/Logs/approvals.json`.
See `.thclaws/hooks/approval-gate.md` for the exact contract.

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
Need approval before continuing: yes/no
```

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

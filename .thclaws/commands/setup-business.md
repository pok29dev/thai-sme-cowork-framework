---
description: First-run onboarding — interview the owner and create real KMS files in .thclaws/kms/ from the blank templates in .thclaws/templates/, then report which workflows are ready to use.
skill: setup-business
subagent: none (orchestrator runs this directly)
risk: low
---

# Command: /setup-business

## Purpose
ระบบนี้ใช้งานจริงไม่ได้จนกว่า `.thclaws/kms/` จะมีข้อมูลธุรกิจจริง
`/setup-business` คือขั้นตอนแรกหลังติดตั้ง: สัมภาษณ์ owner ทีละหมวด สร้างไฟล์ KMS จาก template แล้วรายงานว่า workflow ไหนพร้อมใช้

## Inputs

- คำตอบจาก owner (ไม่ต้องเตรียมอะไรล่วงหน้าก็เริ่มได้)
- Optional: เอกสารเดิมใน `workspace/08-Inbox/` (price list, company profile, ผังบัญชี, ตัวอย่างใบเสนอราคา/อีเมล) เพื่อ pre-fill

## Workflow

1. ตรวจสถานะ `.thclaws/kms/` — ทำเฉพาะหมวดที่ยังขาด
2. อ่านเอกสารใน `workspace/08-Inbox/` (ถ้ามี) เพื่อ draft คำตอบล่วงหน้า
3. สัมภาษณ์ 5 phase: บริษัท → การเงิน → ราคา → โทนภาษา → ลูกค้าหลัก
4. สร้างไฟล์ KMS ใน `.thclaws/kms/` (field ที่ไม่รู้ = `TBD` ห้ามแต่งเอง)
5. เสนอสร้างโครงสร้าง workspace ตาม `WORKSPACE-SETUP.md` ถ้ายังไม่มี
6. Verify ความครบถ้วน + field วิกฤต
7. สร้าง readiness report

รายละเอียดเต็ม: `.thclaws/skills/setup-business/SKILL.md` และคู่มือสำหรับคน: `SETUP-GUIDE.md`

## Output Contract

- `.thclaws/kms/business-context.md`, `finance-rules.md`, `pricing-policy.md`, `tone-of-voice.md` (+ customer files ตามจำเป็น)
- `workspace/09-Outputs/Reports/setup-readiness_<date>.md` — workflow ไหนพร้อม/ไม่พร้อม + รายการ TBD

## Risk
Low. สร้างไฟล์ใหม่ใน `.thclaws/kms/` เท่านั้น; การเขียนทับไฟล์ KMS เดิมหรือสร้าง folder จำนวนมากต้องผ่าน approval gate

## Standard Log

After workflow completion, create a summary in `workspace/09-Outputs/Logs/`:

- Inputs used (interview phases completed, documents read)
- Outputs created
- Decisions made
- Exceptions (TBD fields remaining)
- Approval status
- Recommended next step

## Recommended Cadence
ครั้งแรกหลังติดตั้ง แล้วรันซ้ำเมื่อข้อมูลธุรกิจเปลี่ยน (ราคา, payment terms, หมวดบัญชี) หรือเมื่อ `/review-logs` เสนอ update

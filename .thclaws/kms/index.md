# KMS Index for SME Owner Framework

## Purpose

KMS (`.thclaws/kms/`) เก็บ **business knowledge ที่กรอกข้อมูลจริงแล้ว** ของธุรกิจ — ไม่ใช่ template เปล่า
Template เปล่าอยู่ที่ `.thclaws/templates/` และถูกใช้เป็นต้นแบบตอนรัน `/setup-business`

- KMS = ความรู้ธุรกิจถาวร (ข้อมูลจริง)
- AGENTS.md = กฎการทำงานของ agent
- Skills = ขั้นตอนงานที่ทำซ้ำได้
- `.thclaws/templates/` = ต้นแบบสำหรับสร้างไฟล์ KMS

## Expected KMS Files (created by `/setup-business`)

| File | Source template | Purpose |
|---|---|---|
| `business-context.md` | `../templates/business-context.template.md` | ข้อมูลบริษัท ลูกค้า ช่องทาง รายได้ supplier |
| `finance-rules.md` | `../templates/finance-rules.template.md` | หมวดค่าใช้จ่าย รอบบัญชี VAT tax policy |
| `pricing-policy.md` | `../templates/pricing-policy.template.md` | policy ราคา ส่วนลด payment terms |
| `tone-of-voice.md` | `../templates/tone-of-voice.template.md` | style ภาษาองค์กร |
| `customers/<customer-name>.md` | `../templates/customer-template.md` | ข้อมูลลูกค้าแต่ละราย (สร้างเมื่อจำเป็น) |

ถ้าไฟล์เหล่านี้ยังไม่มี แปลว่ายังไม่ได้ setup — ให้รัน `/setup-business` หรือดู `SETUP-GUIDE.md` ที่ root ก่อนใช้งาน workflow อื่น

## Use Rule

- Before running workflows, load relevant KMS file only. Do not load all files if not needed.
- ห้ามแก้ template ใน `.thclaws/templates/` เพื่อกรอกข้อมูล — copy มาสร้างเป็นไฟล์ใน `kms/` เสมอ
- การแก้ไข KMS ควรมาจาก owner โดยตรง หรือจากข้อเสนอของ `/review-logs` ที่ owner อนุมัติแล้ว

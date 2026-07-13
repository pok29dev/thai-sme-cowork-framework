# Sample Workspace (Executable Demo Data — ธุรกิจสมมติ VAVAC)

⚠️ **ทั้งโฟลเดอร์นี้เป็นข้อมูลตัวอย่างของธุรกิจสมมติ ห้ามใช้เป็น workspace จริง**

`VAVAC` คือชื่อแบรนด์/ธุรกิจสมมติ ส่วน `VVC` เป็น prefix ของ SKU และเลขเอกสารใน Demo ไม่ใช่ชื่อบริษัทอีกแห่ง

## Purpose

- ใช้ดูเป็นตัวอย่างว่า workspace ที่ setup เสร็จแล้วหน้าตาเป็นอย่างไร: โครงสร้างโฟลเดอร์ 01–09, format ของ `customer.md`, receipts, bank statement CSV, CONTEXT.md ต่อโฟลเดอร์, approval log
- ใช้เป็น master fixture แบบ read-only สำหรับเตรียมข้อมูล Demo ใต้ `workspace/` ก่อนทดลอง workflow (`/expense-report`, `/client-brief` ฯลฯ)
- ความผิดปกติที่ตั้งใจใช้ทดสอบระบุไว้ใน `FIXTURE-MANIFEST.json`; รายการที่ไม่อยู่ใน manifest ต้องถือเป็น data bug

## Rules

- Agent ห้ามอ่านข้อมูลในโฟลเดอร์นี้ไปใช้ตอบงานจริงของ user
- ห้ามรัน workflow ที่เขียนผลลัพธ์ลงในโฟลเดอร์นี้ ให้คัดลอก fixture ไปที่ `workspace/` ด้วย `scripts/prepare_demo.py --apply`
- ไฟล์ `09-Outputs/Logs/approvals.json` เป็นตัวอย่าง legacy เท่านั้นและต้องไม่ถูกคัดลอกไป root; approval ledger v2 อยู่ที่ `.thclaws/approvals/approvals.json`
- workspace จริงให้สร้างใหม่ตาม `WORKSPACE-SETUP.md` ผ่าน `/setup-business` (ดู `SETUP-GUIDE.md`)
- เมื่อ deploy framework ไปใช้งานจริง สามารถลบโฟลเดอร์นี้ทิ้งได้ทั้งหมด

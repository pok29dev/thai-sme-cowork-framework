# Sample Workspace (Demo Data — ธุรกิจสมมติ VVC)

⚠️ **ทั้งโฟลเดอร์นี้เป็นข้อมูลตัวอย่างของธุรกิจสมมติ ห้ามใช้เป็น workspace จริง**

## Purpose

- ใช้ดูเป็นตัวอย่างว่า workspace ที่ setup เสร็จแล้วหน้าตาเป็นอย่างไร: โครงสร้างโฟลเดอร์ 01–09, format ของ `customer.md`, receipts, bank statement CSV, CONTEXT.md ต่อโฟลเดอร์, approval log
- ใช้เป็น test data สำหรับทดลอง workflow (`/expense-report`, `/client-brief` ฯลฯ) ก่อนใช้กับข้อมูลจริง

## Rules

- Agent ห้ามอ่านข้อมูลในโฟลเดอร์นี้ไปใช้ตอบงานจริงของ user
- workspace จริงให้สร้างใหม่ตาม `WORKSPACE-SETUP.md` ผ่าน `/setup-business` (ดู `SETUP-GUIDE.md`)
- เมื่อ deploy framework ไปใช้งานจริง สามารถลบโฟลเดอร์นี้ทิ้งได้ทั้งหมด

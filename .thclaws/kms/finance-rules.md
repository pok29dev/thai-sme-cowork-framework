# VAVAC Finance Rules — Demo

## Accounting Period

- Monthly close day: `TBD`
- Reporting period: รายเดือน; ชุด Demo หลักคือพฤษภาคม 2026
- Currency: THB

## Expense Categories

| Category | Examples | Account Code |
|---|---|---|
| Cost of Goods Sold | วัตถุดิบ สินค้าซื้อเข้า | TBD |
| Marketing | ค่าโฆษณาและโปรโมชัน | TBD |
| Logistics | ค่าขนส่งและที่จอดรถที่เกี่ยวข้องกับงาน | TBD |
| Office | เครื่องเขียนและอุปกรณ์สำนักงาน | TBD |
| Meals | อาหารที่เกี่ยวข้องกับงาน | TBD |
| Fuel | เชื้อเพลิงที่เกี่ยวข้องกับงาน | TBD |
| Other / Review | รายการจำแนกไม่ได้ | TBD |

## VAT / Tax Notes

- VAT registration status: `TBD` — ห้ามสรุป VAT เป็น final
- Withholding tax rules: `TBD`
- Documents requiring accountant review: เอกสารภาษีไม่ครบ รายการ VAT และรายการที่ match ไม่ได้

## Review Rules

- รายการตั้งแต่ 15,000 บาทขึ้นไป (`>= 15,000`) ต้อง flag เพื่อ review ใน Demo
- ใบกำกับภาษีหรือเลขเอกสารที่ขาดต้อง flag
- รายการธนาคารที่ match ไม่ได้ต้องอยู่ใน exception report
- รายงานทั้งหมดเป็น draft สำหรับเจ้าของ/นักบัญชีตรวจ

## Sources

- `workspace/02-Finance/CONTEXT.md`
- `workspace/02-Finance/Receipts/2026-05_receipts-index.md`

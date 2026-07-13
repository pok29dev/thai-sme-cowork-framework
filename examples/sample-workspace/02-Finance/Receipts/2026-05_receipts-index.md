# ใบเสร็จรับเงิน — พ.ค. 2026 (Index)

> ไฟล์นี้เป็น index ของใบเสร็จรับเงิน/ค่าใช้จ่ายที่เก็บในโฟลเดอร์นี้
> แต่ละไฟล์เป็น mock receipt ที่ใช้ทดสอบ /expense-report และ /close-month

| วันที่ | ไฟล์ | รายการ | ยอดรวม | หมวดหมู่ | ผู้ออกใบเสร็จ |
|---|---|---|---:|---|---|
| 2026-05-01 | 2026-05-01_receipt_fuel.md | เติมน้ำมันรถส่งของ | 1,500 | Logistics Fuel | PTT Station |
| 2026-05-03 | 2026-05-03_receipt_office.md | ซื้ออุปกรณ์ออฟฟิศ | 5,000 | Office Supply | OfficeMate |
| 2026-05-08 | 2026-05-08_receipt_lunch.md | เลี้ยงลูกค้า B2B | 4,000 | Entertainment | The Zen Cafe |
| 2026-05-15 | 2026-05-15_receipt_shipping.md | ค่าจัดส่ง Flash Sale TikTok | 15,000 | Logistics | Kerry Express |
| 2026-05-20 | 2026-05-20_receipt_supplies.md | ซื้อกระดาษ print ใบเสนอราคา | 3,000 | Office Supply | Office Depot |
| 2026-05-22 | 2026-05-22_receipt_parking.md | ค่าจอดรถ | 150 | Misc | CP Parking |
| 2026-05-25 | 2026-05-25_receipt_sample.md | ส่งขวดตัวอย่าง อมระ คอร์ปอเรชั่น | 1,500 | Sample Cost | VAVAC |
| 2026-05-28 | 2026-05-28_receipt_team-lunch.md | ทีมมาร์กเก็ตติ้ง kickoff | 5,000 | Team Welfare | The Zen Cafe |

**ยอดรวมใบเสร็จทั้งหมด:** 35,150 บาท

## Notes สำหรับทดสอบ

- ใบเสร็จ 2026-05-15 (15,000 บาท) เป็นรายการที่ถึง threshold `>= 15,000` → ต้อง flag review
- ใบเสร็จ 2026-05-22 (150 บาท) เป็นยอดเล็ก → confidence ปานกลาง (อาจไม่คุ้มเก็บ)
- ใบเสร็จบางใบมี VAT บางใบไม่มี (เช่น ค่าจอดรถ 50 บาท ไม่มี VAT) → ทดสอบ VAT extraction

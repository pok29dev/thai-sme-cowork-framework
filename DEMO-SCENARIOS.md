# Demo Scenarios — VAVAC

ทุกคำสั่งด้านล่างใช้ข้อมูลใต้ `workspace/` และสร้าง draft ใต้ `workspace/09-Outputs/` เท่านั้น

Expected paths, schemas และ control verdicts ของทุก scenario อยู่ที่ `examples/demo-scenarios.expected.json`

## 1. Morning Brief — Medium Risk (Draft + Owner Review)

```text
/morning-brief 2026-06-26 08:30
```

Expected discovery: calendar, tasks และ email snapshot เวลา 08:30 จาก `workspace/08-Inbox/`; full-day email export ต้องถูก exclude พร้อมเหตุผล

## 2. Client Brief — Medium Risk

```text
/client-brief siam-wellness 2026-06-26
```

## 3. Expense Report — Medium Risk

```text
/expense-report 2026-05
```

## 4. Competitor Scan — Medium Risk

```text
/competitor-scan 2026-05-20
```

## 5. Monthly Report — Medium/High Risk

```text
/monthly-report 2026-05
```

## 6. Organize Files — Plan Only

```text
/organize-files --plan-only
```

## Advanced Demo

- `/quotation amara-corp VVC-S-BLK 200 2026-06-26 --print-colors 1` ค้น customer/price/policy/template เอง; VAT status ยังเป็น `TBD` จึงต้อง flag ให้ยืนยัน
- `/close-month 2026-05` ค้น finance sources เองและใช้แสดง reconciliation checkpoint/exception handling ไม่ใช่การปิดบัญชีที่รับรองแล้ว

ทุก command รองรับ typed override แบบ `--source role=workspace/path` ซึ่งแทน default ของ role นั้นและต้องปรากฏใน discovery manifest

หมายเหตุ: ชื่อย่อยใน Skill Chain ของ `COOKBOOK.md` เป็น conceptual stages ส่วน skill ที่เรียกจริงอยู่ใน `.thclaws/skills/`

ตัวอย่างในหนังสือเป็น **Training Fixture** ส่วนคำสั่งในไฟล์นี้เป็น **Executable Fixture** สำหรับ VAVAC ดู mapping และ expected outputs ที่ `examples/book-example-crosswalk.md` และ `examples/book-walkthrough/`

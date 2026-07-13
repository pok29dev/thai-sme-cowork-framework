# Evals — golden tests ต่อ skill

`validate_package.py` ตรวจแค่โครงสร้างไฟล์ — โฟลเดอร์นี้ตรวจว่า **skill ให้ผลถูก**

## โครงสร้าง

```text
.thclaws/evals/
  run_evals.py                 # deterministic runner
  expense-report/
    fixtures/receipt-*.md      # golden input (ใบเสร็จตัวอย่าง)
    expected.json              # ยอดที่ต้องได้ (total, vat, count)
  morning-brief-source-discovery/
    expected.json              # exact selected/rejected source manifest
```

## 2 ระดับของ eval

1. **Deterministic (อัตโนมัติ)** — `python3 .thclaws/evals/run_evals.py`
parser อ่าน fixtures ตรง ๆ แล้วเทียบกับ `expected.json` — ยืนยันว่า golden set
สอดคล้องภายใน (fixture ไม่เน่า) ใช้เป็น CI check ได้ทันที

Morning Brief discovery eval รัน resolver กับ VAVAC fixture และตรวจ exact source selection, การ reject full-day export และ invalid date/time formats
2. **Agent-in-the-loop (กึ่งอัตโนมัติ)** — รัน skill จริงกับ fixtures:
   สั่ง `/expense-report` ชี้ไปที่ `.thclaws/evals/expense-report/fixtures/`
   แล้วเทียบยอดในรายงานที่ได้กับ `expected.json` — ยอดต้องตรงทุกบาท,
   `data_split.confirmed` ต้องเท่ากับ `receipt_count`, และ exception ต้องเป็น 0
   บันทึกผล (pass/fail + diff) ลง `workspace/09-Outputs/Logs/evals/`

## เกณฑ์

Skill ที่แตะตัวเลขเงิน (expense-report, quotation, bank-reconciliation)
**ห้ามถือว่า production-ready** จนกว่า agent-in-the-loop eval จะผ่าน 3 รอบติดกัน

## เพิ่ม eval ใหม่

สร้างโฟลเดอร์ `<skill-name>/` + `fixtures/` + `expected.json` ตาม pattern เดิม
แล้วเพิ่ม parser mapping ใน `run_evals.py`

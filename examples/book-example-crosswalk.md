# Book Training Examples → VAVAC Executable Demo

หนังสือใช้ Training Fixtures เพื่อสอน abstraction ส่วน repository ใช้ VAVAC เป็น Executable Fixture ตารางนี้ช่วยแปลงแนวคิดโดยไม่อ้างว่า identifier เป็นข้อมูลเดียวกัน

| Training example | VAVAC executable equivalent | หมายเหตุ |
|---|---|---|
| บริษัทสยามเซอร์วิส / นอร์ทเทรด | บริษัท ไวแวค อินโนเวชัน จำกัด (VAVAC) | คนละธุรกิจสมมติ |
| `C102` | `amara-corp` หรือ `siam-wellness` | ใช้ folder slug เป็น case locator; customer ID กลางยังไม่มี |
| `OFC-CHAIR-01` | `VVC-S-BLK` | เก้าอี้ในหนังสือ → ขวดน้ำ 500ml ใน Demo |
| 2026-07-18 Morning Brief | 2026-06-26 cut-off 08:30 | ใช้ source snapshot ที่ไม่รั่วข้อมูลหลัง cut-off |
| `context/approved/` | `BUSINESS_CONTEXT.md` + `.thclaws/kms/` | Mapping ไม่ใช่ path 1:1 |
| `input/received/` | `workspace/08-Inbox/` หรือ domain source folder | Source files ห้าม overwrite |
| `output/draft/` | `workspace/09-Outputs/` | Draft by default; status ต้องมี record |
| `/proposal` | ไม่มี built-in command | EXTENSION EXAMPLE |
| `price-resolver` และ skill map ย่อย | `quotation-generator` | Conceptual stages ถูกรวมใน canonical skill ปัจจุบัน |

## Runnable walkthroughs

- `examples/book-walkthrough/morning-brief.md`
- `examples/book-walkthrough/quotation-amara.md`

Executable source of truth: `DEMO-GUIDE.md` และ `DEMO-SCENARIOS.md`

ทุก executable command ใช้ business parameters เป็น default และค้น sources ตาม `.thclaws/discovery-profiles.json`; ระบุ path เองเมื่อจำเป็นด้วย `--source role=workspace/path`

# คู่มือสาธิต Framework 1.3.0

> **EXECUTABLE DEMO:** เอกสารนี้เป็น source of truth สำหรับธุรกิจ VAVAC, runtime paths และช่วงวันที่ของ Demo ตัวอย่างในหนังสือเป็น Training Fixture

## โมเดลข้อมูล

- `examples/sample-workspace/` คือ master fixture ของธุรกิจสมมติ VAVAC และต้องเป็น read-only
- `workspace/01-Customers/` ถึง `workspace/09-Outputs/` คือชุดข้อมูล runtime ที่จำลองการใช้งานจริง
- `.thclaws/kms/` คือความรู้ธุรกิจ Demo ที่ workflow โหลดตามความจำเป็น
- approval ledger v2 อยู่ที่ `.thclaws/approvals/` เท่านั้น
- path ภายใน `workspace/demo-workspace.json` เป็น path ที่ relative ต่อ `workspace/`

## เตรียม Demo

ตรวจแผนโดยไม่เปลี่ยนไฟล์:

```text
python3 scripts/prepare_demo.py
```

คัดลอก fixture เข้า `workspace/` เมื่อยังไม่มีชุดข้อมูล Demo:

```text
python3 scripts/prepare_demo.py --apply
```

คำสั่งจะหยุดหากพบ target ที่อาจเป็นข้อมูลจริงและไม่ใช่ workspace ที่มี marker
`workspace/demo-workspace.json` ห้ามลบหรือเขียนทับ target ด้วยตนเองเพื่อฝืนการตรวจนี้

## ขอบเขต

- ชุดข้อมูลการเงิน/ยอดขายหลัก: พฤษภาคม 2026
- Morning Brief: 26 มิถุนายน 2026
- Safe Demo สร้าง draft และ operation plan เท่านั้น
- ห้ามส่งอีเมล ย้ายไฟล์ หรือ finalise งานการเงินจริง
- `organize-files` ต้องหยุดหลังสร้าง mapping และ `plan.json` เว้นแต่เจ้าของอนุมัติผ่าน CLI

## Canonical Commands และ Source Discovery

ผู้ใช้ระบุ business parameters เช่น วันที่ เดือน ลูกค้า หรือ SKU ระบบค้น source จาก workspace profile เอง ไม่ต้องจำ folder path ดู syntax ทั้งหมดที่ `DEMO-SCENARIOS.md`

เมื่อต้องใช้แหล่งข้อมูลอื่น ให้ override เฉพาะ role:

```text
/expense-report 2026-05 --source receipts=workspace/08-Inbox/receipts-may/
```

`--source role=workspace/path` แทน default ของ role นั้นเท่านั้น ต้องอยู่ใต้ `workspace/`, ห้าม symlink/path traversal และต้องแสดงใน discovery manifest กฎเต็มอยู่ที่ `.thclaws/source-discovery.md`

## ตรวจความพร้อม

```text
python3 scripts/validate_consistency.py
python3 scripts/validate_package.py
python3 scripts/validate_demo.py
```

## Runnable VAVAC Walkthrough

1. เตรียม fixture ด้วยขั้นตอนด้านบนและยืนยัน validators ผ่าน
2. รัน `/morning-brief 2026-06-26 08:30`; ระบบค้น source เองตาม `examples/book-walkthrough/morning-brief.md` และแนวคิด contract อยู่ในหนังสือบท 11
3. รัน safe scenarios ใน `DEMO-SCENARIOS.md`; ตรวจว่า output เป็น draft และมี source/exception notes
4. รัน `/quotation` ตาม `examples/book-walkthrough/quotation-amara.md`; VAT status เป็น `TBD` จึงต้องหยุด external use
5. ใช้ `/close-month` เพื่อทดสอบ declared exceptions ใน `examples/sample-workspace/FIXTURE-MANIFEST.json`; expected result อาจเป็น BLOCK ไม่ใช่ success
6. ตรวจ artifacts/logs ใต้ `workspace/09-Outputs/` และ reset ด้วย guarded flow เท่านั้น

หัวข้อควบคุมที่เกี่ยวข้อง: Verification บท 14, Risk บท 15 และ Approval บท 16

## Reset

`prepare_demo.py --reset` แสดงแผนเท่านั้น ส่วน `--reset --apply` จะลบเฉพาะ
fixture copies `workspace/01-Customers/` ถึง `workspace/08-Inbox/` เมื่อยัง byte-equivalent กับ master
เท่านั้น หากมีไฟล์เพิ่มหรือถูกแก้จะ BLOCK ทันที ส่วน `workspace/09-Outputs/` และ
`workspace/99-Templates/` จะถูกเก็บไว้เสมอเพื่อไม่ลบ artifact หรือ template ของผู้ใช้
หลัง reset ให้รัน `prepare_demo.py --apply` เพื่อสร้างข้อมูล Demo รอบใหม่

# Setup Guide — เตรียมระบบก่อนใช้งานจริง

คู่มือนี้พาเจ้าของกิจการ setup framework ตั้งแต่ศูนย์จนใช้งาน workflow แรกได้ ใช้เวลารวมประมาณ 1–2 ชั่วโมง (แบ่งทำทีละ phase ได้)

หลักการสำคัญ: **ระบบนี้ฉลาดเท่ากับข้อมูลที่คุณใส่เข้าไป** — template เปล่าอยู่ที่ `.thclaws/templates/` ส่วนข้อมูลจริงของธุรกิจคุณจะถูกสร้างเป็นไฟล์ใน `.thclaws/kms/` ผ่านขั้นตอนด้านล่าง

## ภาพรวม 4 ขั้นตอน

```text
STEP 1 เตรียมข้อมูล (ก่อนเปิด AI)
STEP 2 รัน /setup-business (AI สัมภาษณ์ + สร้างไฟล์ KMS)
STEP 3 สร้างโครงสร้าง workspace + ใส่ไฟล์จริง
STEP 4 ทดลอง workflow แรก แล้วค่อยเปิดงานเสี่ยงขึ้น
```

---

## STEP 1 — เตรียมข้อมูล (ทำก่อนเปิด AI)

ไม่ต้องเตรียมครบก็เริ่มได้ (ตอบ "ยังไม่มี" ได้ ระบบจะบันทึกเป็น TBD) แต่ยิ่งเตรียมครบ setup ยิ่งเร็วและแม่น

### 1.1 ข้อมูลที่ "ต้องมี" (ขาดแล้วระบบใช้งานไม่ได้)

| หมวด | ต้องเตรียม | ตัวอย่าง |
|---|---|---|
| บริษัท | ชื่อบริษัท ประเภทธุรกิจ สินค้า/บริการหลัก | บจก. วีวีซี — ขายส่งอุปกรณ์สปา |
| ลูกค้า | กลุ่มลูกค้าหลัก 2–3 กลุ่ม | โรงแรม, คลินิก, ตัวแทนจำหน่าย |
| การขาย | ราคามาตรฐาน + เงื่อนไขชำระเงิน default | เครดิต 30 วัน มัดจำ 50% |
| การเงิน | จด VAT หรือไม่, วันปิดบัญชีรายเดือน | จด VAT, ปิดทุกวันที่ 5 |

### 1.2 ข้อมูลที่ "ควรมี" (ทำให้ output แม่นขึ้นมาก)

- ส่วนลดสูงสุดที่พนักงาน/AI เสนอได้โดยไม่ต้องถามเจ้าของ (เช่น ≤5% ได้เลย, >5% ต้องอนุมัติ)
- หมวดค่าใช้จ่ายที่ใช้จริง + รหัสบัญชี (ถ้ามีผังบัญชีจากนักบัญชี ยิ่งดี)
- รายชื่อลูกค้า top 3–5 ราย พร้อมผู้ติดต่อและสถานะงานปัจจุบัน
- supplier หลัก + เงื่อนไขซื้อ
- ตัวอย่างอีเมล/ใบเสนอราคาเก่าที่คุณเขียนเอง 2–3 ฉบับ (ให้ AI เลียนโทนภาษา)

### 1.3 ไฟล์ที่ควรรวบรวมไว้ (ถ้ามี — วางใน `workspace/08-Inbox/` แล้ว AI จะอ่านมา pre-fill ให้)

- price list / catalog สินค้า
- company profile หรือ brochure
- ผังบัญชี / รายการหมวดค่าใช้จ่ายจากนักบัญชี
- ใบเสนอราคาเก่า 2–3 ใบ
- bank statement export (CSV) 1 เดือนล่าสุด — ใช้ทดสอบ `/expense-report` ภายหลัง

> ข้อควรระวัง: อย่าเพิ่งใส่ข้อมูลอ่อนไหว (เงินเดือนพนักงาน, ข้อมูลส่วนบุคคลลูกค้าเกินจำเป็น) จนกว่าจะอ่าน `GOVERNANCE.md` และตั้ง permission mode เป็น `ask` แล้ว

---

## STEP 2 — รัน `/setup-business`

1. Copy โฟลเดอร์ framework นี้เป็น working directory ของ agent
2. ตั้ง permission mode เป็น `ask` (ค่า default ของ package นี้)
3. วางไฟล์จาก STEP 1.3 ลง `workspace/08-Inbox/` (ถ้ามี)
4. พิมพ์ `/setup-business`

AI จะสัมภาษณ์ทีละหมวด (5 phase) แล้วสร้างไฟล์เหล่านี้ให้:

| Phase | สิ่งที่ถูกถาม | ไฟล์ที่ได้ | ปลดล็อก workflow |
|---|---|---|---|
| 1 บริษัท | ชื่อ ประเภท สินค้า ช่องทาง ทีม | `.thclaws/kms/business-context.md` | ทุก workflow (ขั้นต่ำ) |
| 2 การเงิน | หมวดค่าใช้จ่าย VAT รอบบัญชี เกณฑ์ review | `.thclaws/kms/finance-rules.md` | `/expense-report`, `/close-month` |
| 3 ราคา | เงื่อนไขมาตรฐาน กติกาส่วนลด | `.thclaws/kms/pricing-policy.md` | `/quotation` |
| 4 โทนภาษา | สไตล์อีเมล/รายงาน คำที่ห้ามใช้ | `.thclaws/kms/tone-of-voice.md` | ทุก output ที่ถึงลูกค้า |
| 5 ลูกค้าหลัก | top 3–5 ราย | `workspace/01-Customers/Active/<name>/customer.md` | `/client-brief`, `/morning-brief` |

กติกา: ตอบ "ไม่แน่ใจ" ได้ — ระบบจะใส่ `TBD` ไว้ให้กลับมาเติม **ห้ามให้ AI เดาข้อมูลธุรกิจแทนคุณ**

จบแล้วจะได้ `workspace/09-Outputs/Reports/setup-readiness_<date>.md` บอกว่า workflow ไหนพร้อมใช้ อะไรยังขาด

---

## STEP 3 — สร้าง workspace + ใส่ไฟล์จริง

`/setup-business` จะเสนอสร้างโครงสร้างให้ (ต้อง approve ก่อน) หรือสร้างเองตาม `WORKSPACE-SETUP.md`:

```text
workspace/01-Customers/  workspace/02-Finance/  workspace/03-Suppliers/  workspace/04-Marketing/  workspace/05-HR/
workspace/06-Operations/  workspace/07-Reports/  workspace/08-Inbox/  workspace/09-Outputs/  workspace/99-Templates/
```

จากนั้นเริ่มใส่ไฟล์จริงขั้นต่ำ:

- `workspace/02-Finance/Receipts/` — ใบเสร็จเดือนล่าสุด (รูปถ่าย/scan ก็ได้)
- `workspace/02-Finance/Bank-Statements/` — statement CSV เดือนล่าสุด
- `workspace/01-Customers/Active/<ชื่อลูกค้า>/` — โฟลเดอร์ลูกค้า top 3–5
- ไฟล์ใหม่ที่ยังไม่รู้จะเก็บไหน → โยนลง `workspace/08-Inbox/` แล้วใช้ `/organize-files`

ตั้งชื่อไฟล์ตามมาตรฐาน: `YYYY-MM-DD_document-type_subject_v1.ext`
(ดูตัวอย่าง workspace ที่ setup เสร็จแล้วได้ใน `examples/sample-workspace/` — เป็น demo data ของธุรกิจสมมติ ใช้อ้างอิง format เท่านั้น ห้ามใช้เป็น workspace จริง)

---

## STEP 4 — ทดลองใช้งาน (ไล่จาก risk ต่ำ → สูง)

| ลำดับ | Command | เงื่อนไขก่อนใช้ | Risk |
|---|---|---|---|
| 1 | `/organize-files` | มีไฟล์ใน `workspace/08-Inbox/` | ต่ำ (เสนอแผนก่อน ย้ายจริงต้อง approve) |
| 2 | `/morning-brief` | มี export อีเมล/ปฏิทินใน `workspace/08-Inbox/` | ต่ำ |
| 3 | `/client-brief` | มีโฟลเดอร์ลูกค้าอย่างน้อย 1 ราย | กลาง |
| 4 | `/quotation` | `pricing-policy.md` ครบ (ไม่มี TBD ใน field วิกฤต) | กลาง |
| 5 | `/expense-report` | `finance-rules.md` ครบ + มีใบเสร็จ | กลาง |
| 6 | `/close-month` | ผ่านข้อ 5 มาแล้วอย่างน้อย 1 เดือน | สูง |

หลังใช้งานจริง 1–2 สัปดาห์ ให้รัน `/review-logs` เพื่อดู pattern และ update KMS — นี่คือวงจรที่ทำให้ระบบแม่นขึ้นเรื่อย ๆ

---

## Checklist ก่อนประกาศว่า "พร้อมใช้งานจริง"

- [ ] `.thclaws/kms/business-context.md` มีข้อมูลจริง (ไม่ใช่ template เปล่า)
- [ ] `.thclaws/kms/finance-rules.md` — หมวดค่าใช้จ่าย + VAT status ครบ
- [ ] `.thclaws/kms/pricing-policy.md` — payment terms + เกณฑ์ส่วนลดครบ
- [ ] `.thclaws/kms/tone-of-voice.md` — อย่างน้อยระบุโทน default
- [ ] โครงสร้าง workspace `01–09` ถูกสร้างแล้ว
- [ ] ลูกค้า top 3–5 มีโฟลเดอร์ + `customer.md`
- [ ] Permission mode = `ask` และ approval gate ทำงาน (ทดสอบโดยสั่งย้ายไฟล์ — ระบบต้องถามก่อน)
- [ ] ทดลอง `/morning-brief` หรือ `/organize-files` สำเร็จ 1 ครั้ง
- [ ] อ่าน `GOVERNANCE.md` แล้วเข้าใจว่างานไหนต้อง approve

## FAQ

**ต้องกรอก template ใน `.thclaws/templates/` ตรง ๆ ไหม?**
ไม่ — ห้ามแก้ไฟล์ template ต้นทาง ให้รัน `/setup-business` (หรือ copy template ไปสร้างไฟล์ใหม่ใน `.thclaws/kms/`)

**ข้อมูลไม่ครบ เริ่มได้ไหม?**
ได้ — เริ่มจาก Phase 1 (บริษัท) หมวดเดียวก็ใช้ `/morning-brief` และ `/organize-files` ได้แล้ว หมวดอื่นค่อยเติม

**ข้อมูลธุรกิจเปลี่ยน ต้องทำยังไง?**
รัน `/setup-business` ซ้ำ (ระบบจะ update เฉพาะหมวดที่เลือก) หรือแก้ไฟล์ใน `.thclaws/kms/` เอง — การเขียนทับต้องผ่าน approval

**BUSINESS_CONTEXT.md ที่ root ต่างจาก kms/business-context.md ยังไง?**
`BUSINESS_CONTEXT.md` คือสรุปย่อที่ agent โหลดทุกครั้ง ส่วน `kms/business-context.md` คือรายละเอียดเต็มที่โหลดเมื่อจำเป็น — `/setup-business` จะช่วย sync สองไฟล์นี้ให้สอดคล้องกัน

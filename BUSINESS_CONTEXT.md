# DEMO DATA — VAVAC SME Business Context

> Workspace ที่ root เป็นข้อมูลสมมติสำหรับสาธิต Framework 1.3.0 เท่านั้น
> Master fixture อยู่ที่ `examples/sample-workspace/` และต้องไม่ถูกแก้ไขจากการรัน Demo

## Business Profile

- Company name: บริษัท ไวแวค อินโนเวชัน จำกัด (VAVAC)
- Business type: สินค้าอุปโภคบริโภค — ขวดน้ำเก็บอุณหภูมิพรีเมียม
- Main products/services: ขวดน้ำ 500ml, 750ml, 1,000ml และบริการสกรีนเลเซอร์สำหรับ Corporate Gifting
- Main customers: ผู้บริโภคสายสุขภาพ/ออฟฟิศ/ฟิตเนส และฝ่ายจัดซื้อองค์กร
- Main channels: Shopee, Lazada, TikTok Shop, เว็บไซต์ และทีมขาย B2B
- Branches/locations: คลังกลาง 1 แห่ง; ที่อยู่และพื้นที่ให้บริการละเอียดเป็น `TBD`
- Monthly revenue range: 1,500,000–2,500,000 บาท (ข้อมูล Demo)
- Key suppliers: เอเชีย สตีล ซัพพลาย, พรีเมียม แพ็คกิ้ง และลาเซอร์ มาร์ค โซลูชัน

## Default Preferences

- Language: Thai
- Currency: THB
- Tone: Corporate Professional for documents; Friendly Business for customer messages
- Report style: concise, executive-first, include action items
- Spreadsheet style: include totals, assumptions, exception rows, and data source notes
- File naming: `YYYY-MM-DD_document-type_subject_v1.ext`

## Safety Rules

- ห้ามลบหรือเขียนทับไฟล์ต้นฉบับ
- ห้ามส่งอีเมลหรือข้อความลูกค้าโดยไม่ขออนุมัติ
- งานการเงิน ภาษี กฎหมาย ให้เป็น draft/checklist เพื่อให้เจ้าของหรือผู้เชี่ยวชาญตรวจ
- ถ้าข้อมูลไม่ครบ ให้แยกเป็น confirmed / missing / assumptions
- ทุกครั้งที่สร้าง output ให้สรุปว่าใช้ข้อมูลจากไหนและควรตรวจอะไรต่อ

## Business Vocabulary

เพิ่มศัพท์เฉพาะของธุรกิจที่ต้องใช้ให้ตรงกัน เช่น:

| Term | Meaning / Preferred Thai |
|---|---|
| SKU | รหัสสินค้า |
| Lead | ลูกค้ามุ่งหวัง |
| Quotation | ใบเสนอราคา |
| PO | ใบสั่งซื้อ |
| AR | ลูกหนี้การค้า |
| AP | เจ้าหนี้การค้า |

## Important Recurring Workflows

- Morning brief ทุกวันทำงาน
- ใบเสนอราคาเมื่อลูกค้าขอราคา
- สรุปค่าใช้จ่ายทุกสัปดาห์
- รายงานยอดขายทุกสัปดาห์
- ปิดบัญชีรายเดือน
- รายงานผู้บริหารรายเดือน

## Demo Periods

- ชุดข้อมูลการเงินและรายงานหลัก: พฤษภาคม 2026
- Morning Brief: 26 มิถุนายน 2026
- ผลลัพธ์ทั้งหมดต้องเป็น draft และเขียนใต้ `workspace/09-Outputs/`

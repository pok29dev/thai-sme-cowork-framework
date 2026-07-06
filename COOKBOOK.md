# SME Owner Workflow Cookbook

## Workflow 1: Morning Brief

### Scenario
เจ้าของกิจการต้องการเริ่มวันด้วยภาพรวมที่ชัดเจนโดยไม่ต้องไล่อ่านอีเมล แชท และปฏิทินเอง

### Example Request

```text
/morning-brief สรุปงานวันนี้ อีเมลสำคัญ นัดหมาย และสิ่งที่ต้องรีบจัดการ
```

### Skill Chain

```text
email-priority-summary
→ message-summary
→ calendar-reader
→ task-prioritizer
→ morning-brief-writer
```

### Output

- today brief
- urgent items
- meeting prep
- suggested first actions

---

## Workflow 2: Client Meeting Flash Brief

### Scenario
ก่อนไปพบลูกค้า เจ้าของต้องการสรุปประวัติลูกค้า สถานะงาน ใบเสนอราคา และโอกาสขายเพิ่ม

### Example Request

```text
/client-brief ลูกค้า ABC เตรียม brief ก่อนเข้าประชุมพรุ่งนี้
```

### Required Inputs

- Customer folder or customer name
- Email/meeting notes if available
- Quotation/invoice history if available

### Skill Chain

```text
customer-context-reader
→ email-summary
→ invoice-status-check
→ opportunity-finder
→ flash-brief-generator
```

### Output

- 1-2 page client brief
- pending issues
- unpaid invoices
- upsell opportunities
- recommended talking points

---

## Workflow 3: Quotation Generator

### Scenario
ต้องการให้เจ้าของหรือพนักงานสร้างใบเสนอราคาที่ format ตรงกันทุกครั้ง

### Example Request

```text
/quotation ลูกค้า ABC ซื้อบริการ maintenance 12 เดือน ราคา 120,000 บาท ส่วนลด 10% ชำระ 50/50
```

### Skill Chain

```text
quotation-input-form
→ pricing-table-builder
→ terms-template-loader
→ quotation-draft-generator
→ customer-email-draft
```

### Output

- quotation draft
- pricing table
- payment terms
- email draft

### Approval

ต้อง review ก่อนส่งลูกค้า

---

## Workflow 4: Expense Report

### Scenario
เจ้าของโยนใบเสร็จและ invoice เข้า folder แล้วให้ AI จัดตารางค่าใช้จ่าย

### Example Request

```text
/expense-report อ่านใบเสร็จใน 02-Finance/Receipts/2026-05 แล้วทำรายงานค่าใช้จ่ายเดือนพฤษภาคม
```

### Skill Chain

```text
receipt-reader
→ expense-field-extractor
→ expense-categorizer
→ exception-flagger
→ expense-report-exporter
```

### Output

- expense table
- category summary
- VAT/tax fields if found
- exception report

---

## Workflow 5: Month-End Close

### Scenario
สิ้นเดือนต้องกระทบยอด statement, invoice, receipts และสร้างรายงานผู้บริหาร

### Example Request

```text
/close-month ปิดบัญชีเดือน 2026-05 จาก bank statement, invoice, receipt ทั้งหมดในโฟลเดอร์ Finance
```

### Skill Chain

```text
read-finance-files
→ reconcile-bank
→ [CHECKPOINT: unmatched ratio/count within threshold? see .thclaws/commands/close-month.md]
→ categorize-expenses
→ supplier-summary
→ generate-pnl-draft
→ variance-report
→ monthly-report
→ owner-summary
```

หาก checkpoint ไม่ผ่าน (unmatched เกิน threshold ใน `.thclaws/settings.json`)
chain จะหยุดที่ reconcile-bank และขอให้เจ้าของเลือกว่าจะแก้ข้อมูลแล้ว re-run
เฉพาะขั้นนั้น หรือดำเนินการต่อโดยติด exception ไว้ — ดูรายละเอียดเต็มใน
`.thclaws/commands/close-month.md`

### Output

- reconciliation report
- expense report
- supplier summary
- P&L draft
- monthly executive summary

### Approval

High risk. ต้องเป็น draft เพื่อให้เจ้าของ/บัญชีตรวจ

---

## Workflow 6: Competitor Scan

### Scenario
เจ้าของอยากติดตามราคา สินค้าใหม่ โปรโมชั่น และ positioning ของคู่แข่ง

### Example Request

```text
/competitor-scan วิเคราะห์คู่แข่ง 5 ราย เทียบกับ price list ของเรา แล้วสรุปโอกาส/ความเสี่ยง
```

### Skill Chain

```text
competitor-data-reader
→ price-positioning-compare
→ change-detection
→ strategic-summary
```

### Output

- competitor table
- positioning map text
- opportunities
- recommended response

---

## Workflow 7: Content-Aware File Organizer

### Scenario
โฟลเดอร์ Downloads หรือ Inbox มีไฟล์ scan จำนวนมาก ต้องแยกตามประเภทและตั้งชื่อใหม่

### Example Request

```text
/organize-files อ่านไฟล์ใน 08-Inbox แล้วเสนอแผนจัดหมวดหมู่และเปลี่ยนชื่อไฟล์
```

### Skill Chain

```text
file-inventory
→ content-classifier
→ rename-plan-generator
→ approval-gate
→ file-operation-log
```

### Output

- file-operation-plan.md
- rename mapping table
- exception list
- operation log

### Approval

ต้องขออนุมัติก่อน move/rename/delete จริง

---

## Workflow 8: Monthly Executive Report

### Scenario
สิ้นเดือน เจ้าของต้องการรายงานผู้บริหารรวมยอดขาย การเงิน operations และประเด็นลูกค้า สำหรับประชุมทีมหรือ investor update

### Example Request

```text
/monthly-report สรุปผลประกอบการเดือน 2026-06 พร้อม KPI เทียบเดือนก่อน
```

### Skill Chain

```text
monthly-report (merges finance-operator output + marketing-operator output)
→ kpi-summarizer
→ variance-comparator
→ cross-check (finance vs marketing consistency)
→ executive-summary-writer
```

### Output

- executive summary
- KPI table
- sales/finance/operations highlights
- risks and issues
- action items

### Approval

Medium/High depending on data. Draft for management review — see `.thclaws/commands/monthly-report.md`.

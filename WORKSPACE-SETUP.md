# Workspace Setup Guide

## Purpose

โครงสร้าง workspace นี้ออกแบบให้เจ้าของ SME ใช้ทำงานซ้ำระยะยาว โดยแยกตามฟังก์ชันธุรกิจและมีพื้นที่สำหรับ input, output, templates และ archive

## Recommended Structure

```text
sme-owner-workspace/
├── BUSINESS_CONTEXT.md
├── 01-Customers/
│   ├── CONTEXT.md
│   ├── Active/
│   ├── Prospects/
│   └── Archive/
├── 02-Finance/
│   ├── CONTEXT.md
│   ├── Invoices-Out/
│   ├── Invoices-In/
│   ├── Bank-Statements/
│   ├── Receipts/
│   └── Reports/
├── 03-Suppliers/
│   ├── CONTEXT.md
│   ├── Active/
│   └── Archive/
├── 04-Marketing/
│   ├── Content/
│   ├── Campaigns/
│   └── Assets/
├── 05-HR/
│   ├── Employees/
│   ├── Payroll/
│   └── Policies/
├── 06-Operations/
│   ├── Inventory/
│   └── Logistics/
├── 07-Reports/
│   ├── Daily/
│   ├── Weekly/
│   ├── Monthly/
│   └── Quarterly/
├── 08-Inbox/
├── 09-Outputs/
└── 99-Templates/
```

## Folder Rules

### 08-Inbox

ใช้สำหรับโยนไฟล์ดิบ เช่น scan, receipt, invoice, export CSV, notes

Rules:

- ห้ามเก็บไฟล์ถาวรใน Inbox
- ทุก workflow ควรย้ายผลลัพธ์ไป `09-Outputs` หรือ folder เฉพาะ
- ถ้า AI จะ move/rename ต้องขออนุมัติก่อน

### 09-Outputs

เก็บผลลัพธ์ที่ AI สร้าง

Recommended subfolders:

```text
09-Outputs/
├── Finance/
├── Customers/
├── Marketing/
├── Reports/
├── Quotations/
└── Logs/
```

### 99-Templates

เก็บ template มาตรฐาน เช่น quotation, report, email, deck outline

## CONTEXT.md Per Folder

แต่ละ folder สำคัญควรมี `CONTEXT.md` เฉพาะ เช่น `02-Finance/CONTEXT.md` เพื่อเป็น business context ระดับโฟลเดอร์

ตัวอย่างสำหรับ Finance:

```markdown
# Finance Folder Instructions

- Treat all finance files as sensitive.
- Do not delete or overwrite source files.
- Use THB.
- Separate confirmed, inferred, and missing numbers.
- Always create exception report for unmatched transactions.
- Reports are draft for owner/accountant review.
```

## Filename Standard

```text
YYYY-MM-DD_document-type_subject_v1.ext
```

Examples:

```text
2026-06-22_quotation_customer-a_v1.md
2026-06-22_monthly-report_2026-05_v1.md
2026-06-22_expense-report_2026-05_v1.csv
```

# Workspace Setup Guide

## Purpose

โครงสร้าง workspace นี้ออกแบบให้เจ้าของ SME ใช้ทำงานซ้ำระยะยาว โดยแยกตามฟังก์ชันธุรกิจและมีพื้นที่สำหรับ input, output, templates และ archive

## Recommended Structure

```text
sme-owner-framework/
├── BUSINESS_CONTEXT.md
├── .thclaws/kms/           # KMS คงที่ตามโครงสร้าง thClaws
└── workspace/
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

## Conceptual → Repository Path Crosswalk

| Concept ในหนังสือ | Path/กลไกใน Framework 1.3.0 | สถานะ |
|---|---|---|
| Approved business context | `BUSINESS_CONTEXT.md`, `.thclaws/kms/`, `workspace/*/CONTEXT.md` | รองรับ |
| Draft context | `.thclaws/templates/` และ `TBD` ที่ owner ต้องยืนยัน | รองรับบางส่วน; template ไม่ใช่ approved context |
| Input received | `workspace/08-Inbox/` หรือ domain source เช่น `workspace/02-Finance/Receipts/` | รองรับ |
| Workflow contracts | `.thclaws/commands/` | canonical |
| Skills | `.thclaws/skills/` | canonical |
| Working/output draft | `workspace/09-Outputs/` | รองรับ แต่ยังไม่มี state folders ครบทุกสถานะ |
| Reviewed/approved/delivered | filename/status metadata + audit/approval logs | รองรับบางส่วน; ไม่มี central lifecycle state machine |
| Logs/tests | `workspace/09-Outputs/Logs/`, `.thclaws/evals/` | รองรับ |
| Archive | `Archive/` ภายใต้แต่ละ domain ตามความจำเป็น | ไม่มี archive กลาง |

Mapping นี้ไม่ใช่ equivalence แบบ 1:1 หนังสืออธิบาย target lifecycle ที่ละเอียดกว่า implementation ปัจจุบัน

## Folder Rules

### workspace/08-Inbox

ใช้สำหรับโยนไฟล์ดิบ เช่น scan, receipt, invoice, export CSV, notes

Rules:

- ห้ามเก็บไฟล์ถาวรใน Inbox
- ทุก workflow ควรย้ายผลลัพธ์ไป `workspace/09-Outputs` หรือ folder เฉพาะ
- ถ้า AI จะ move/rename ต้องขออนุมัติก่อน

### workspace/09-Outputs

เก็บผลลัพธ์ที่ AI สร้าง

ผลลัพธ์ในโฟลเดอร์นี้เป็น draft โดย default สถานะ Reviewed/Approved/Delivered ต้องมี record กำกับ ห้ามอนุมานสถานะจากการที่ไฟล์มีอยู่เพียงอย่างเดียว

Recommended subfolders:

```text
workspace/09-Outputs/
├── Finance/
├── Customers/
├── Marketing/
├── Reports/
├── Quotations/
└── Logs/
```

### workspace/99-Templates

เก็บ template มาตรฐาน เช่น quotation, report, email, deck outline

## CONTEXT.md Per Folder

แต่ละ folder สำคัญควรมี `CONTEXT.md` เฉพาะ เช่น `workspace/02-Finance/CONTEXT.md` เพื่อเป็น business context ระดับโฟลเดอร์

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

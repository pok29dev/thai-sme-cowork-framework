---
description: Extract, categorize, and summarize SME receipts and expenses into a structured report.
skill: expense-report
subagent: finance-operator
risk: high
---

# Command: /expense-report

## Purpose
Extract and summarize expenses from receipts and invoices.

## Inputs

- Folder containing receipt/invoice files
- Reporting period
- Expense category rules

## Canonical Syntax & Discovery

```text
/expense-report <YYYY-MM> [--source receipts=workspace/path]
```

Demo: `/expense-report 2026-05`. Defaults resolve receipt files, finance rules and optional receipt index. Missing receipts/rules blocks; invalid individual receipt becomes an exception row. See `.thclaws/source-discovery.md`.

## Workflow

1. Inventory files.
2. Extract date, vendor, amount, VAT/tax, payment method if available.
3. Categorize expenses.
4. Flag missing or suspicious data.
5. Export expense table and summary.

## Output Contract

- Expense table
- Category summary
- VAT/tax fields if found
- Exception report
- Source file reference

## Risk
Medium/High. Finance report is draft for review.

## Standard Log

After workflow completion, create a summary in `workspace/09-Outputs/Logs/`:

- Inputs used
- Outputs created
- Decisions made
- Exceptions
- Approval status
- Recommended next step

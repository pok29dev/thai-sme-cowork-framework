---
description: Run the month-end close chain (bank reconciliation → expenses → supplier summary → P&L draft → variance → executive summary) with a checkpoint gate.
skill: bank-reconciliation, expense-report, supplier-summary, monthly-report (chained)
subagent: finance-operator (chain owner) + marketing-operator (for monthly-report step)
risk: high
---

# Command: /close-month

## Purpose
Run month-end close workflow for SME owner review.

## Inputs

- Month/period
- Bank statements
- Invoices in/out
- Receipts
- Supplier invoices
- Expense category rules

## Canonical Syntax & Discovery

```text
/close-month <YYYY-MM> [--source role=workspace/path]
```

Demo: `/close-month 2026-05`. Bank, invoices-in/out, receipts and finance rules are required before reconciliation; downstream sales/supplier/inventory sources are optional. See `.thclaws/source-discovery.md`.

## Chain, with an explicit checkpoint (not a blind 8-step run)

This chain used to be a flat list with no stopping condition — if step 2
(bank reconciliation) came back messy, the whole rest of the chain would
still run on shaky data. It now has one mandatory checkpoint:

```text
1. read-finance-files
2. reconcile-bank                         (finance-operator, uses bank-reconciliation skill)
   │
   ├─ CHECKPOINT: unmatched_bank_transactions ratio ≤ unmatched_threshold_pct
   │              AND unmatched count ≤ unmatched_threshold_count
   │              (thresholds in .thclaws/settings.json → close_month)
   │
   ├─ PASS → continue to step 3
   └─ FAIL → STOP the chain here. Do not run steps 3-8 yet.
              Return the reconciliation report + exception list to the
              orchestrator, which presents a Checkpoint message to the owner:
                "กระทบยอดธนาคารมีรายการที่จับคู่ไม่ได้ N รายการ (X%)
                 เกิน threshold — ต้องการให้ (a) แก้ไขข้อมูล/ตอบคำถามเพิ่มเติม
                 แล้ว re-run เฉพาะ reconciliation หรือ (b) ดำเนินการต่อโดยติด
                 exception ไว้ใน P&L draft?"
              On (a): re-run step 2 only, once (cap: 1 round), with the
              owner's clarifications.
              On (b): continue to step 3 with the unmatched items carried
              forward as a labeled exception, never silently dropped.
3. categorize-expenses                    (finance-operator, uses expense-report skill)
4. supplier-summary                       (finance-operator, uses supplier-summary skill)
5. generate-pnl-draft                     (finance-operator)
6. variance-report                        (finance-operator)
7. monthly-report                         (finance-operator + marketing-operator, uses monthly-report skill)
8. owner-summary + exception report       (orchestrator, Standard Log)
```

## Output Contract

- Reconciliation report
- Expense report
- Supplier summary
- P&L draft
- Variance notes
- Executive summary
- Exception list (includes any unmatched items carried forward past the checkpoint)

## Risk
High. Draft only. Accountant/owner review required. Never finalize as an
accounting record — see `GOVERNANCE.md` Finance Rules.

## Standard Log

After workflow completion, create a summary in `workspace/09-Outputs/Logs/`:

- Inputs used
- Outputs created
- Decisions made (including checkpoint outcome: passed / re-run / continued-with-exception)
- Exceptions
- Approval status
- Recommended next step

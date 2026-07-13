---
description: Create the monthly executive report for the SME owner from sales, finance, operations, and customer inputs.
skill: monthly-report
subagent: finance-operator + marketing-operator (orchestrator merges both)
risk: medium-high
---

# Command: /monthly-report

## Purpose
Create monthly executive report for SME owner.

## Inputs

- Month/period
- Sales data
- Finance summary
- Inventory/operation data if available
- Key issues from the month

## Canonical Syntax & Discovery

```text
/monthly-report <YYYY-MM> [--source role=workspace/path]
```

Demo: `/monthly-report 2026-05`. Sales, bank and invoices-out are required; supplier, inventory and campaign evidence are optional and produce `PARTIAL` when absent. See `.thclaws/source-discovery.md`.

## Workflow

1. Load monthly data.
2. Summarize KPI.
3. Identify trends and variance.
4. Summarize customer/operation issues.
5. Recommend next actions.

## Output Contract

- Executive summary
- KPI table
- Sales/finance/operations highlights
- Risks and issues
- Action items

## Risk
Medium/High depending on data. Draft for management review.

## Standard Log

After workflow completion, create a summary in `workspace/09-Outputs/Logs/`:

- Inputs used
- Outputs created
- Decisions made
- Exceptions
- Approval status
- Recommended next step

## Recommended Cadence
Monthly, after `/close-month` completes. See README "Recurring Automation".

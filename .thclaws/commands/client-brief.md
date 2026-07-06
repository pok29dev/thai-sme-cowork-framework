---
description: Prepare a 1-2 page flash brief before meeting a customer.
skill: client-brief
subagent: customer-success-operator
risk: medium
---

# Command: /client-brief

## Purpose
Prepare a 1-2 page flash brief before meeting a customer.

## Inputs

- Customer name or folder
- Meeting objective
- Latest email/notes/quotation/invoice if available

## Ask If Missing

1. ลูกค้าชื่ออะไร?
2. วัตถุประสงค์การพบครั้งนี้คืออะไร?
3. ต้องการเน้นขายเพิ่ม แก้ปัญหา หรือ follow-up งานเดิม?

## Workflow

1. Load customer context.
2. Summarize relationship and current status.
3. Identify pending issues and unpaid invoices.
4. Identify opportunity or risk.
5. Draft talking points.

## Output Contract

- Customer snapshot
- Current projects/orders
- Pending issues
- Payment/invoice status if available
- Opportunities
- Suggested talking points
- Questions to ask

## Risk
Medium. Do not expose internal notes externally without review.

## Standard Log

After workflow completion, create a summary in `09-Outputs/Logs/`:

- Inputs used
- Outputs created
- Decisions made
- Exceptions
- Approval status
- Recommended next step

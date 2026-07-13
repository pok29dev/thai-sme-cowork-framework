---
description: Create a Thai quotation draft and customer email draft using standard pricing and terms.
skill: quotation-generator
subagent: finance-operator
risk: medium-high
---

# Command: /quotation

## Purpose
Create quotation draft using standard pricing and terms.

## Inputs

- Customer name
- Product/service
- Quantity
- Unit price
- Discount
- Payment terms
- Delivery/implementation terms
- Validity period

## Canonical Syntax & Discovery

```text
/quotation <customer-slug> <SKU> <quantity> <YYYY-MM-DD> [--print-colors N] [--discount-request PCT] [--source role=workspace/path]
```

Demo: `/quotation amara-corp VVC-S-BLK 200 2026-06-26 --print-colors 1`. Required roles: customer, product price, pricing policy, finance rules and template. VAT `TBD` blocks external use. See `.thclaws/source-discovery.md`.

## Form Questions

1. ลูกค้าชื่ออะไร?
2. สินค้า/บริการที่เสนอคืออะไร?
3. จำนวนและราคาต่อหน่วยเท่าไร?
4. มีส่วนลดหรือไม่?
5. เงื่อนไขชำระเงิน/ส่งมอบเป็นอย่างไร?

## Workflow

1. Validate input completeness.
2. Load pricing policy and quotation template.
3. Create quotation table.
4. Add terms, scope, exclusions, validity.
5. Draft email for sending quotation.
6. Ask approval before sending.

## Output Contract

- Quotation draft
- Pricing table
- Scope and exclusions
- Payment terms
- Validity
- Draft email

## Risk
Medium/High. Sending requires an approval-ledger record (`.thclaws/hooks/approval-gate.md`); enforced by the `approval_gate.py` hook, not just an instruction.

## Standard Log

After workflow completion, create a summary in `workspace/09-Outputs/Logs/`:

- Inputs used
- Outputs created
- Decisions made
- Exceptions
- Approval status
- Recommended next step

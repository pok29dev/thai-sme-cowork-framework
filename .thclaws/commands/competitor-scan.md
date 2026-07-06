---
description: Compare competitors against SME pricing/positioning and summarize strategic implications.
skill: competitor-scan
subagent: marketing-operator
risk: medium
---

# Command: /competitor-scan

## Purpose
Compare competitors against the SME business positioning, price, and offer.

## Inputs

- Competitor list
- Our price list
- Our positioning or offer document
- Specific questions if any

## Workflow

1. Gather competitor data from provided sources.
2. Extract price, offer, positioning, promotion, content angle.
3. Compare against our offer.
4. Identify changes, risks, and opportunities.
5. Recommend response options.

## Output Contract

- Competitor comparison table
- Key changes
- Risk/opportunity summary
- Recommended actions

## Risk
Medium. Market data may be incomplete; cite/source when possible.

## Standard Log

After workflow completion, create a summary in `09-Outputs/Logs/`:

- Inputs used
- Outputs created
- Decisions made
- Exceptions
- Approval status
- Recommended next step

## Recommended Cadence
Weekly. See README "Recurring Automation" to run this on a schedule.

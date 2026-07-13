---
name: monthly-report
category: thai-business
version: 1.0.0
description: Create monthly executive report for SME owner from sales, finance, operations, and customer inputs.
risk_level: medium
output_type: markdown, pptx-outline, xlsx-schema
---

# Monthly Report Skill

## Purpose
Create executive monthly report for business owner decision-making.

## Use When
- User asks for monthly report
- User wants sales/finance/operations summary
- User wants management meeting material

## Required Inputs
- Reporting month
- Sales data
- Finance summary
- Operations/inventory data if available
- Key issues

## Workflow
0. Require the `monthly-report` discovery manifest; required-role failure blocks and optional-role failure produces a labeled partial section.
1. Summarize KPI.
2. Compare with previous period or target if available.
3. Identify key changes.
4. Summarize customer/operation issues.
5. **Cross-check** — this skill merges outputs from `finance-operator` (numbers) and `marketing-operator` (competitor/market notes). Verify the two sets don't contradict each other (e.g. a "revenue up" claim vs a competitor threat noted as severe) before merging into one narrative; if data sources disagree, present both and flag the discrepancy rather than picking one silently.
6. Recommend action items.

## Output Contract
- Executive summary
- KPI table
- Sales highlights
- Finance highlights
- Operations highlights
- Risks
- Action items

## Quality Checklist
- Executive-first
- Specific numbers if available
- Separate assumptions
- Clear next actions

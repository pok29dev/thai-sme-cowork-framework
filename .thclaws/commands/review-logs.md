---
description: Weekly improvement-loop review — read recent workflow logs, find recurring patterns, propose KMS/BUSINESS_CONTEXT updates for approval.
skill: review-logs
subagent: none (orchestrator runs this directly)
risk: medium
---

# Command: /review-logs

## Purpose
Turn the "recommended next step" notes buried in every workflow's Standard
Log into an actual periodic review, instead of letting them accumulate
unread in `workspace/09-Outputs/Logs/`.

## Inputs

- Date range, default last 7 days

## Workflow

1. Collect Standard Logs in range.
2. Find patterns recurring ≥3 times.
3. Draft up to 5 proposed diffs against `BUSINESS_CONTEXT.md` / `.thclaws/kms/*.md`.
4. Present diffs for approval — do not edit files yet.
5. Apply only approved diffs; log this run.

## Output Contract

- `workspace/09-Outputs/Reports/improvement-review_<date>.md` containing patterns found, proposed diffs, and approval status.

## Risk
Medium. Read-only analysis; proposed KMS edits require approval before being applied (see `.thclaws/hooks/approval-gate.md` — `action_type: file_overwrite` covers editing an existing KMS file).

## Standard Log

After workflow completion, create a summary in `workspace/09-Outputs/Logs/`:

- Inputs used (log files reviewed)
- Outputs created
- Decisions made
- Exceptions
- Approval status
- Recommended next step

## Recommended Cadence
Weekly. See README "Recurring Automation".

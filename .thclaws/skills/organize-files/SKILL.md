---
name: organize-files
category: thai-operations
version: 1.0.0
description: Classify, rename, and organize files based on content with approval gate.
risk_level: high
output_type: markdown, csv
---

# Organize Files Skill

## Purpose
Create safe content-aware file organization plan.

## Use When
- User wants to organize Downloads/Inbox/scanned files
- User wants to rename or move many files
- User wants to archive old project folders

## Required Inputs
- Source folder
- Target folder structure
- Rename rules

## Workflow
1. Inventory files.
2. Read metadata/content where possible.
3. Classify file type; low-confidence items go to the exception list instead of a forced guess.
4. Propose new path and filename.
5. Create mapping table.
6. Ask approval (Approval Gate message — see `.thclaws/hooks/approval-gate.md`).
7. **Wait for the approval-ledger record.** The move/rename tool call is structurally blocked by the `approval_gate.py` PreToolUse hook until a matching `file_move`/`file_rename` record exists in `09-Outputs/Logs/approvals.json`. Do not attempt the operation before that record is written.
8. Execute only the approved subset of the mapping table. If the user amends or rejects part of it, redo steps 4–6 for that subset only (cap: 1 round) rather than re-planning everything.
9. Create log.

## Output Contract
- file inventory
- proposed classification
- rename/move mapping
- exception list
- operation log

## Risk Control
- Do not execute without approval — enforced by the approval-gate hook, not just instruction.
- Never delete source files by default.

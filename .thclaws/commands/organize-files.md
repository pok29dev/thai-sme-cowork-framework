---
description: Organize messy folders by reading file content and proposing a classification/rename/move plan.
skill: organize-files
subagent: ops-file-manager
risk: high
---

# Command: /organize-files

## Purpose
Organize messy folders by reading file content and proposing classification, rename, and move plan.

## Inputs

- Source folder
- Target folder structure
- Rename format
- Whether to execute after approval

## Canonical Syntax & Discovery

```text
/organize-files --plan-only [--source inbox=workspace/path]
```

Default source is direct files under `workspace/08-Inbox/` excluding `CONTEXT.md`. Empty Inbox returns `NO_OP`. Demo command never executes file changes; execution remains a separate approval-gated step. See `.thclaws/source-discovery.md`.

## Workflow

1. Inventory files.
2. Classify by content.
3. Propose target folder and new filename.
4. Create mapping table.
5. Ask approval.
6. Execute only after approval.
7. Create operation log.

## Output Contract

- file-operation-plan.md
- mapping table: old path → proposed path
- exceptions
- operation log

## Risk
Medium/High. File operations require an approval-ledger record (`.thclaws/hooks/approval-gate.md`); the actual move/rename is structurally blocked by the `approval_gate.py` hook until that record exists.

## Standard Log

After workflow completion, create a summary in `workspace/09-Outputs/Logs/`:

- Inputs used
- Outputs created
- Decisions made
- Exceptions
- Approval status
- Recommended next step

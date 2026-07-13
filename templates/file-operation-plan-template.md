# File Operation Plan

## Objective

{{objective}}

## Source Folder

{{source_folder}}

## Proposed Rules

- Classification:
- Rename format:
- Target folders:

## Mapping Table

| No. | Current Path | Detected Type | Proposed Path | Confidence | Notes |
|---:|---|---|---|---:|---|

## Exceptions

| File | Reason | Suggested Action |
|---|---|---|

## Machine-Readable Plan (required for verification)

สร้าง `plan.json` คู่กับตารางด้านบนเสมอ — ใช้โดย `verify_file_plan.py` (`--pre` ก่อนทำ / `--post` หลังทำ):

```json
{
  "operations": [
    {"op": "move", "old": "workspace/08-Inbox/a.pdf", "new": "workspace/03-Suppliers/a.pdf", "approved": false}
  ]
}
```

## Approval

No file operation should be executed until approval is received —
the owner must run `approve.py` in their own terminal (hook-enforced),
then mark the approved rows `"approved": true` in `plan.json` and run the pre-check.

# Approval Gate Pattern

This is now enforced by a real PreToolUse hook, not just a convention the model
has to remember. The hook script is `.thclaws/hooks/scripts/approval_gate.py`,
wired in `.thclaws/settings.json`. It blocks `Bash` (rm/mv/bulk/send patterns)
and `Write`/`Edit` (overwrite outside `09-Outputs/`) unless a matching approval
record exists — see the script's docstring for the exact matching rules.

## Trigger Conditions

- external send
- file move/rename/delete/overwrite
- bulk operation
- finance/legal/tax/HR finalization
- customer personal data processing

## Approval Message

```markdown
## Approval Required

I need approval before continuing.

Action:
Files/Data affected:
Risk level:
Why approval is needed:
Expected result:
Rollback plan:

Please reply `approve` or `cancel`.
```

## After Approval — Write the Approval Record (required)

The hook will physically block the action unless this step happens first.
After the user replies `approve`, append a record to
`09-Outputs/Logs/approvals.json` (create the file with `[]` if it doesn't
exist yet) before retrying the tool call:

```json
{
  "action_type": "file_move",
  "path_prefix": "08-Inbox/",
  "approved_at": "2026-07-03T09:00:00Z",
  "note": "Approved by owner in chat — organize-files run",
  "consumed": false
}
```

`action_type` must be one of: `file_delete`, `file_move`, `bulk_file_operation`,
`send_external_email`, `file_overwrite`. `path_prefix` scopes the approval to a
folder (use `"*"` only for genuinely unscoped approvals — avoid this by default).
The hook marks the record `consumed: true` after it is used once, so a fresh
approval is required for each new batch of actions.

## After Approval — Execution Loop

1. Retry the tool call (now unblocked by the ledger).
2. If the hook still blocks it, the action didn't match the recorded
   `action_type`/`path_prefix` — re-check the record, don't loop blindly.
3. Execute only approved scope.
4. Create operation log in `09-Outputs/Logs/`.
5. Report exceptions.

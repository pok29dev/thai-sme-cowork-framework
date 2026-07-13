# Approval Gate Pattern (v2)

Enforced by a real PreToolUse hook — `.thclaws/hooks/scripts/approval_gate.py`,
wired in `.thclaws/settings.json` (matcher: `Bash|Write|Edit|mcp__.*`).

v2 policy summary:

- **Default-deny Bash** — each command segment must be a read-only allowlisted
  command, write only inside `workspace/09-Outputs/`, or carry an approval. Inline
  interpreters (`python -c`, `bash -c`, `eval`, ...) need `opaque_execution`.
- **MCP coverage** — `mcp__*` tools with send/write verbs need approval
  (`send_external_email` / `mcp_write_action`); unknown verbs are treated as writes.
- **Owner-only ledger** — the ledger lives at `.thclaws/approvals/approvals.json`.
  The agent can NEVER write it: every tool call touching `.thclaws/approvals/`
  or the gate scripts is hard-blocked with no approvable path. Only the owner,
  in their own terminal, grants approvals via `approve.py`.
- **TTL + single use** — records expire (default 15 min) and are consumed on
  first use. Records without `expires_at` are rejected.

## Trigger Conditions

- external send (Bash mail patterns AND mcp send/message/post tools)
- file move/rename/delete/overwrite outside `workspace/09-Outputs/`
- bulk operation
- opaque execution (inline interpreter code)
- finance/legal/tax/HR finalization
- customer personal data processing (including PII findings from `pii_scan.py`)

## Approval Message (agent → owner)

```markdown
## Approval Required

I need approval before continuing.

Action:
Files/Data affected:
Risk level:
Why approval is needed:
Expected result:
Rollback plan:

To approve, run this in YOUR terminal (not something I can do for you):
python3 .thclaws/hooks/scripts/approve.py <action_type> --path-prefix <scope> --note "<reason>"
```

`<action_type>` is one of: `file_delete`, `file_move`, `file_overwrite`,
`bulk_file_operation`, `send_external_email`, `opaque_execution`,
`mcp_write_action`. `--path-prefix` scopes the approval to a folder or command
substring (`'*'` requires an extra interactive confirmation — avoid it).

## After Approval — Execution Loop

1. Owner runs `approve.py` → a scoped record with TTL lands in the ledger.
2. Agent retries the tool call; the hook matches, consumes the record, allows.
3. If still blocked: the action didn't match `action_type`/`path_prefix`, or
   the record expired — re-check with the owner; don't loop blindly.
4. Execute only approved scope; for file plans run
   `verify_file_plan.py --pre` before and `--post` after.
5. Create operation log in `workspace/09-Outputs/Logs/`; report exceptions.

## Known Residual Risks (documented, not hidden)

- Bash classification is static string analysis — a determined prompt-injected
  agent may still find creative encodings; `permission_mode: ask` plus the
  default-deny allowlist keeps the surface small, not zero.
- MCP verb classification is name-based; audit new connectors before enabling
  them in `mcp.json`.

# Canonical Command Source Discovery

Machine-readable profiles: `.thclaws/discovery-profiles.json`  
Read-only resolver: `.thclaws/hooks/scripts/resolve_command_sources.py`

## Default behavior

Canonical commands accept business parameters, not folder paths. The orchestrator resolves default sources from the workspace profile, emits a discovery manifest with role/path/hash, then passes only selected sources to the skill/subagent.

## Explicit override

```text
--source role=workspace/path
```

- Repeatable for different roles; duplicate/unknown roles are invalid.
- Replaces the default selection for that role only.
- Override paths must be repository-relative and remain under `workspace/`.
- Files/directories are expanded deterministically and sorted.
- Single-file roles accept one file only; collection roles may accept a directory and retain the selector's file-extension contract.
- No shell glob syntax, symlinks or path traversal.
- Required role missing/ambiguous → `BLOCKED_SOURCE_DISCOVERY`.
- Optional role missing → `PARTIAL`; never zero-fill or invent facts.
- Every selected file includes SHA-256 evidence.
- Before reading/summarizing, rerun the same resolver invocation with `--verify-manifest <saved.json>`; changed selection/hash returns `BLOCKED_SOURCE_CHANGED` (retry at most once).

Morning Brief uses its stricter exact-cutoff resolver/profile. All other Demo commands use the generic resolver above.

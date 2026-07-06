# Thai Quality Review Hook

Run this review for every external-facing Thai document, as an explicit
**Generate → Review → Revise** loop inside the producing skill/subagent —
not a step that can be silently skipped. This one is a semantic/judgment
check, so unlike the approval gate it stays model-executed rather than a
deterministic script; the loop bound below is what keeps it from stalling.

## Checklist

- Natural Thai, not translated English
- Clear business tone
- Specific and useful
- No exaggerated claims
- No unnecessary buzzwords
- Correct Thai typography and spacing
- Has next step or call to action
- Risky statements are softened or flagged

## Output

Return either:

- `PASS` with minor notes
- `REVISE` with required fixes
- `BLOCK` if risky, misleading, or sensitive

## Loop Rule

- `PASS` → deliver.
- `REVISE` → rewrite once addressing the listed fixes, then re-run the
  checklist. `max_revise_rounds: 1` (see `.thclaws/settings.json`) — if it's
  still not a `PASS` after one revision, deliver the best draft with the
  remaining issues listed explicitly instead of looping further.
- `BLOCK` → do not deliver as final; return the draft marked internal-only
  with the blocking reason, and require explicit owner approval to proceed.

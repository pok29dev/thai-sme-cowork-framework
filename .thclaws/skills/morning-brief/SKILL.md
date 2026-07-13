---
name: morning-brief
category: thai-sme-owner
version: 1.1.0
description: Create daily SME owner brief from messages, emails, calendar, and task notes.
risk_level: medium
output_type: markdown
---

# Morning Brief Skill

## Purpose
Create a concise morning brief for the SME owner.

## Use When
- User asks for daily summary
- User asks what to focus on today
- User asks to summarize email/calendar/messages

## Required Inputs
- Date (`YYYY-MM-DD`; default today)
- Cut-off (`HH:MM`; default 08:30 Asia/Bangkok)
- Source locations/connectors are normally auto-discovered; user supplies them only when discovery fails

## Source Discovery

1. Parse `/morning-brief [date] [cutoff]` and reject ambiguous formats.
2. Load relevant business/folder context before searching.
3. Demo profile resolves exact filenames for calendar, tasks and email snapshot under `workspace/08-Inbox/`.
4. Exact required-source miss/duplicate/unreadable → `BLOCKED_SOURCE_DISCOVERY`; never use the full-day export as fallback.
5. Production connectors may use latest `<=` cut-off only under an explicit connector profile.
6. Record selected/excluded sources, hashes, timestamps, freshness and missing categories.
7. Local Demo may use `.thclaws/hooks/scripts/resolve_morning_brief_sources.py` for deterministic read-only resolution.

## Workflow
1. Resolve request and discover sources.
2. Read selected sources only.
3. Identify urgent and important items.
4. Group by customer, finance, operations, sales, and admin.
5. Summarize meetings and prep notes.
6. Suggest top 3 actions.
7. **Completeness check** — confirm every selected source produced at least one bucketed item or an explicit "nothing urgent" note; a source that was read but silently dropped is a bug, not a clean brief.
8. Verify no excluded/post-cut-off source contributed a claim.

## Output Contract
- Today snapshot
- Urgent items
- Meetings
- Follow-ups
- Top 3 actions
- Risks/blockers
- Resolved Request/Sources
- Source health, exclusions and missing categories
- Draft/Partial status and owner-review marker

## Quality Checklist
- Short enough to read in 5 minutes
- No unnecessary detail
- Clear priority
- Sensitive data minimized

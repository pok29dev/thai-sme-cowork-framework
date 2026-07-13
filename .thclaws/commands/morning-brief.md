---
description: Create a concise daily brief for the SME owner from email, chat, calendar, and task notes.
skill: morning-brief
subagent: none (orchestrator runs discovery directly; Medium risk because private communications may be read)
risk: medium
---

# Command: /morning-brief

## Purpose
Create a concise daily brief for the SME owner.

## Inputs

- Positional syntax: `/morning-brief [YYYY-MM-DD] [HH:MM]`
- Date, default today in `Asia/Bangkok`
- Cut-off, default `08:30`
- Sources are discovered automatically from approved connectors or local workspace
- Priority rules if any

### Example

```text
/morning-brief 2026-06-26 08:30
```

Resolved request:

```yaml
date: 2026-06-26
cutoff: 08:30
timezone: Asia/Bangkok
mode: draft
risk: medium
source_discovery: automatic
```

### Positional Validation

- Date must be ISO `YYYY-MM-DD`; invalid/ambiguous date → ask once, do not guess
- Cut-off must be 24-hour `HH:MM`; invalid time → ask once
- A third positional value is invalid unless it is an explicitly supported flag
- Omitted date/time use declared defaults and must be shown in Resolved Request

## Source Discovery Contract

1. Load `BUSINESS_CONTEXT.md`, relevant `.thclaws/kms/` and `workspace/08-Inbox/CONTEXT.md`.
2. Search approved source roots for files/records matching the requested date; local Demo root is `workspace/08-Inbox/`.
3. Demo profile `vavac-demo-exact-v1` requires exactly `<date>_calendar.md`, `<date>_tasks-notes.md` and `<date>_emails-cutoff-<HHMM>.md`.
4. The Demo profile is exact-cutoff only. Missing, duplicate, unreadable or ambiguous required source → `BLOCKED_SOURCE_DISCOVERY`; never fall back to a full-day export.
5. Connected production profiles may use latest snapshot `<=` cut-off only when the connector contract defines authority/tie-break rules. Record every exclusion reason.
6. Never infer a snapshot time from file modification time when content/filename lacks trusted timestamp metadata; mark freshness `UNKNOWN`.
7. Demo required-source failure blocks. For a production profile, only categories explicitly declared optional may produce `PARTIAL`.
8. Before summarizing, emit a Resolved Sources record: selected files/connectors, snapshot/freshness, exclusions and missing categories.
9. For local Demo resolution, use read-only helper `.thclaws/hooks/scripts/resolve_morning_brief_sources.py <date> <cutoff>`.
10. Verify selected source hashes immediately before summarizing; one mutation retry is allowed, then return `BLOCKED_SOURCE_CHANGED`.

## Ask If Missing

Ask only if parsing is ambiguous or a non-Demo profile has no configured source root. A complete Demo syntax with missing required files returns structured `BLOCKED_SOURCE_DISCOVERY` instead of asking the user to choose files:

1. ไม่พบ source ที่ตรงวันที่/cut-off ต้องการให้ค้นใน path หรือ connector ใด?
2. มีงาน/ลูกค้ารายใดที่ต้องเน้นเป็นพิเศษไหม?

## Workflow

1. Parse positional date/cut-off and show Resolved Request.
2. Discover/classify/select sources using the Source Discovery Contract.
3. Show Resolved Sources and excluded/missing sources.
4. Read selected messages/email/calendar/task notes only.
5. Identify urgent, important, waiting, and low-priority items.
6. Prepare meeting prep notes.
7. Suggest top 3 first actions.
8. Save draft to `workspace/09-Outputs/Reports/<date>_morning-brief_v1.md`; if that path exists, increment to v2/v3 and never overwrite.

## Output Contract

- Summary of today
- Urgent items
- Meetings and prep notes
- Follow-ups
- Suggested first 3 actions
- Risks / blockers
- Resolved Request and Resolved Sources
- Source Health, exclusions and missing categories
- Status `DRAFT` or `PARTIAL`; owner review required

## Risk
Medium if using private communications. Draft/read-only only.

## Standard Log

After workflow completion, create a summary in `workspace/09-Outputs/Logs/`:

- Inputs used
- Outputs created
- Decisions made
- Exceptions
- Approval status
- Recommended next step

## Recommended Cadence
Daily, morning. See README "Recurring Automation" to run this on a schedule.

---
description: Create a concise daily brief for the SME owner from email, chat, calendar, and task notes.
skill: morning-brief
subagent: none (orchestrator runs this directly — low risk)
risk: medium
---

# Command: /morning-brief

## Purpose
Create a concise daily brief for the SME owner.

## Inputs

- Date or period, default today
- Sources: Gmail, Slack/LINE notes, calendar, task list, local notes
- Priority rules if any

## Ask If Missing

Ask only if source is unclear:

1. ต้องการสรุปจากแหล่งใดบ้าง?
2. มีงาน/ลูกค้ารายใดที่ต้องเน้นเป็นพิเศษไหม?

## Workflow

1. Read messages/email/calendar/task notes.
2. Identify urgent, important, waiting, and low-priority items.
3. Prepare meeting prep notes.
4. Suggest top 3 first actions.
5. Save brief to daily report folder.

## Output Contract

- Summary of today
- Urgent items
- Meetings and prep notes
- Follow-ups
- Suggested first 3 actions
- Risks / blockers

## Risk
Medium if using private communications. Draft/read-only only.

## Standard Log

After workflow completion, create a summary in `09-Outputs/Logs/`:

- Inputs used
- Outputs created
- Decisions made
- Exceptions
- Approval status
- Recommended next step

## Recommended Cadence
Daily, morning. See README "Recurring Automation" to run this on a schedule.

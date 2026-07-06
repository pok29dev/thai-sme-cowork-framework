---
name: morning-brief
category: thai-sme-owner
version: 1.0.0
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
- Date/period
- Source locations or connectors

## Workflow
1. Read relevant sources.
2. Identify urgent and important items.
3. Group by customer, finance, operations, sales, and admin.
4. Summarize meetings and prep notes.
5. Suggest top 3 actions.
6. **Completeness check** — confirm every source read in step 1 produced at least one bucketed item or an explicit "nothing urgent" note; a source that was read but silently dropped is a bug, not a clean brief.

## Output Contract
- Today snapshot
- Urgent items
- Meetings
- Follow-ups
- Top 3 actions
- Risks/blockers

## Quality Checklist
- Short enough to read in 5 minutes
- No unnecessary detail
- Clear priority
- Sensitive data minimized

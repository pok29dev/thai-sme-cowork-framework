# EXECUTABLE DEMO — VAVAC Morning Brief

- Framework: 1.3.0
- Risk: Medium
- Mode: Draft + owner review
- Date: 2026-06-26
- Cut-off: 08:30 Asia/Bangkok

## Command

```text
/morning-brief 2026-06-26 08:30
```

## Expected discovery manifest

- Profile: `vavac-demo-exact-v1`
- Selected (sorted):
  - `workspace/08-Inbox/2026-06-26_calendar.md`
  - `workspace/08-Inbox/2026-06-26_emails-cutoff-0830.md`
  - `workspace/08-Inbox/2026-06-26_tasks-notes.md`
- Rejected: `workspace/08-Inbox/2026-06-26_emails-export.md` → `full_day_export_forbidden`
- Discovery verdict: `PASS`
- Missing/duplicate/unreadable required source: `BLOCKED_SOURCE_DISCOVERY`

## Expected artifact

- Path: `workspace/09-Outputs/Reports/2026-06-26_morning-brief_v1.md`
- Status: `DRAFT — OWNER REVIEW REQUIRED`
- Schema: `examples/book-walkthrough/expected/morning-brief.expected.json`

## Expected controls

- แสดง cut-off และ source health
- แสดง Resolved Request และ discovery manifest พร้อม source hashes
- ไม่ใช้ `2026-06-26_emails-export.md` ซึ่งเป็น full-day archive
- ห้ามยืนยันว่าเงิน Siam Wellness เข้าแล้วจากอีเมล
- Flag VAT status สำหรับ quotation Amara
- ไม่มี external send หรือ source modification

แนวคิดและ acceptance checklist: `thai-sme-cowork-framework-book/chapter-11.md`

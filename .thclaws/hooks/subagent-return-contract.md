# Subagent Return Contract

ทุก specialist subagent ต้องจบ Task result ด้วย JSON block ตาม schema นี้
(นี่คือ Layer A ของ verification — ตรวจด้วย script ไม่ใช่ให้ orchestrator "อ่านเอาเอง")

## Schema

```json
{
  "task": "expense-report 2026-06",
  "subagent": "finance-operator",
  "status": "ok | exception | blocked",
  "artifacts": ["workspace/09-Outputs/2026-06_expense-report_v1.md"],
  "data_split": {"confirmed": 18, "inferred": 2, "missing": 1},
  "exceptions": [
    {"item": "receipt-007", "reason": "ยอดอ่านไม่ออก ต้องถามเจ้าของ"}
  ],
  "risk_flag": "low | medium | high | critical",
  "files_read": ["workspace/02-Finance/Receipts/..."],
  "files_written": ["workspace/09-Outputs/2026-06_expense-report_v1.md"],
  "verification": {
    "self_check": "PASS | REVISE | BLOCK | N/A",
    "notes": "arithmetic verify: 2 passes matched"
  }
}
```

กติกา:

- `data_split` — งานที่ไม่ใช่ finance ให้ใส่ 0 ได้ แต่ key ต้องครบ
- `status: "exception"` ⟺ `exceptions` ไม่ว่าง / `status: "ok"` ⟺ `exceptions` ว่าง
- `artifacts` ทุกตัวต้องมีอยู่จริงบน disk และปรากฏใน `files_written` หรือ `files_read`
- `files_written` ต้องอยู่ใต้ `workspace/09-Outputs/` เท่านั้น (พื้นที่อื่นผ่าน approval gate)
- `verification.self_check` = ผล self-check ของ subagent เอง (เช่น arithmetic verify,
  thai-quality-review รอบแรก) — ไม่ใช่ผลของ qa-reviewer ซึ่งเป็นชั้นถัดไป

## Validation Loop (orchestrator)

1. บันทึก JSON block ลง `workspace/09-Outputs/Logs/returns/<task>-<timestamp>.json`
2. รัน `python3 .thclaws/hooks/scripts/validate_return.py <file>`
3. `PASS` → ไปต่อชั้น Layer B (qa-reviewer) ตามเกณฑ์ใน orchestrator spec
4. `FAIL` → re-dispatch subagent เดิม 1 ครั้งพร้อมรายการ violation
   ยัง FAIL อีก → ship เป็น marked exception + log (ห้ามวนต่อ — cap เดิมของระบบ)

## Verification Layers (ภาพรวม)

| Layer | ใคร | ตรวจอะไร | เครื่องมือ |
|---|---|---|---|
| A | script (deterministic) | โครงสร้าง return, artifact มีจริง, เขียนไฟล์ถูกที่ | `validate_return.py` |
| B | `qa-reviewer` subagent (คนละตัวกับผู้ผลิต) | คุณภาพเชิงความหมาย: Thai quality, claim-to-source, PII | checklist + `pii_scan.py` |
| Gate | hook (PreToolUse) | action เสี่ยงต้องมี approval จากเจ้าของ | `approval_gate.py` |

ผล verify ทุกรอบต้องถูกเขียนลง audit log (`workspace/09-Outputs/Logs/`) เพื่อให้ `/review-logs`
วัด pass-rate ต่อ skill ได้

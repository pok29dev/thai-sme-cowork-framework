# Approvals Ledger (owner-only area)

`approvals.json` ในโฟลเดอร์นี้คือ approval ledger ที่ hook `approval_gate.py` ใช้ตัดสินใจ allow/block

กฎเหล็ก:

- **Agent ห้ามเขียนโฟลเดอร์นี้เด็ดขาด** — hook hard-block ทุก tool call ที่แตะ `.thclaws/approvals/` โดยไม่มีข้อยกเว้น (อุดช่อง self-approve)
- เจ้าของเป็นคนอนุมัติเองผ่าน terminal ของตัวเอง:
  `python3 .thclaws/hooks/scripts/approve.py <action_type> --path-prefix <scope> --note "<เหตุผล>"`
- ทุก record มี TTL (default 15 นาที) และถูก mark `consumed` เมื่อใช้ครั้งแรก
- ดู/ยกเลิก: `approve.py --list` / `approve.py --revoke <id>`

ห้ามย้ายไฟล์นี้ไปไว้ใน `workspace/09-Outputs/` (พื้นที่ที่ agent เขียนได้เสมอ) — นั่นคือช่องโหว่เดิมของ v1

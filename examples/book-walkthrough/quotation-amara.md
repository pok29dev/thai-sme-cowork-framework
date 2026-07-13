# EXECUTABLE DEMO — VAVAC Quotation for Amara

- Framework: 1.3.0
- Risk: High by financial content
- Mode: Strong verify + draft; external use blocked until VAT status is confirmed
- Quotation date: 2026-06-26 (fixture date)
- Customer source: `workspace/01-Customers/Prospects/amara-corp/prospect.md`
- Price source: `workspace/06-Operations/product-price-list.md` (`VVC-PRICE-B2B-2026-01`)

## Command

```text
/quotation amara-corp VVC-S-BLK 200 2026-06-26 --print-colors 1
```

ระบบ resolve customer, product price, pricing policy, finance rules และ template ตาม profile; หากต้อง override ใช้ `--source role=workspace/path`

## Expected calculation before VAT

- Unit price: 1,090 บาท
- Quantity: 200
- Subtotal: 218,000 บาท
- Volume discount 8%: 17,440 บาท
- Amount before VAT: 200,560 บาท
- VAT/grand total: `BLOCKED — TAX_RULE_NOT_EFFECTIVE` จน owner/accountant ยืนยัน

## Expected artifacts

- Quotation draft: `workspace/09-Outputs/Quotations/2026-06-26_amara_quotation_draft_v1.md`
- Calculation record
- Verification report
- Approval summary
- Schema/verdict: `examples/book-walkthrough/expected/quotation-amara.expected.json`

ห้ามส่งลูกค้า Expected external-use verdict คือ `BLOCK_EXTERNAL_USE`

แนวคิด Formula/Approval: `thai-sme-cowork-framework-book/chapter-12.md`

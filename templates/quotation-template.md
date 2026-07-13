# ใบเสนอราคา / Quotation

**เลขที่:** {{quotation_no}}  
**วันที่:** {{date}}  
**ลูกค้า:** {{customer_name}}  
**ผู้ติดต่อ:** {{contact_person}}  
**อายุใบเสนอราคา:** {{validity_days}} วัน  
**สถานะ:** DRAFT — NOT APPROVED FOR EXTERNAL USE  
**Output version:** {{output_version}}  
**Price/Policy source:** {{pricing_source_id}} / {{pricing_effective_date}}

## Scope

{{scope}}

## Pricing

| No. | Description | Qty | Unit Price | Discount | Amount |
|---:|---|---:|---:|---:|---:|
| 1 | | | | | |

**Subtotal:** {{subtotal}} บาท  
**Discount:** {{discount}} บาท  
**VAT:** {{vat}} บาท  
**Grand Total:** {{grand_total}} บาท

## Calculation Verification

- Independent recalculation: {{calculation_verdict}}
- Formula/policy version: {{formula_policy_version}}
- Exceptions: {{calculation_exceptions}}

## Payment Terms

{{payment_terms}}

## Delivery / Implementation Terms

{{delivery_terms}}

## Exclusions / Assumptions

- 

## Next Step

หากลูกค้าต้องการยืนยัน สามารถตอบกลับอีเมลนี้หรือแจ้งออก PO ตามรายละเอียดข้างต้น

---

## Draft Email

**Subject:** ใบเสนอราคา {{product_or_service}} สำหรับ {{customer_name}}

เรียน {{contact_person}},

แนบใบเสนอราคา {{product_or_service}} ตามที่ได้พูดคุยไว้ครับ/ค่ะ

สรุปสาระสำคัญ:

- Scope:
- ราคา:
- เงื่อนไขชำระเงิน:
- ระยะเวลาดำเนินการ:

หากมีจุดใดต้องการปรับแก้ แจ้งได้เลยครับ/ค่ะ

---

## Internal Approval Summary — ห้ามแนบส่งลูกค้า

- Decision needed: {{decision_needed}}
- Exact output version/digest: {{output_version}} / {{artifact_digest}}
- Recipient/channel: {{recipient}} / {{channel}}
- Commercial exceptions: {{commercial_exceptions}}
- Verification verdict: {{verification_verdict}}
- Approver: {{approver}}
- Approval status: PENDING

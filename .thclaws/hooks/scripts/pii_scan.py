#!/usr/bin/env python3
"""
pii_scan.py — scan outgoing artifacts for Thai personal data before delivery.

Run on every external-facing draft (customer emails, briefs, reports) as part
of the qa-review step:

    python3 .thclaws/hooks/scripts/pii_scan.py <file> [<file> ...]

Detects (high confidence -> exit 1):
  - Thai national ID (13 digits, checksum-validated)
  - Thai phone numbers
  - Email addresses
Warns (low confidence -> reported, does not fail alone):
  - 10-15 digit runs (possible bank account numbers)

Exit codes: 0 = clean (warnings allowed), 1 = high-confidence PII found.
PII findings are not automatically forbidden — but they force a human decision:
the orchestrator must show the findings and get explicit owner approval
(`personal_data_processing`) before the artifact leaves as external content.
"""
import re
import sys
from pathlib import Path

THAI_ID_RE = re.compile(r"(?<!\d)(\d[- ]?){12}\d(?!\d)")
PHONE_RE = re.compile(r"(?<!\d)0\d{1,2}[- ]?\d{3}[- ]?\d{3,4}(?!\d)")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
LONG_DIGITS_RE = re.compile(r"(?<!\d)\d{10,15}(?!\d)")


def thai_id_checksum_ok(digits: str) -> bool:
    if len(digits) != 13:
        return False
    s = sum(int(digits[i]) * (13 - i) for i in range(12))
    return (11 - s % 11) % 10 == int(digits[12])


def scan_file(path: Path):
    findings, warnings = [], []
    try:
        lines = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except Exception as e:
        return [(0, "unreadable", str(e))], []

    for n, line in enumerate(lines, 1):
        for m in THAI_ID_RE.finditer(line):
            digits = re.sub(r"[- ]", "", m.group(0))
            if thai_id_checksum_ok(digits):
                findings.append((n, "thai_national_id", digits[:4] + "*********"))
        for m in PHONE_RE.finditer(line):
            findings.append((n, "phone", m.group(0)))
        for m in EMAIL_RE.finditer(line):
            findings.append((n, "email", m.group(0)))
        for m in LONG_DIGITS_RE.finditer(line):
            digits = m.group(0)
            if not thai_id_checksum_ok(digits):  # already reported above
                warnings.append((n, "possible_account_number", digits[:3] + "…"))
    return findings, warnings


def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    total_findings = 0
    for arg in sys.argv[1:]:
        p = Path(arg)
        if not p.exists():
            print(f"SKIP (not found): {arg}")
            continue
        findings, warnings = scan_file(p)
        total_findings += len(findings)
        for n, kind, val in findings:
            print(f"PII  {p}:{n}  {kind}  {val}")
        for n, kind, val in warnings:
            print(f"WARN {p}:{n}  {kind}  {val}")
    if total_findings:
        print(f"\nRESULT: {total_findings} high-confidence PII finding(s). "
              "Owner approval (personal_data_processing) required before external use.")
        sys.exit(1)
    print("RESULT: clean (no high-confidence PII)")
    sys.exit(0)


if __name__ == "__main__":
    main()

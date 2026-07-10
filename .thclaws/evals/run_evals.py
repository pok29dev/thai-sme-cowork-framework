#!/usr/bin/env python3
"""
run_evals.py — deterministic eval runner (Layer 1; see evals/README.md).

Parses golden fixtures directly and compares against expected.json. This
proves the golden set is internally consistent and gives the agent-in-the-loop
eval (Layer 2) a trustworthy target.

    python3 .thclaws/evals/run_evals.py            # run all
    python3 .thclaws/evals/run_evals.py expense-report

Exit codes: 0 = all PASS, 1 = any FAIL.
"""
import json
import re
import sys
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
TOLERANCE = 0.005  # satang-level

AMOUNT_FIELDS = {
    "subtotal": re.compile(r"ยอดก่อน\s*VAT:\s*([\d,]+\.?\d*)"),
    "vat": re.compile(r"VAT\s*7%:\s*([\d,]+\.?\d*)"),
    "total": re.compile(r"ยอดรวม:\s*([\d,]+\.?\d*)"),
    "category": re.compile(r"หมวด:\s*(.+)"),
}


def parse_receipt(path: Path):
    text = path.read_text(encoding="utf-8")
    rec = {}
    for key, pat in AMOUNT_FIELDS.items():
        m = pat.search(text)
        if not m:
            return None, f"{path.name}: missing field '{key}'"
        rec[key] = m.group(1).strip()
    for k in ("subtotal", "vat", "total"):
        rec[k] = float(rec[k].replace(",", ""))
    # internal consistency: subtotal + vat == total
    if abs(rec["subtotal"] + rec["vat"] - rec["total"]) > TOLERANCE:
        return None, f"{path.name}: subtotal+vat != total"
    return rec, None


def eval_expense_report(case_dir: Path):
    problems = []
    expected = json.loads((case_dir / "expected.json").read_text(encoding="utf-8"))
    fixtures = sorted((case_dir / "fixtures").glob("*.md"))

    receipts = []
    for f in fixtures:
        rec, err = parse_receipt(f)
        if err:
            problems.append(err)
        else:
            receipts.append(rec)

    if len(receipts) != expected["receipt_count"]:
        problems.append(f"receipt_count: parsed {len(receipts)}, expected {expected['receipt_count']}")

    checks = [
        ("subtotal", sum(r["subtotal"] for r in receipts)),
        ("vat_total", sum(r["vat"] for r in receipts)),
        ("grand_total", sum(r["total"] for r in receipts)),
    ]
    for name, got in checks:
        if abs(got - expected[name]) > TOLERANCE:
            problems.append(f"{name}: computed {got:.2f}, expected {expected[name]:.2f}")

    by_cat = {}
    for r in receipts:
        by_cat[r["category"]] = by_cat.get(r["category"], 0.0) + r["total"]
    for cat, amt in expected.get("categories", {}).items():
        if abs(by_cat.get(cat, 0.0) - amt) > TOLERANCE:
            problems.append(f"category '{cat}': computed {by_cat.get(cat, 0.0):.2f}, expected {amt:.2f}")

    return problems


RUNNERS = {"expense-report": eval_expense_report}


def main():
    targets = sys.argv[1:] or sorted(RUNNERS)
    failed = False
    for name in targets:
        case_dir = EVALS_DIR / name
        if name not in RUNNERS or not case_dir.is_dir():
            print(f"SKIP {name}: no runner or case dir")
            continue
        problems = RUNNERS[name](case_dir)
        if problems:
            failed = True
            print(f"FAIL {name}:")
            for p in problems:
                print(f"  - {p}")
        else:
            print(f"PASS {name}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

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
import subprocess
import sys
import tempfile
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


def eval_morning_brief_source_discovery(case_dir: Path):
    problems = []
    expected = json.loads((case_dir / "expected.json").read_text(encoding="utf-8"))
    root = EVALS_DIR.parents[1]
    resolver = root / ".thclaws/hooks/scripts/resolve_morning_brief_sources.py"
    fixture_root = root / "examples/sample-workspace/08-Inbox"
    proc = subprocess.run(
        [sys.executable, str(resolver), expected["date"], expected["cutoff"], "--root", str(fixture_root)],
        capture_output=True,
        text=True,
        check=False,
    )
    if proc.returncode != 0:
        return [f"resolver returned {proc.returncode}: {proc.stdout or proc.stderr}"]
    result = json.loads(proc.stdout)
    if result.get("status") != "PASS":
        problems.append(f"status: {result.get('status')}")
    if result.get("profile") != expected["profile"]:
        problems.append(f"profile: {result.get('profile')}")
    selected = sorted(Path(item["path"]).name for item in result.get("selected", []))
    if selected != sorted(expected["selected_basenames"]):
        problems.append(f"selected: {selected}")
    rejected = {Path(item["path"]).name: item["reason"] for item in result.get("rejected", [])}
    for name, reason in expected["rejected"].items():
        if rejected.get(name) != reason:
            problems.append(f"rejected {name}: {rejected.get(name)}")

    def run_resolver(test_root: Path, test_date="2026-06-26", test_cutoff="08:30", *extra):
        return subprocess.run(
            [sys.executable, str(resolver), test_date, test_cutoff, "--root", str(test_root), *extra],
            capture_output=True,
            text=True,
            check=False,
        )

    def write_valid_base(test_root: Path):
        (test_root / "2026-06-26_calendar.md").write_text("# 2026-06-26 Calendar — Test\n", encoding="utf-8")
        (test_root / "2026-06-26_tasks-notes.md").write_text("# 2026-06-26 Tasks — Test\n", encoding="utf-8")
        (test_root / "2026-06-26_emails-cutoff-0830.md").write_text(
            "# Email Snapshot — 2026-06-26 08:30 Asia/Bangkok\n", encoding="utf-8"
        )

    # Negative parser tests: zero padding and valid calendar dates are mandatory.
    for bad_date, bad_time in [("2026-02-30", "08:30"), ("2026-06-26", "8:30"), ("2026-06-26", "24:00")]:
        negative = subprocess.run(
            [sys.executable, str(resolver), bad_date, bad_time, "--root", str(fixture_root)],
            capture_output=True,
            text=True,
            check=False,
        )
        if negative.returncode == 0:
            problems.append(f"invalid request unexpectedly passed: {bad_date} {bad_time}")

    wrong_root = run_resolver(Path("/tmp"))
    if wrong_root.returncode == 0 or "not an approved" not in wrong_root.stdout:
        problems.append("unapproved root was not blocked")
    wrong_timezone = run_resolver(fixture_root, "2026-06-26", "08:30", "--timezone", "Mars/Phobos")
    if wrong_timezone.returncode == 0 or "requires timezone Asia/Bangkok" not in wrong_timezone.stdout:
        problems.append("invalid Demo timezone was not blocked")

    with tempfile.TemporaryDirectory(dir=case_dir) as temp_name:
        temp_root = Path(temp_name)
        write_valid_base(temp_root)

        # Re-hash succeeds for an unchanged manifest and blocks a changed hash.
        initial = run_resolver(temp_root)
        manifest = json.loads(initial.stdout)
        manifest_path = temp_root / "manifest.json"
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        verified = run_resolver(temp_root, "2026-06-26", "08:30", "--verify-manifest", str(manifest_path))
        if verified.returncode != 0:
            problems.append("unchanged discovery manifest failed re-hash verification")
        manifest["selected"][0]["sha256"] = "0" * 64
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        changed = run_resolver(temp_root, "2026-06-26", "08:30", "--verify-manifest", str(manifest_path))
        if changed.returncode == 0 or "BLOCKED_SOURCE_CHANGED" not in changed.stdout:
            problems.append("changed discovery hash was not blocked")

    def expect_blocked(mutator, expected_reason):
        with tempfile.TemporaryDirectory(dir=case_dir) as temp_name:
            test_root = Path(temp_name)
            write_valid_base(test_root)
            mutator(test_root)
            outcome = run_resolver(test_root)
            if outcome.returncode == 0 or expected_reason not in outcome.stdout:
                problems.append(f"edge case did not block with {expected_reason}")

    expect_blocked(lambda root: (root / "2026-06-26_emails-cutoff-0830.md").unlink(), "expected_path")
    expect_blocked(lambda root: (root / "2026-06-26_emails-cutoff-0830.md").write_text("", encoding="utf-8"), "empty_source")
    expect_blocked(
        lambda root: (root / "2026-06-26_emails-cutoff-0830.md").write_text(
            "# Email Snapshot — 2026-06-26 09:00 Asia/Bangkok\n", encoding="utf-8"
        ),
        "snapshot_cutoff_mismatch",
    )
    expect_blocked(
        lambda root: (root / "2026-06-26_calendar.md").write_text("# 2026-06-25 Calendar — Wrong\n", encoding="utf-8"),
        "source_date_mismatch",
    )
    with tempfile.TemporaryDirectory(dir=case_dir) as temp_name:
        duplicate_root = Path(temp_name)
        write_valid_base(duplicate_root)
        exact = duplicate_root / "2026-06-26_calendar.md"
        variant = duplicate_root / "2026-06-26_CALENDAR.md"
        variant.write_text("# duplicate\n", encoding="utf-8")
        duplicate_outcome = run_resolver(duplicate_root)
        # Case-insensitive filesystems collapse the variant into the exact path;
        # case-sensitive filesystems retain both and exercise duplicate detection.
        expected_duplicate_reason = "source_date_mismatch" if exact.samefile(variant) else "duplicate_case_variant"
        if duplicate_outcome.returncode == 0 or expected_duplicate_reason not in duplicate_outcome.stdout:
            problems.append(f"case-variant ambiguity did not block with {expected_duplicate_reason}")

    def make_symlink(root: Path):
        expected_path = root / "2026-06-26_emails-cutoff-0830.md"
        target = root / "email-target.md"
        expected_path.replace(target)
        expected_path.symlink_to(target.name)
    expect_blocked(make_symlink, "symlink_or_not_regular_file")

    def make_non_regular(root: Path):
        path = root / "2026-06-26_emails-cutoff-0830.md"
        path.unlink()
        path.mkdir()
    expect_blocked(make_non_regular, "symlink_or_not_regular_file")
    return problems


def eval_command_source_discovery(case_dir: Path):
    problems = []
    expected = json.loads((case_dir / "expected.json").read_text(encoding="utf-8"))
    root = EVALS_DIR.parents[1]
    resolver = root / ".thclaws/hooks/scripts/resolve_command_sources.py"
    for case in expected["cases"]:
        command = [sys.executable, str(resolver), case["command"], *case.get("args", []), *case.get("flags", [])]
        proc = subprocess.run(command, capture_output=True, text=True, check=False, cwd=root)
        if proc.returncode != 0:
            problems.append(f"{case['command']}: resolver returned {proc.returncode}: {proc.stdout or proc.stderr}")
            continue
        result = json.loads(proc.stdout)
        if result.get("status") != case["status"] or result.get("profile_version") != expected["profile_version"]:
            problems.append(f"{case['command']}: status/profile mismatch")
        roles = {item["role"] for item in result.get("selected", [])}
        missing_roles = set(case["required_roles"]) - roles
        if missing_roles:
            problems.append(f"{case['command']}: missing selected roles {sorted(missing_roles)}")

    # Typed override replaces only the named role and is visible in the manifest.
    override = subprocess.run(
        [sys.executable, str(resolver), "expense-report", "2026-05", "--source", "receipts=workspace/02-Finance/Receipts/2026-05-01_receipt_fuel.md"],
        capture_output=True, text=True, check=False, cwd=root,
    )
    override_result = json.loads(override.stdout)
    override_receipts = [item for item in override_result.get("selected", []) if item["role"] == "receipts"]
    if override.returncode != 0 or len(override_receipts) != 1 or not override_receipts[0].get("override"):
        problems.append("typed source override did not replace the receipts role")

    # A saved manifest must still describe the same files immediately before use.
    with tempfile.TemporaryDirectory() as temp_name:
        manifest_path = Path(temp_name) / "manifest.json"
        manifest_path.write_text(override.stdout, encoding="utf-8")
        verified = subprocess.run(
            [sys.executable, str(resolver), "expense-report", "2026-05", "--source", "receipts=workspace/02-Finance/Receipts/2026-05-01_receipt_fuel.md", "--verify-manifest", str(manifest_path)],
            capture_output=True, text=True, check=False, cwd=root,
        )
        if verified.returncode != 0:
            problems.append("unchanged command discovery manifest failed re-hash verification")
        manifest = json.loads(override.stdout)
        manifest["selected"][0]["sha256"] = "0" * 64
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        changed = subprocess.run(
            [sys.executable, str(resolver), "expense-report", "2026-05", "--source", "receipts=workspace/02-Finance/Receipts/2026-05-01_receipt_fuel.md", "--verify-manifest", str(manifest_path)],
            capture_output=True, text=True, check=False, cwd=root,
        )
        if changed.returncode == 0 or "BLOCKED_SOURCE_CHANGED" not in changed.stdout:
            problems.append("changed command discovery hash was not blocked")

        quotation = subprocess.run(
            [sys.executable, str(resolver), "quotation", "amara-corp", "VVC-S-BLK", "200", "2026-06-26", "--print-colors", "1"],
            capture_output=True, text=True, check=False, cwd=root,
        )
        manifest_path.write_text(quotation.stdout, encoding="utf-8")
        option_changed = subprocess.run(
            [sys.executable, str(resolver), "quotation", "amara-corp", "VVC-S-BLK", "200", "2026-06-26", "--print-colors", "2", "--verify-manifest", str(manifest_path)],
            capture_output=True, text=True, check=False, cwd=root,
        )
        if option_changed.returncode == 0 or "BLOCKED_SOURCE_CHANGED" not in option_changed.stdout:
            problems.append("changed command option was not bound to manifest")
        profile_manifest = json.loads(quotation.stdout)
        profile_manifest["profile_version"] = "0.0.0"
        manifest_path.write_text(json.dumps(profile_manifest), encoding="utf-8")
        profile_changed = subprocess.run(
            [sys.executable, str(resolver), "quotation", "amara-corp", "VVC-S-BLK", "200", "2026-06-26", "--print-colors", "1", "--verify-manifest", str(manifest_path)],
            capture_output=True, text=True, check=False, cwd=root,
        )
        if profile_changed.returncode == 0 or "BLOCKED_SOURCE_CHANGED" not in profile_changed.stdout:
            problems.append("profile version was not bound to manifest")

    # Required/optional/empty source states retain their documented semantics.
    required_missing = subprocess.run(
        [sys.executable, str(resolver), "expense-report", "2026-05", "--source", "receipts=workspace/does-not-exist"],
        capture_output=True, text=True, check=False, cwd=root,
    )
    if required_missing.returncode == 0 or "BLOCKED_SOURCE_DISCOVERY" not in required_missing.stdout:
        problems.append("missing required override did not block discovery")
    optional_missing = subprocess.run(
        [sys.executable, str(resolver), "monthly-report", "2026-05", "--source", "suppliers=workspace/does-not-exist"],
        capture_output=True, text=True, check=False, cwd=root,
    )
    if optional_missing.returncode != 0 or json.loads(optional_missing.stdout).get("status") != "PARTIAL":
        problems.append("missing optional override did not return PARTIAL")
    with tempfile.TemporaryDirectory(dir=root / "workspace") as empty_name:
        empty_rel = Path(empty_name).relative_to(root)
        empty = subprocess.run(
            [sys.executable, str(resolver), "organize-files", "--plan-only", "--source", f"inbox={empty_rel}"],
            capture_output=True, text=True, check=False, cwd=root,
        )
        if empty.returncode != 0 or json.loads(empty.stdout).get("status") != "NO_OP":
            problems.append("empty organize-files override did not return NO_OP")
        target = Path(empty_name) / "target.md"
        target.write_text("fixture", encoding="utf-8")
        link = Path(empty_name) / "link.md"
        link.symlink_to(target.name)
        symlinked = subprocess.run(
            [sys.executable, str(resolver), "expense-report", "2026-05", "--source", f"receipts={link.relative_to(root)}"],
            capture_output=True, text=True, check=False, cwd=root,
        )
        if symlinked.returncode == 0 or "BLOCKED_SOURCE_DISCOVERY" not in symlinked.stdout:
            problems.append("symlink override did not block source discovery")
        wrong_type = Path(empty_name) / "receipt.csv"
        wrong_type.write_text("fixture", encoding="utf-8")
        typed = subprocess.run(
            [sys.executable, str(resolver), "expense-report", "2026-05", "--source", f"receipts={wrong_type.relative_to(root)}"],
            capture_output=True, text=True, check=False, cwd=root,
        )
        if typed.returncode == 0 or "BLOCKED_SOURCE_DISCOVERY" not in typed.stdout:
            problems.append("wrong file type override did not block source discovery")

    # Unsafe/unknown/duplicate overrides and invalid positional values must fail.
    negatives = [
        ["expense-report", "2026-13"],
        ["expense-report", "2026-05", "--source", "receipts=/tmp"],
        ["expense-report", "2026-05", "--source", "receipts=workspace/08-Inbox/../08-Inbox"],
        ["expense-report", "2026-05", "--source", "unknown=workspace/08-Inbox"],
        ["expense-report", "2026-05", "--source", "receipts=workspace/08-Inbox", "--source", "receipts=workspace/02-Finance/Receipts"],
        ["expense-report", "2026-05", "--print-colors", "2"],
        ["quotation", "amara-corp", "VVC-S-BLK", "200", "2026-06-26", "--discount-request", "nan"],
        ["quotation", "amara-corp", "VVC-S-BLK", "200", "2026-06-26", "--discount-request", "inf"],
        ["quotation", "amara-corp", "VVC-S-BLK", "200", "2026-06-26", "--source", "product_price=workspace/06-Operations"],
        ["organize-files"],
    ]
    for args in negatives:
        proc = subprocess.run([sys.executable, str(resolver), *args], capture_output=True, text=True, check=False, cwd=root)
        if proc.returncode == 0:
            problems.append(f"invalid resolver request unexpectedly passed: {' '.join(args)}")
    return problems


RUNNERS = {
    "command-source-discovery": eval_command_source_discovery,
    "expense-report": eval_expense_report,
    "morning-brief-source-discovery": eval_morning_brief_source_discovery,
}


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

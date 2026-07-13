#!/usr/bin/env python3
"""Validate handbook/example/demo consistency contracts."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
errors: list[str] = []


def read(rel: str) -> str:
    path = ROOT / rel
    if not path.is_file():
        errors.append(f"Missing file: {rel}")
        return ""
    return path.read_text(encoding="utf-8")


# Handbook integrity and labels.
chapters = sorted((ROOT / "thai-sme-cowork-framework-book").glob("chapter-*.md"))
expected_chapters = {f"chapter-{number:02d}.md" for number in range(1, 19)}
found_chapters = {path.name for path in chapters}
if found_chapters != expected_chapters:
    errors.append(f"Handbook chapters mismatch: missing={sorted(expected_chapters - found_chapters)} extra={sorted(found_chapters - expected_chapters)}")

for rel, marker in [
    ("thai-sme-cowork-framework-book/README(1).md", "TRAINING HANDBOOK"),
    ("thai-sme-cowork-framework-book/chapter-11.md", "TRAINING EXAMPLE"),
    ("thai-sme-cowork-framework-book/chapter-12.md", "TRAINING EXAMPLE"),
    ("DEMO-GUIDE.md", "EXECUTABLE DEMO"),
]:
    if marker not in read(rel):
        errors.append(f"Missing label {marker!r} in {rel}")

# Canonical paths and rules.
request_text = read("examples/example-requests.md")
for stale in ["ใน 02-Finance/", "ใน 08-Inbox", "โฟลเดอร์ Finance"]:
    if stale in request_text:
        errors.append(f"Stale non-workspace path in examples/example-requests.md: {stale}")

scenario = read("DEMO-SCENARIOS.md")
for required in [
    "Morning Brief — Medium Risk",
    "/morning-brief 2026-06-26 08:30",
    "Expected discovery:",
    "examples/book-walkthrough/",
]:
    if required not in scenario:
        errors.append(f"Demo scenario missing consistency marker: {required}")
if "2026-06-26_emails-export.md" in scenario.split("## 2. Client Brief", 1)[0]:
    errors.append("Morning Brief scenario must not use the full-day email export")
morning_scenario = scenario.split("## 2. Client Brief", 1)[0]
if "/morning-brief วันที่" in morning_scenario or "จาก workspace/08-Inbox" in morning_scenario:
    errors.append("Executable Morning Brief must use short positional syntax, not a manual source list")

for rel in [
    "DEMO-SCENARIOS.md",
    "COOKBOOK.md",
    "examples/example-requests.md",
    "examples/book-walkthrough/morning-brief.md",
]:
    if "/morning-brief 2026-06-26 08:30" not in read(rel):
        errors.append(f"Executable Morning Brief syntax drift in {rel}")

command_spec = read(".thclaws/commands/morning-brief.md")
skill_spec = read(".thclaws/skills/morning-brief/SKILL.md")
for marker in ["Positional syntax", "BLOCKED_SOURCE_DISCOVERY", "vavac-demo-exact-v1", "Resolved Sources", "never overwrite"]:
    if marker not in command_spec:
        errors.append(f"Morning Brief command contract missing {marker}")
for marker in ["Source Discovery", "BLOCKED_SOURCE_DISCOVERY", "full-day export"]:
    if marker not in skill_spec:
        errors.append(f"Morning Brief skill contract missing {marker}")

readme = read("README.md")
setup_skill = read(".thclaws/skills/setup-business/SKILL.md")
if "risk ต่ำ เช่น `/morning-brief`" in readme or "risk ต่ำ: `/morning-brief`" in setup_skill:
    errors.append("Morning Brief must not be classified as Low; canonical demo risk is Medium + owner review")
if "`/morning-brief` (Medium — owner review)" not in readme:
    errors.append("README missing canonical Morning Brief risk/mode")

finance_rules = read(".thclaws/kms/finance-rules.md")
if ">= 15,000" not in finance_rules or "ตั้งแต่ 15,000" not in finance_rules:
    errors.append("Finance KMS must define the Demo review threshold as >= 15,000")

for rel in [
    "examples/sample-workspace/08-Inbox/2026-06-26_calendar.md",
    "examples/sample-workspace/08-Inbox/2026-06-26_tasks-notes.md",
    "examples/sample-workspace/08-Inbox/2026-06-26_emails-export.md",
]:
    if "6.6" in read(rel):
        errors.append(f"Chronologically stale 6.6 campaign in {rel}")

for rel in [
    "templates/morning-brief-template.md",
    "templates/quotation-template.md",
]:
    text = read(rel)
    required_sections = (
        ["Source Health", "Risks and Data Quality", "Human Review"]
        if "morning" in rel
        else ["Calculation Verification", "Internal Approval Summary", "artifact_digest"]
    )
    for section in required_sections:
        if section not in text:
            errors.append(f"Template {rel} missing {section}")

# Fixture manifest: every declared path must exist and financial anomalies must be labelled.
manifest_rel = "examples/sample-workspace/FIXTURE-MANIFEST.json"
try:
    manifest = json.loads(read(manifest_rel))
except json.JSONDecodeError as exc:
    errors.append(f"Invalid {manifest_rel}: {exc}")
    manifest = {}

fixture = ROOT / "examples/sample-workspace"
for anomaly in manifest.get("intentional_anomalies", []):
    if not anomaly.get("case_id") or not anomaly.get("expected_verdict"):
        errors.append("Fixture anomaly missing case_id/expected_verdict")
    for rel in anomaly.get("files", []):
        path = fixture / rel
        if not path.is_file():
            errors.append(f"Fixture manifest references missing file: {rel}")

manifest_by_id = {item.get("case_id"): item for item in manifest.get("intentional_anomalies", [])}
siam_case = manifest_by_id.get("siam-wellness-vat-version-and-payment-date-mismatch", {})
siam_codes = set(siam_case.get("expected_codes", []))
if "SOURCE_PRICE_MISMATCH" not in siam_codes:
    errors.append("Siam Wellness fixture must declare SOURCE_PRICE_MISMATCH")

price_list = read("examples/sample-workspace/06-Operations/product-price-list.md")
siam_invoice = read("examples/sample-workspace/01-Customers/Active/siam-wellness/invoices/2026-05-20_invoice_vvc-2026-05-002_v1.md")
for expected in ["| VVC-S-* | 500ml | 1,090 | 1,120 |", "| VVC-L-* | 1,000ml | 1,490 | 1,520 |"]:
    if expected not in price_list:
        errors.append(f"Price source changed unexpectedly: {expected}")
for mismatch_marker in ["สกรีนโลโก้ 2 สี | 40 | 1,090", "สกรีนโลโก้ 2 สี | 30 | 1,490", "SOURCE_PRICE_MISMATCH"]:
    if mismatch_marker not in siam_invoice:
        errors.append(f"Siam price anomaly is not explicit: {mismatch_marker}")

for rel in [
    "01-Customers/Active/true-digital/invoices/2026-04-30_invoice_vvc-2026-04-001_v1.md",
    "01-Customers/Active/siam-wellness/invoices/2026-05-20_invoice_vvc-2026-05-002_v1.md",
]:
    if "INTENTIONAL EXCEPTION FIXTURE" not in (fixture / rel).read_text(encoding="utf-8"):
        errors.append(f"Unlabelled intentional calculation anomaly: {rel}")

for case in manifest.get("intentional_anomalies", []):
    codes = case.get("expected_codes", [])
    searchable = "\n".join(
        (fixture / rel).read_text(encoding="utf-8", errors="replace")
        for rel in case.get("files", [])
        if (fixture / rel).suffix.lower() in {".md", ".csv", ".txt"}
    )
    for code in codes:
        if code not in searchable and code != "TAX_RULE_NOT_EFFECTIVE":
            errors.append(f"Declared code {code} is not visible in fixture sources for {case.get('case_id')}")

# Golden walkthrough arithmetic.
expected_morning = json.loads(read("examples/book-walkthrough/expected/morning-brief.expected.json"))
if expected_morning.get("invocation") != "/morning-brief 2026-06-26 08:30":
    errors.append("Morning Brief expected invocation drift")
if expected_morning.get("discovery_profile") != "vavac-demo-exact-v1":
    errors.append("Morning Brief expected discovery profile drift")
required_source_paths = set(expected_morning.get("required_sources", {}).values())
expected_source_paths = {
    "workspace/08-Inbox/2026-06-26_calendar.md",
    "workspace/08-Inbox/2026-06-26_emails-cutoff-0830.md",
    "workspace/08-Inbox/2026-06-26_tasks-notes.md",
}
if required_source_paths != expected_source_paths:
    errors.append(f"Morning Brief required source contract drift: {sorted(required_source_paths)}")

expected_quote = json.loads(read("examples/book-walkthrough/expected/quotation-amara.expected.json"))
if expected_quote:
    subtotal = expected_quote["quantity"] * expected_quote["unit_price"]
    discount = subtotal * expected_quote["discount_rate"]
    if subtotal != expected_quote["subtotal"] or discount != expected_quote["discount_total"]:
        errors.append("Quotation walkthrough arithmetic mismatch")
    if subtotal - discount != expected_quote["amount_before_vat"]:
        errors.append("Quotation walkthrough amount_before_vat mismatch")

demo_expected = json.loads(read("examples/demo-scenarios.expected.json"))
expected_commands = {
    "/morning-brief", "/client-brief", "/expense-report", "/competitor-scan",
    "/monthly-report", "/organize-files", "/quotation", "/close-month",
}
found_commands = {item.get("command") for item in demo_expected.get("scenarios", [])}
if found_commands != expected_commands:
    errors.append(f"Demo expected-output coverage mismatch: {sorted(found_commands)}")
for item in demo_expected.get("scenarios", []):
    if not item.get("expected_path") or not item.get("expected_verdict"):
        errors.append(f"Incomplete expected-output contract for {item.get('command')}")

profiles_doc = json.loads(read(".thclaws/discovery-profiles.json"))
profile_commands = set(profiles_doc.get("profiles", {}))
expected_profile_commands = {
    "client-brief", "expense-report", "competitor-scan", "monthly-report",
    "organize-files", "quotation", "close-month",
}
if profile_commands != expected_profile_commands:
    errors.append(f"Discovery profile coverage mismatch: {sorted(profile_commands)}")

expected_invocations = {
    "/client-brief": "/client-brief siam-wellness 2026-06-26",
    "/expense-report": "/expense-report 2026-05",
    "/competitor-scan": "/competitor-scan 2026-05-20",
    "/monthly-report": "/monthly-report 2026-05",
    "/organize-files": "/organize-files --plan-only",
    "/quotation": "/quotation amara-corp VVC-S-BLK 200 2026-06-26 --print-colors 1",
    "/close-month": "/close-month 2026-05",
}
expected_by_command = {item["command"]: item for item in demo_expected.get("scenarios", [])}
for command, invocation in expected_invocations.items():
    if expected_by_command.get(command, {}).get("invocation") != invocation:
        errors.append(f"Expected invocation drift for {command}")
    if invocation not in scenario:
        errors.append(f"Demo scenario canonical syntax drift for {command}")
    spec_path = f".thclaws/commands/{command.lstrip('/')}.md"
    spec_text = read(spec_path)
    profile_syntax = profiles_doc["profiles"][command.lstrip("/")]["syntax"]
    if profile_syntax not in spec_text or ".thclaws/source-discovery.md" not in spec_text:
        errors.append(f"Command spec discovery contract drift: {spec_path}")

if errors:
    print("Consistency validation failed:")
    for error in errors:
        print("-", error)
    raise SystemExit(1)

print("Consistency validation passed")
print("Handbook chapters: 18")
print("Example layers: training + executable")
print(f"Declared fixture anomalies: {len(manifest.get('intentional_anomalies', []))}")

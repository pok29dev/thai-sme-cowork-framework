#!/usr/bin/env python3
"""Deterministic readiness checks for the VAVAC workspace/ Demo."""

from __future__ import annotations

import json
import filecmp
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT / "workspace"
errors: list[str] = []
warnings: list[str] = []

for legacy_root in ["01-Customers", "02-Finance", "03-Suppliers", "04-Marketing", "05-HR", "06-Operations", "07-Reports", "08-Inbox", "09-Outputs", "99-Templates", "demo-workspace.json"]:
    if (ROOT / legacy_root).exists():
        errors.append(f"Business data must live under workspace/, found at root: {legacy_root}")
if (WORKSPACE / ".kms").exists() or (WORKSPACE / ".thclaws/kms").exists():
    errors.append("KMS must remain at root .thclaws/kms, not inside workspace/")

required_dirs = [
    "workspace/01-Customers", "workspace/02-Finance", "workspace/03-Suppliers", "workspace/04-Marketing", "workspace/05-HR",
    "workspace/06-Operations", "workspace/07-Reports", "workspace/08-Inbox", "workspace/09-Outputs", "workspace/99-Templates",
    ".thclaws/kms", "workspace/09-Outputs/Logs/returns", "workspace/09-Outputs/Logs/qa",
]
required_files = [
    "workspace/demo-workspace.json", "DEMO-GUIDE.md", "DEMO-SCENARIOS.md",
    "examples/sample-workspace/FIXTURE-MANIFEST.json",
    ".thclaws/kms/business-context.md", ".thclaws/kms/finance-rules.md",
    ".thclaws/kms/pricing-policy.md", ".thclaws/kms/tone-of-voice.md",
    "workspace/08-Inbox/2026-06-26_calendar.md", "workspace/08-Inbox/2026-06-26_emails-export.md",
    "workspace/08-Inbox/2026-06-26_emails-cutoff-0830.md", "workspace/08-Inbox/2026-06-26_tasks-notes.md",
    "workspace/02-Finance/Bank-Statements/2026-05_bank-statement.csv",
    "workspace/07-Reports/Monthly/2026-05_sales-summary.md",
]

for rel in required_dirs:
    if not (ROOT / rel).is_dir():
        errors.append(f"Missing directory: {rel}")
for rel in required_files:
    if not (ROOT / rel).is_file():
        errors.append(f"Missing file: {rel}")

fixture = ROOT / "examples/sample-workspace"


def same_tree(source: Path, target: Path) -> bool:
    if not source.is_dir() or not target.is_dir():
        return False
    comparison = filecmp.dircmp(source, target)
    if comparison.left_only or comparison.right_only or comparison.diff_files or comparison.funny_files:
        return False
    return all(same_tree(source / name, target / name) for name in comparison.common_dirs)


for rel in ["01-Customers", "02-Finance", "03-Suppliers", "04-Marketing", "05-HR", "06-Operations", "07-Reports", "08-Inbox"]:
    if not same_tree(fixture / rel, WORKSPACE / rel):
        errors.append(f"Root Demo differs from master fixture: {rel}")

context = (ROOT / "BUSINESS_CONTEXT.md").read_text(encoding="utf-8")
if "DEMO DATA" not in context or "VAVAC" not in context:
    errors.append("BUSINESS_CONTEXT.md lacks an explicit VAVAC DEMO DATA banner")

legacy = ROOT / "workspace/09-Outputs/Logs/approvals.json"
if legacy.exists():
    errors.append("Legacy approval ledger exists in agent-writable workspace/09-Outputs")

try:
    marker = json.loads((WORKSPACE / "demo-workspace.json").read_text(encoding="utf-8"))
    if marker.get("framework_version") != "1.3.0":
        errors.append("Demo marker version is not 1.3.0")
    if "09-Outputs" in marker.get("reset_roots", []) or "99-Templates" in marker.get("reset_roots", []):
        errors.append("Reset roots must preserve workspace/09-Outputs and workspace/99-Templates")
    if marker.get("generated_output_root") != "09-Outputs":
        errors.append("generated_output_root must be 09-Outputs relative to workspace/")
except Exception as exc:
    errors.append(f"Invalid demo-workspace.json: {exc}")

docs = [ROOT / "COOKBOOK.md", ROOT / "examples/example-requests.md", ROOT / "DEMO-SCENARIOS.md"]
for doc in docs:
    text = doc.read_text(encoding="utf-8")
    if "workspace/02-Finance/Receipts/2026-05" in text:
        errors.append(f"Stale receipt directory in {doc.relative_to(ROOT)}")

if "`09-Outputs/`" in context:
    errors.append("BUSINESS_CONTEXT.md must use workspace/09-Outputs/")
fixture_readme = (fixture / "README.md").read_text(encoding="utf-8")
for stale in ["root Demo workspace", "fixture มาที่ root"]:
    if stale in fixture_readme:
        errors.append(f"Fixture README contains stale root-workspace wording: {stale}")

scenario_text = (ROOT / "DEMO-SCENARIOS.md").read_text(encoding="utf-8")
for command in ["/morning-brief", "/client-brief", "/expense-report", "/competitor-scan", "/monthly-report", "/organize-files"]:
    if command not in scenario_text:
        errors.append(f"Missing happy-path scenario: {command}")

if errors:
    print("Demo validation failed:")
    for error in errors:
        print("-", error)
    raise SystemExit(1)

print("Demo validation passed")
print("Runtime data root: workspace/")
print("Primary finance period: 2026-05")
print("Morning brief date: 2026-06-26")
if warnings:
    print("Warnings:")
    for warning in warnings:
        print("-", warning)

#!/usr/bin/env python3
"""Prepare or reset the VAVAC demo data under workspace/ safely.

Dry-run is the default. Mutating operations require --apply.
"""

from __future__ import annotations

import argparse
import filecmp
import json
import shutil
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples" / "sample-workspace"
WORKSPACE = ROOT / "workspace"
MARKER = WORKSPACE / "demo-workspace.json"
COPY_DIRS = [
    "01-Customers", "02-Finance", "03-Suppliers", "04-Marketing",
    "05-HR", "06-Operations", "07-Reports", "08-Inbox",
]
OUTPUT_DIRS = [
    "09-Outputs/Logs/returns", "09-Outputs/Logs/qa", "09-Outputs/Reports",
    "99-Templates",
]


def load_marker() -> dict:
    if not MARKER.exists():
        raise SystemExit("BLOCK: workspace/demo-workspace.json not found; refusing to mutate Demo data")
    data = json.loads(MARKER.read_text(encoding="utf-8"))
    if data.get("framework_version") != "1.3.0" or data.get("workspace_type") != "demo":
        raise SystemExit("BLOCK: demo marker does not identify a Framework 1.3.0 demo")
    return data


def same_tree(source: Path, target: Path) -> bool:
    if not source.is_dir() or not target.is_dir():
        return False
    comparison = filecmp.dircmp(source, target)
    if comparison.left_only or comparison.right_only or comparison.diff_files or comparison.funny_files:
        return False
    return all(same_tree(source / name, target / name) for name in comparison.common_dirs)


def prepare(apply: bool) -> None:
    load_marker()
    conflicts = [name for name in COPY_DIRS if (WORKSPACE / name).exists()]
    if conflicts:
        print("Demo workspace already exists:", ", ".join(conflicts))
        print("No files will be overwritten. Validate it or use the guarded reset flow.")
        return

    print("Plan: copy read-only fixture data into workspace/ and create output/template folders")
    for name in COPY_DIRS:
        print(f"  COPY {FIXTURE / name} -> {WORKSPACE / name}")
    if not apply:
        print("DRY RUN: rerun with --apply to execute")
        return

    for name in COPY_DIRS:
        shutil.copytree(FIXTURE / name, WORKSPACE / name)
    for name in OUTPUT_DIRS:
        (WORKSPACE / name).mkdir(parents=True, exist_ok=True)
    for template in (ROOT / "templates").iterdir():
        if template.is_file():
            shutil.copy2(template, WORKSPACE / "99-Templates" / template.name)
    print("Prepared workspace/ Demo data. Legacy approval ledger was not copied.")


def reset(apply: bool) -> None:
    load_marker()
    conflicts: list[str] = []
    for name in COPY_DIRS:
        source, target = FIXTURE / name, WORKSPACE / name
        if target.exists() and not same_tree(source, target):
            conflicts.append(name)
    if conflicts:
        raise SystemExit(
            "BLOCK: source workspace differs from the fixture in: "
            + ", ".join(conflicts)
            + ". Review manually; reset will not delete possible user data."
        )

    # Reset only byte-verified fixture copies. Outputs and templates may contain
    # owner-created artifacts, so this command deliberately preserves them.
    owned = COPY_DIRS
    print("Plan: remove byte-verified fixture copies only:")
    for name in owned:
        print(f"  REMOVE {WORKSPACE / name}")
    print(f"  PRESERVE {WORKSPACE / '09-Outputs'}")
    print(f"  PRESERVE {WORKSPACE / '99-Templates'}")
    if not apply:
        print("DRY RUN: rerun with --reset --apply to execute")
        return
    for name in owned:
        path = WORKSPACE / name
        if path.exists():
            shutil.rmtree(path)
    print("Reset complete. Outputs, templates, master fixture and framework files were preserved.")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apply", action="store_true", help="execute the displayed plan")
    parser.add_argument("--reset", action="store_true", help="remove manifest-owned Demo runtime roots")
    args = parser.parse_args()
    if args.reset:
        reset(args.apply)
    else:
        prepare(args.apply)


if __name__ == "__main__":
    main()

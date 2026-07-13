#!/usr/bin/env python3
"""
verify_file_plan.py — pre/post verifier for /organize-files bulk operations.

The ops-file-manager produces a machine-readable plan (JSON) alongside the
human mapping table (see templates/file-operation-plan-template.md):

    {
      "operations": [
        {"op": "move",   "old": "workspace/08-Inbox/a.pdf", "new": "workspace/03-Suppliers/a.pdf", "approved": true},
        {"op": "rename", "old": "b.pdf",          "new": "2026-07-01_b.pdf",   "approved": true},
        {"op": "delete", "old": "c.tmp",          "new": null,                 "approved": false}
      ]
    }

Usage:
    python3 verify_file_plan.py --pre  plan.json   # before execution
    python3 verify_file_plan.py --post plan.json   # after execution

--pre  checks: every approved 'old' exists; 'new' does not exist yet (no overwrite).
--post checks: approved move/rename/delete -> old gone; move/rename/copy -> new exists;
               UNapproved rows -> old must still exist untouched.

Exit codes: 0 = PASS, 1 = FAIL. The orchestrator must treat FAIL as a hard
exception: report to the owner, do not silently continue the chain.
"""
import json
import sys
from pathlib import Path

OPS = {"move", "rename", "copy", "archive", "delete"}


def find_repo_root(start: Path) -> Path:
    cur = start
    for _ in range(8):
        if (cur / ".thclaws").is_dir():
            return cur
        if cur.parent == cur:
            break
        cur = cur.parent
    return start


def load_plan(path: Path):
    data = json.loads(path.read_text(encoding="utf-8"))
    ops = data.get("operations")
    if not isinstance(ops, list) or not ops:
        sys.exit("FAIL: plan has no 'operations' list")
    for i, o in enumerate(ops):
        if o.get("op") not in OPS:
            sys.exit(f"FAIL: operations[{i}].op must be one of {sorted(OPS)}")
        if not o.get("old"):
            sys.exit(f"FAIL: operations[{i}].old is required")
        if o["op"] != "delete" and not o.get("new"):
            sys.exit(f"FAIL: operations[{i}].new is required for op={o['op']}")
    return ops


def check_pre(ops, root: Path):
    problems = []
    for i, o in enumerate(ops):
        if not o.get("approved"):
            continue
        old, new = root / o["old"], (root / o["new"] if o.get("new") else None)
        if not old.exists():
            problems.append(f"[{i}] {o['op']}: source missing: {o['old']}")
        if new is not None and new.exists():
            problems.append(f"[{i}] {o['op']}: destination already exists (would overwrite): {o['new']}")
    return problems


def check_post(ops, root: Path):
    problems = []
    for i, o in enumerate(ops):
        old = root / o["old"]
        new = root / o["new"] if o.get("new") else None
        if o.get("approved"):
            if o["op"] in ("move", "rename", "archive", "delete") and old.exists():
                problems.append(f"[{i}] {o['op']}: source still present: {o['old']}")
            if o["op"] in ("move", "rename", "archive", "copy") and (new is None or not new.exists()):
                problems.append(f"[{i}] {o['op']}: destination missing: {o.get('new')}")
            if o["op"] == "copy" and not old.exists():
                problems.append(f"[{i}] copy: source was removed (must be preserved): {o['old']}")
        else:
            if not old.exists():
                problems.append(f"[{i}] UNAPPROVED row was executed (source gone): {o['old']}")
    return problems


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ("--pre", "--post"):
        sys.exit(__doc__)
    mode, plan_path = sys.argv[1], Path(sys.argv[2])
    if not plan_path.exists():
        sys.exit(f"FAIL: plan file not found: {plan_path}")
    root = find_repo_root(Path.cwd())
    ops = load_plan(plan_path)
    problems = check_pre(ops, root) if mode == "--pre" else check_post(ops, root)

    approved = sum(1 for o in ops if o.get("approved"))
    if problems:
        print(f"FAIL ({mode}): {len(problems)} problem(s) across {len(ops)} rows ({approved} approved):")
        for p in problems:
            print(f"  - {p}")
        sys.exit(1)
    print(f"PASS ({mode}): {len(ops)} rows checked, {approved} approved, no mismatches")
    sys.exit(0)


if __name__ == "__main__":
    main()

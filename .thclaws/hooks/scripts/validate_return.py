#!/usr/bin/env python3
"""
validate_return.py — Layer-A deterministic contract check for subagent returns.

Every specialist subagent must end its Task result with a JSON block matching
`.thclaws/hooks/subagent-return-contract.md`. The orchestrator (or qa-reviewer)
saves that block to a file and runs:

    python3 .thclaws/hooks/scripts/validate_return.py <return.json>
    cat return.json | python3 .thclaws/hooks/scripts/validate_return.py -

Exit codes: 0 = PASS, 1 = FAIL (violations listed on stdout).
On FAIL the orchestrator re-dispatches the subagent ONCE with the violation
list appended; if it fails again, ship as a marked exception (no more loops).
"""
import json
import sys
from pathlib import Path

OUTPUT_DIR_PREFIX = "workspace/09-Outputs/"
RISK_VALUES = {"low", "medium", "high", "critical"}
STATUS_VALUES = {"ok", "exception", "blocked"}
SELF_CHECK_VALUES = {"PASS", "REVISE", "BLOCK", "N/A"}

REQUIRED_KEYS = {
    "task": str,
    "subagent": str,
    "status": str,
    "artifacts": list,
    "data_split": dict,
    "exceptions": list,
    "risk_flag": str,
    "files_read": list,
    "files_written": list,
    "verification": dict,
}


def find_repo_root(start: Path) -> Path:
    cur = start
    for _ in range(8):
        if (cur / ".thclaws").is_dir():
            return cur
        if cur.parent == cur:
            break
        cur = cur.parent
    return start


def validate(data, root: Path):
    v = []

    if not isinstance(data, dict):
        return ["Return is not a JSON object"]

    for key, typ in REQUIRED_KEYS.items():
        if key not in data:
            v.append(f"Missing key: {key}")
        elif not isinstance(data[key], typ):
            v.append(f"Key '{key}' must be {typ.__name__}, got {type(data[key]).__name__}")

    if v:
        return v  # structural failures first; don't cascade

    if data["status"] not in STATUS_VALUES:
        v.append(f"status must be one of {sorted(STATUS_VALUES)}")
    if data["risk_flag"] not in RISK_VALUES:
        v.append(f"risk_flag must be one of {sorted(RISK_VALUES)}")

    ds = data["data_split"]
    for k in ("confirmed", "inferred", "missing"):
        if not isinstance(ds.get(k), int) or ds.get(k, -1) < 0:
            v.append(f"data_split.{k} must be a non-negative integer")

    sc = data["verification"].get("self_check")
    if sc not in SELF_CHECK_VALUES:
        v.append(f"verification.self_check must be one of {sorted(SELF_CHECK_VALUES)}")

    for i, ex in enumerate(data["exceptions"]):
        if not isinstance(ex, dict) or "item" not in ex or "reason" not in ex:
            v.append(f"exceptions[{i}] must be an object with 'item' and 'reason'")

    if data["status"] == "exception" and not data["exceptions"]:
        v.append("status='exception' but exceptions list is empty")
    if data["status"] == "ok" and data["exceptions"]:
        v.append("status='ok' but exceptions list is non-empty (use status='exception')")

    output_root = (root / OUTPUT_DIR_PREFIX).resolve()

    # Artifacts must exist on disk and use repository-relative paths.
    for a in data["artifacts"]:
        p = (root / a).resolve()
        if not p.exists():
            v.append(f"artifact does not exist on disk: {a}")

    # files_written must stay inside the output area.
    for f in data["files_written"]:
        try:
            (root / f).resolve().relative_to(output_root)
        except (ValueError, OSError):
            v.append(f"files_written outside {OUTPUT_DIR_PREFIX}: {f}")

    # Every artifact should be accounted for (written now or pre-existing input).
    written = set(data["files_written"])
    read = set(data["files_read"])
    for a in data["artifacts"]:
        if a not in written and a not in read:
            v.append(f"artifact not listed in files_written or files_read: {a}")

    return v


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    raw = sys.stdin.read() if sys.argv[1] == "-" else Path(sys.argv[1]).read_text(encoding="utf-8")
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as e:
        print(f"FAIL: invalid JSON — {e}")
        sys.exit(1)

    root = find_repo_root(Path.cwd())
    violations = validate(data, root)
    if violations:
        print("FAIL: subagent return contract violations:")
        for x in violations:
            print(f"  - {x}")
        sys.exit(1)
    print(f"PASS: return contract OK "
          f"(artifacts={len(data['artifacts'])}, exceptions={len(data['exceptions'])}, "
          f"risk={data['risk_flag']}, self_check={data['verification']['self_check']})")
    sys.exit(0)


if __name__ == "__main__":
    main()

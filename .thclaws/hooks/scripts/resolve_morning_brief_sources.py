#!/usr/bin/env python3
"""Resolve local Morning Brief Demo sources without reading post-cut-off data."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from datetime import date as Date
from pathlib import Path


TIME_RE = re.compile(r"^(?:[01]\d|2[0-3]):[0-5]\d$")


def display_path(path: Path) -> str:
    try:
        return str(path.relative_to(Path.cwd().resolve()))
    except ValueError:
        return str(path)


def parse_request(date_value: str, cutoff: str) -> tuple[str, str]:
    try:
        parsed = Date.fromisoformat(date_value)
    except ValueError as exc:
        raise ValueError("date must be a real ISO date YYYY-MM-DD") from exc
    if parsed.isoformat() != date_value:
        raise ValueError("date must use zero-padded ISO format YYYY-MM-DD")
    if not TIME_RE.fullmatch(cutoff):
        raise ValueError("cutoff must use zero-padded 24-hour HH:MM")
    return date_value, cutoff


def resolve(date_value: str, cutoff: str, root: Path, timezone: str = "Asia/Bangkok") -> dict:
    date_value, cutoff = parse_request(date_value, cutoff)
    if timezone != "Asia/Bangkok":
        raise ValueError("vavac-demo-exact-v1 requires timezone Asia/Bangkok")
    root = root.resolve()
    project_root = Path(__file__).resolve().parents[3]
    allowed_roots = {
        (project_root / "workspace/08-Inbox").resolve(),
        (project_root / "examples/sample-workspace/08-Inbox").resolve(),
    }
    eval_root = (project_root / ".thclaws/evals/morning-brief-source-discovery").resolve()
    in_eval_root = root == eval_root or eval_root in root.parents
    if root not in allowed_roots and not in_eval_root:
        raise ValueError("source root is not an approved Morning Brief root")
    hhmm = cutoff.replace(":", "")
    expected = {
        "calendar": root / f"{date_value}_calendar.md",
        "tasks": root / f"{date_value}_tasks-notes.md",
        "email_snapshot": root / f"{date_value}_emails-cutoff-{hhmm}.md",
    }

    selected = []
    missing = []
    rejected = []
    for logical_type, path in expected.items():
        case_variants = [
            candidate for candidate in root.iterdir()
            if candidate.name.casefold() == path.name.casefold() and candidate.name != path.name
        ]
        for candidate in case_variants:
            rejected.append({"path": display_path(candidate), "reason": "duplicate_case_variant"})
        if not path.exists():
            missing.append({"type": logical_type, "expected_path": display_path(path)})
            continue
        if path.is_symlink() or not path.is_file():
            rejected.append({"path": display_path(path), "reason": "symlink_or_not_regular_file"})
            continue
        try:
            path.resolve().relative_to(root)
        except ValueError:
            rejected.append({"path": display_path(path), "reason": "path_escape"})
            continue
        source_bytes = path.read_bytes()
        text = source_bytes.decode("utf-8")
        if not text.strip():
            rejected.append({"path": display_path(path), "reason": "empty_source"})
            continue
        first_line = text.splitlines()[0].strip() if text.splitlines() else ""
        if logical_type == "calendar" and not first_line.startswith(f"# {date_value} Calendar"):
            rejected.append({"path": display_path(path), "reason": "source_date_mismatch"})
            continue
        if logical_type == "tasks" and not first_line.startswith(f"# {date_value} Tasks"):
            rejected.append({"path": display_path(path), "reason": "source_date_mismatch"})
            continue
        if logical_type == "email_snapshot":
            if not first_line.startswith(f"# Email Snapshot — {date_value} "):
                rejected.append({"path": display_path(path), "reason": "source_date_mismatch"})
                continue
            if first_line != f"# Email Snapshot — {date_value} {cutoff} Asia/Bangkok":
                rejected.append({"path": display_path(path), "reason": "snapshot_cutoff_mismatch"})
                continue
        selected.append({
            "type": logical_type,
            "path": display_path(path),
            "sha256": hashlib.sha256(source_bytes).hexdigest(),
            "freshness": "FRESH",
        })

    for candidate in sorted(root.glob(f"{date_value}_emails*.md")):
        if candidate != expected["email_snapshot"]:
            reason = "full_day_export_forbidden" if candidate.name.endswith("_emails-export.md") else "non_exact_cutoff_snapshot"
            rejected.append({"path": display_path(candidate), "reason": reason})

    selected.sort(key=lambda item: item["path"])
    rejected.sort(key=lambda item: (item["path"], item["reason"]))
    blocking_reasons = {
        "duplicate_case_variant", "symlink_or_not_regular_file", "path_escape",
        "empty_source", "source_date_mismatch", "snapshot_cutoff_mismatch",
    }
    status = "PASS" if len(selected) == len(expected) and not missing else "BLOCKED_SOURCE_DISCOVERY"
    if any(item["reason"] in blocking_reasons for item in rejected):
        status = "BLOCKED_SOURCE_DISCOVERY"

    return {
        "request": {
            "date": date_value,
            "cutoff": cutoff,
            "timezone": timezone,
            "mode": "draft",
            "risk": "medium",
        },
        "profile": "vavac-demo-exact-v1",
        "status": status,
        "selected": selected,
        "rejected": rejected,
        "missing": missing,
    }


def verify_manifest(manifest: dict, date_value: str, cutoff: str, root: Path, timezone: str) -> dict:
    current = resolve(date_value, cutoff, root, timezone)
    expected_request = manifest.get("request", {})
    if (
        expected_request.get("date") != date_value
        or expected_request.get("cutoff") != cutoff
        or expected_request.get("timezone") != timezone
        or manifest.get("profile") != "vavac-demo-exact-v1"
    ):
        return {"status": "BLOCKED_SOURCE_CHANGED", "reason": "manifest_request_or_profile_mismatch"}
    previous = {item.get("path"): item.get("sha256") for item in manifest.get("selected", [])}
    now = {item.get("path"): item.get("sha256") for item in current.get("selected", [])}
    if current.get("status") != "PASS" or previous != now:
        return {
            "status": "BLOCKED_SOURCE_CHANGED",
            "reason": "selected_source_or_hash_changed",
            "previous": previous,
            "current": now,
        }
    return {"status": "PASS", "profile": current["profile"], "verified": current["selected"]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("date")
    parser.add_argument("cutoff")
    parser.add_argument("--root", default="workspace/08-Inbox")
    parser.add_argument("--timezone", default="Asia/Bangkok")
    parser.add_argument("--verify-manifest", help="Re-hash a previously saved resolver JSON before summarization")
    args = parser.parse_args()
    try:
        if args.verify_manifest:
            manifest = json.loads(Path(args.verify_manifest).read_text(encoding="utf-8"))
            result = verify_manifest(manifest, args.date, args.cutoff, Path(args.root), args.timezone)
        else:
            result = resolve(args.date, args.cutoff, Path(args.root), args.timezone)
    except (ValueError, OSError, UnicodeError) as exc:
        print(json.dumps({"status": "BLOCKED_SOURCE_DISCOVERY", "error": str(exc)}, ensure_ascii=False, indent=2))
        raise SystemExit(2)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["status"] == "PASS" else 1)


if __name__ == "__main__":
    main()

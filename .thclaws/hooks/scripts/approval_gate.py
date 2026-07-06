#!/usr/bin/env python3
"""
Approval Gate — PreToolUse hook (real enforcement, not a prose reminder).

Contract
--------
This script is meant to be wired as a PreToolUse hook in `.thclaws/settings.json`
(Claude Code hook format: reads one JSON object on stdin, decides allow/block).

Because the agent's "approval" happens conversationally (user replies `approve`),
this hook cannot read the chat. Instead it enforces a two-step ledger:

1. When the user approves an action, the agent (per `approval-gate.md`) MUST append
   a record to `09-Outputs/Logs/approvals.json` BEFORE attempting the real tool call:
       {"action_type": "file_move", "path_prefix": "08-Inbox/", "approved_at": "...",
        "note": "...", "consumed": false}
2. This hook intercepts the actual risky tool call (Bash rm/mv, or Write/Edit that
   would overwrite an existing file outside 09-Outputs) and only allows it if a
   matching, unconsumed approval record exists. It then marks that record consumed
   so the same approval cannot silently cover a second, different action.

Exit codes (Claude Code hook convention):
  0 -> allow
  2 -> block; stderr message is surfaced back to the agent so it can request approval
"""
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

APPROVAL_LEDGER = "09-Outputs/Logs/approvals.json"

RISKY_BASH_PATTERNS = {
    "file_delete": [r"\brm\s", r"\brmdir\b", r"\bshred\b"],
    "file_move": [r"\bmv\s"],
    "bulk_file_operation": [r"\bxargs\b.*\b(rm|mv)\b", r"for\s+\w+\s+in.*;\s*do.*\b(rm|mv)\b"],
    "send_external_email": [r"\bsendmail\b", r"\bmailx?\b", r"curl.*smtp"],
}


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def find_repo_root(start: Path) -> Path:
    cur = start
    for _ in range(6):
        if (cur / ".thclaws").is_dir():
            return cur
        if cur.parent == cur:
            break
        cur = cur.parent
    return start


def classify_bash(command: str):
    for action_type, patterns in RISKY_BASH_PATTERNS.items():
        for pat in patterns:
            if re.search(pat, command):
                return action_type
    return None


def classify_write(file_path: str, cwd: Path):
    p = Path(file_path)
    if not p.is_absolute():
        p = cwd / p
    try:
        rel = p.resolve().relative_to(cwd.resolve())
    except Exception:
        rel = p
    rel_str = str(rel).replace("\\", "/")
    if rel_str.startswith("09-Outputs/"):
        return None  # writing into the designated output area is always allowed
    if p.exists():
        return "file_overwrite"
    return None


def find_unconsumed_approval(ledger: list, action_type: str, target: str):
    for rec in ledger:
        if rec.get("consumed"):
            continue
        if rec.get("action_type") != action_type:
            continue
        prefix = rec.get("path_prefix", "*")
        if prefix == "*" or target.startswith(prefix):
            return rec
    return None


def main():
    raw = sys.stdin.read()
    try:
        payload = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError:
        payload = {}

    tool_name = payload.get("tool_name", "")
    tool_input = payload.get("tool_input", {}) or {}
    cwd = Path(payload.get("cwd") or ".").resolve()
    root = find_repo_root(cwd)

    action_type = None
    target = ""

    if tool_name == "Bash":
        command = tool_input.get("command", "")
        action_type = classify_bash(command)
        target = command
    elif tool_name in ("Write", "Edit"):
        file_path = tool_input.get("file_path", "")
        action_type = classify_write(file_path, cwd)
        target = file_path

    if action_type is None:
        sys.exit(0)  # not a governed action, allow

    ledger_path = root / APPROVAL_LEDGER
    ledger = load_json(ledger_path, [])
    match = find_unconsumed_approval(ledger, action_type, target)

    if match is None:
        sys.stderr.write(
            "BLOCKED by approval-gate hook.\n"
            f"Action type: {action_type}\n"
            f"Target: {target}\n"
            "No matching approval found in 09-Outputs/Logs/approvals.json.\n"
            "Per .thclaws/hooks/approval-gate.md: present the Approval Required message, "
            "wait for the user to reply 'approve', then append an approval record "
            "(action_type, path_prefix, approved_at, consumed:false) to that file "
            "before retrying this action.\n"
        )
        sys.exit(2)

    match["consumed"] = True
    match["consumed_at"] = datetime.now(timezone.utc).isoformat()
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    ledger_path.write_text(json.dumps(ledger, indent=2, ensure_ascii=False), encoding="utf-8")
    sys.exit(0)


if __name__ == "__main__":
    main()

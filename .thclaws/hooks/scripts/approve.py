#!/usr/bin/env python3
"""
approve.py — Human-owner approval CLI. THE AGENT MUST NEVER RUN THIS.

Run this in YOUR OWN terminal (not inside the agent session) to grant a
scoped, time-limited approval that the approval-gate hook will honor:

    python3 .thclaws/hooks/scripts/approve.py file_move \
        --path-prefix workspace/08-Inbox/ --ttl 15 --note "organize-files run"

    python3 .thclaws/hooks/scripts/approve.py --list
    python3 .thclaws/hooks/scripts/approve.py --revoke apr-20260707-0001

Safety:
- Refuses to run inside an agent session (CLAUDECODE env var).
- The approval-gate hook additionally hard-blocks any agent tool call that
  touches this script or the ledger, so approvals can only come from you.
- Every record has a TTL (default 15 minutes) and is consumed on first use.
"""
import argparse
import json
import os
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

LEDGER_REL = ".thclaws/approvals/approvals.json"

ACTION_TYPES = [
    "file_delete", "file_move", "file_overwrite", "bulk_file_operation",
    "send_external_email", "opaque_execution", "mcp_write_action",
]


def find_repo_root(start: Path) -> Path:
    cur = start
    for _ in range(8):
        if (cur / ".thclaws").is_dir():
            return cur
        if cur.parent == cur:
            break
        cur = cur.parent
    sys.exit("ERROR: could not find .thclaws/ upward from " + str(start))


def load_ledger(path: Path):
    if not path.exists():
        return []
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception as e:
        sys.exit(f"ERROR: ledger unreadable ({e}) — fix or remove {path}")


def save_ledger(path: Path, ledger):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(ledger, indent=2, ensure_ascii=False), encoding="utf-8")


def main():
    if os.environ.get("CLAUDECODE") or os.environ.get("CLAUDE_CODE"):
        sys.exit(
            "REFUSED: approve.py must be run by the human owner in their own "
            "terminal, never from inside an agent session."
        )

    ap = argparse.ArgumentParser(description="Grant scoped, time-limited approvals.")
    ap.add_argument("action_type", nargs="?", choices=ACTION_TYPES)
    ap.add_argument("--path-prefix", default=None,
                    help="Scope: path prefix or command substring. Use '*' only if truly unscoped.")
    ap.add_argument("--ttl", type=int, default=15, help="Minutes until this approval expires (default 15).")
    ap.add_argument("--note", default="", help="Why this is approved (audit trail).")
    ap.add_argument("--list", action="store_true", help="List ledger records.")
    ap.add_argument("--revoke", default=None, metavar="ID", help="Mark a record consumed (revoke).")
    args = ap.parse_args()

    root = find_repo_root(Path.cwd())
    ledger_path = root / LEDGER_REL
    ledger = load_ledger(ledger_path)
    now = datetime.now(timezone.utc)

    if args.list:
        if not ledger:
            print("(ledger empty)")
        for rec in ledger:
            state = "consumed" if rec.get("consumed") else (
                "EXPIRED" if rec.get("expires_at", "") < now.isoformat() else "ACTIVE")
            print(f"{rec.get('id')}  {rec.get('action_type'):22s} prefix={rec.get('path_prefix')!r:20s} "
                  f"{state:9s} note={rec.get('note', '')}")
        return

    if args.revoke:
        for rec in ledger:
            if rec.get("id") == args.revoke:
                rec["consumed"] = True
                rec["consumed_at"] = now.isoformat()
                rec["consumed_by"] = "revoked by owner"
                save_ledger(ledger_path, ledger)
                print(f"Revoked {args.revoke}")
                return
        sys.exit(f"ERROR: no record with id {args.revoke}")

    if not args.action_type:
        ap.print_help()
        sys.exit(1)
    if not args.path_prefix:
        sys.exit("ERROR: --path-prefix is required (use '*' only for genuinely unscoped approvals).")
    if args.path_prefix == "*":
        confirm = input("Unscoped approval ('*') covers ANY target of this action type. Type YES to confirm: ")
        if confirm.strip() != "YES":
            sys.exit("Cancelled.")

    seq = sum(1 for r in ledger if str(r.get("id", "")).startswith(f"apr-{now:%Y%m%d}")) + 1
    rec = {
        "id": f"apr-{now:%Y%m%d}-{seq:04d}",
        "action_type": args.action_type,
        "path_prefix": args.path_prefix,
        "approved_at": now.isoformat(),
        "expires_at": (now + timedelta(minutes=args.ttl)).isoformat(),
        "note": args.note,
        "consumed": False,
    }
    ledger.append(rec)
    save_ledger(ledger_path, ledger)
    print(f"Approved: {rec['id']}  {rec['action_type']}  scope={rec['path_prefix']!r}  "
          f"expires in {args.ttl} min")


if __name__ == "__main__":
    main()

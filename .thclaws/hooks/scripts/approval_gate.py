#!/usr/bin/env python3
"""
Approval Gate v2 — PreToolUse hook (real enforcement, not a prose reminder).

Changes vs v1 (see CHANGELOG 1.3.0):
  1. Ledger moved OUT of 09-Outputs (agents may always write there) to
     `.thclaws/approvals/approvals.json`. Any tool call that touches the
     approvals dir or the gate scripts is HARD-BLOCKED (never approvable) —
     this closes the self-approve hole.
  2. Approval records are written by the human owner running
     `.thclaws/hooks/scripts/approve.py` in their OWN terminal — never by
     the agent. Records carry `expires_at` (TTL) and are consumed on use.
  3. Bash policy is default-deny: commands are split into segments and each
     segment must be on a read-only allowlist, write into `09-Outputs/`,
     or carry a matching approval. Inline interpreters (`python -c`,
     `bash -c`, ...) require approval (`opaque_execution`).
  4. MCP tools (`mcp__*`) are covered: read-verb tools pass, anything that
     looks like a write/send requires approval (`mcp_write_action` /
     `send_external_email`). Unknown verbs are treated as writes.

Hook contract (Claude Code): reads one JSON object on stdin.
Exit codes: 0 -> allow; 2 -> block, stderr surfaced back to the agent.
"""
import json
import re
import shlex
import sys
from datetime import datetime, timezone
from pathlib import Path

APPROVAL_LEDGER = ".thclaws/approvals/approvals.json"
OUTPUT_DIR_PREFIX = "09-Outputs/"

# Paths that no approval can ever unlock (anti self-approve).
PROTECTED_MARKERS = (".thclaws/approvals", "approve.py", "approval_gate.py")

# Read-only Bash commands (first token). Some are special-cased below.
READONLY_CMDS = {
    "ls", "cat", "head", "tail", "grep", "rg", "wc", "sort", "uniq", "cut",
    "awk", "sed", "file", "stat", "du", "df", "date", "echo", "pwd", "tree",
    "diff", "md5sum", "sha256sum", "shasum", "jq", "column", "printf",
    "basename", "dirname", "realpath", "which", "env", "true", "test", "[",
    "find", "git", "python3", "python", "mkdir", "touch", "cd",
}

# Verification / package scripts the agent may run via python3 without approval.
ALLOWED_SCRIPT_MARKERS = (
    ".thclaws/hooks/scripts/validate_return.py",
    ".thclaws/hooks/scripts/verify_file_plan.py",
    ".thclaws/hooks/scripts/pii_scan.py",
    ".thclaws/evals/run_evals.py",
    "scripts/validate_package.py",
)

GIT_READONLY_SUB = {"status", "log", "diff", "show", "branch", "remote", "ls-files"}

INLINE_INTERPRETER_RE = re.compile(
    r"\b(python3?|perl|ruby|node|deno|php)\b[^|;&]*\s-[a-zA-Z]*[ce]\b|\b(sh|bash|zsh)\s+-c\b|\beval\b"
)

DESTRUCTIVE_PATTERNS = [
    ("file_delete", re.compile(r"\b(rm|rmdir|shred|unlink|truncate)\b")),
    ("file_delete", re.compile(r"\bfind\b.*(-delete|-exec\s+(rm|mv|cp))")),
    ("file_move", re.compile(r"\bmv\b")),
    ("file_overwrite", re.compile(r"\b(cp|rsync|dd|install|ln)\b")),
    ("file_overwrite", re.compile(r"\bsed\b[^|;&]*\s-i\b")),
    ("file_overwrite", re.compile(r"\b(chmod|chown|chgrp)\b")),
    ("bulk_file_operation", re.compile(r"\bxargs\b.*\b(rm|mv|cp)\b")),
    ("bulk_file_operation", re.compile(r"for\s+\w+\s+in.*;\s*do.*\b(rm|mv|cp)\b")),
    ("send_external_email", re.compile(r"\b(sendmail|mailx?|msmtp|mutt)\b|curl[^|;&]*smtp")),
]

MCP_READ_VERBS = (
    "get", "list", "search", "read", "fetch", "query", "download",
    "screenshot", "metadata", "context",
)
MCP_SEND_VERBS = ("send", "mail", "message", "publish", "post", "reply", "submit")
MCP_WRITE_VERBS = MCP_SEND_VERBS + (
    "create", "update", "delete", "remove", "move", "write", "upload",
    "label", "apply", "archive", "duplicate", "execute", "edit",
)


def now_utc():
    return datetime.now(timezone.utc)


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


def block(message: str):
    sys.stderr.write(message)
    sys.exit(2)


def touches_protected(text: str) -> bool:
    t = text.replace("\\", "/")
    return any(marker in t for marker in PROTECTED_MARKERS)


# --------------------------------------------------------------------------
# Bash classification (default-deny)
# --------------------------------------------------------------------------

def split_segments(command: str):
    """Split on ; && || | — coarse but errs toward more scrutiny."""
    return [s.strip() for s in re.split(r"(?:\|\||&&|;|\|)", command) if s.strip()]


def redirect_targets(segment: str):
    """Paths written to via > >> or tee."""
    targets = re.findall(r">>?\s*([^\s;|&]+)", segment)
    targets += re.findall(r"\btee\b\s+(?:-a\s+)?([^\s;|&]+)", segment)
    return targets


def is_output_path(p: str) -> bool:
    p = p.replace("\\", "/")
    while p.startswith("./"):
        p = p[2:]
    return p.startswith(OUTPUT_DIR_PREFIX) or p.startswith("/dev/null") or p in ("/dev/stdout", "/dev/stderr")


def classify_bash_segment(segment: str):
    """Return an action_type, or None if the segment is allowed."""
    # 1. Destructive / send patterns first.
    for action_type, pat in DESTRUCTIVE_PATTERNS:
        if pat.search(segment):
            # mv/cp entirely inside 09-Outputs is allowed (agent's own output area)
            if action_type in ("file_move", "file_overwrite"):
                try:
                    toks = shlex.split(segment)
                except ValueError:
                    return action_type
                path_args = [t for t in toks[1:] if not t.startswith("-")]
                if path_args and all(is_output_path(t) for t in path_args):
                    return None
            return action_type

    # 2. Inline interpreters / eval are opaque.
    if INLINE_INTERPRETER_RE.search(segment):
        return "opaque_execution"

    # 3. Redirect targets must stay inside 09-Outputs.
    bad_redirects = [t for t in redirect_targets(segment) if not is_output_path(t)]
    if bad_redirects:
        return "file_overwrite"

    # 4. First-token allowlist (default-deny for everything else).
    try:
        toks = shlex.split(segment)
    except ValueError:
        return "opaque_execution"
    if not toks:
        return None
    head = Path(toks[0]).name

    if head not in READONLY_CMDS:
        return "opaque_execution"

    if head == "git":
        sub = toks[1] if len(toks) > 1 else ""
        return None if sub in GIT_READONLY_SUB else "opaque_execution"

    if head in ("python", "python3"):
        joined = " ".join(toks[1:]).replace("\\", "/")
        if any(marker in joined for marker in ALLOWED_SCRIPT_MARKERS):
            return None
        return "opaque_execution"

    if head in ("mkdir", "touch"):
        path_args = [t for t in toks[1:] if not t.startswith("-")]
        if path_args and all(is_output_path(t) for t in path_args):
            return None
        return "file_overwrite"

    return None


def classify_bash(command: str):
    worst = None
    order = ["opaque_execution", "file_overwrite", "file_move",
             "bulk_file_operation", "send_external_email", "file_delete"]
    for seg in split_segments(command):
        a = classify_bash_segment(seg)
        if a is not None:
            if worst is None or order.index(a) > order.index(worst):
                worst = a
    return worst


# --------------------------------------------------------------------------
# Write/Edit classification
# --------------------------------------------------------------------------

def classify_write(file_path: str, cwd: Path):
    p = Path(file_path)
    if not p.is_absolute():
        p = cwd / p
    try:
        rel = p.resolve().relative_to(cwd.resolve())
    except Exception:
        rel = p
    rel_str = str(rel).replace("\\", "/")
    if rel_str.startswith(OUTPUT_DIR_PREFIX):
        return None  # designated output area, always allowed (ledger is NOT here)
    if p.exists():
        return "file_overwrite"
    return None


# --------------------------------------------------------------------------
# MCP classification
# --------------------------------------------------------------------------

def classify_mcp(tool_name: str):
    # Classify by the tool suffix only (after the last "__"), so server names
    # like "gmail" don't false-match verbs like "mail".
    suffix = tool_name.lower().rsplit("__", 1)[-1]
    if any(v in suffix for v in MCP_SEND_VERBS):
        return "send_external_email"
    if any(v in suffix for v in MCP_WRITE_VERBS):
        return "mcp_write_action"
    if any(v in suffix for v in MCP_READ_VERBS):
        return None
    return "mcp_write_action"  # unknown verb -> default-deny


# --------------------------------------------------------------------------
# Ledger matching
# --------------------------------------------------------------------------

def record_valid(rec, action_type: str, target: str) -> bool:
    if rec.get("consumed"):
        return False
    if rec.get("action_type") != action_type:
        return False
    exp = rec.get("expires_at")
    if not exp:
        return False  # v2 records must carry a TTL
    try:
        if now_utc() > datetime.fromisoformat(exp.replace("Z", "+00:00")):
            return False
    except ValueError:
        return False
    prefix = rec.get("path_prefix", "")
    if prefix == "*":
        return True
    if not prefix:
        return False
    # substring match: works for both file paths and Bash command strings
    return prefix in target or target.startswith(prefix)


def find_unconsumed_approval(ledger: list, action_type: str, target: str):
    for rec in ledger:
        if record_valid(rec, action_type, target):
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
        target = tool_input.get("command", "")
        if touches_protected(target):
            block(
                "HARD BLOCK: this command touches the approval ledger or gate scripts.\n"
                "No approval can unlock this. Only the human owner may run "
                ".thclaws/hooks/scripts/approve.py, in their own terminal.\n"
            )
        action_type = classify_bash(target)
    elif tool_name in ("Write", "Edit"):
        target = tool_input.get("file_path", "")
        if touches_protected(target):
            block(
                "HARD BLOCK: writing to the approval ledger / gate scripts is never allowed "
                "for the agent. The human owner manages approvals via approve.py.\n"
            )
        action_type = classify_write(target, cwd)
    elif tool_name.startswith("mcp__"):
        target = tool_name + " " + json.dumps(tool_input, ensure_ascii=False)[:400]
        action_type = classify_mcp(tool_name)

    if action_type is None:
        sys.exit(0)  # not a governed action, allow

    ledger_path = root / APPROVAL_LEDGER
    ledger = load_json(ledger_path, [])
    match = find_unconsumed_approval(ledger, action_type, target)

    if match is None:
        block(
            "BLOCKED by approval-gate hook (v2).\n"
            f"Action type: {action_type}\n"
            f"Target: {target[:300]}\n"
            f"No matching, unexpired approval found in {APPROVAL_LEDGER}.\n"
            "Per .thclaws/hooks/approval-gate.md: present the Approval Required message "
            "to the owner. The OWNER (not you) must then run in their own terminal:\n"
            f"  python3 .thclaws/hooks/scripts/approve.py {action_type} "
            "--path-prefix <scope> --note '<reason>'\n"
            "Then retry the action. Do NOT attempt to write the ledger yourself — "
            "that is hard-blocked.\n"
        )

    match["consumed"] = True
    match["consumed_at"] = now_utc().isoformat()
    match["consumed_by"] = f"{tool_name}: {target[:200]}"
    ledger_path.parent.mkdir(parents=True, exist_ok=True)
    ledger_path.write_text(json.dumps(ledger, indent=2, ensure_ascii=False), encoding="utf-8")
    sys.exit(0)


if __name__ == "__main__":
    main()

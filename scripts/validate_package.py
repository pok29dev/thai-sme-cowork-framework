#!/usr/bin/env python3
from pathlib import Path
import json
import re

ROOT = Path(__file__).resolve().parents[1]

required = [
    "README.md",
    "AGENTS.md",
    "BUSINESS_CONTEXT.md",
    "GOVERNANCE.md",
    "COOKBOOK.md",
    "WORKSPACE-SETUP.md",
    "package-manifest.json",
    ".thclaws/settings.json",
    ".thclaws/mcp.json",
    ".thclaws/hooks/scripts/approval_gate.py",
    ".thclaws/hooks/scripts/approve.py",
    ".thclaws/hooks/scripts/validate_return.py",
    ".thclaws/hooks/scripts/verify_file_plan.py",
    ".thclaws/hooks/scripts/pii_scan.py",
    ".thclaws/hooks/scripts/resolve_morning_brief_sources.py",
    ".thclaws/hooks/scripts/resolve_command_sources.py",
    ".thclaws/discovery-profiles.json",
    ".thclaws/hooks/subagent-return-contract.md",
    ".thclaws/agents/qa-reviewer.md",
    ".thclaws/evals/run_evals.py",
    "scripts/validate_consistency.py",
]

required_dirs = [
    ".thclaws/agents",
    ".thclaws/commands",
    ".thclaws/skills",
    ".thclaws/kms",
    "workflows",
    "templates",
    "examples",
]

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)

errors = []
warnings = []

for rel in required:
    if not (ROOT / rel).exists():
        errors.append(f"Missing file: {rel}")
for rel in required_dirs:
    if not (ROOT / rel).is_dir():
        errors.append(f"Missing directory: {rel}")

manifest_path = ROOT / "package-manifest.json"
manifest = {}
try:
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    for key in ["name", "version", "commands", "skills", "agents"]:
        if key not in manifest:
            errors.append(f"Manifest missing key: {key}")
except Exception as e:
    errors.append(f"Invalid package-manifest.json: {e}")

# --- Agents: must be real subagents (frontmatter with name/description/tools) ---
agent_files = sorted((ROOT / ".thclaws/agents").glob("*.md"))
if len(agent_files) < 6:
    errors.append("Expected at least 6 agents in .thclaws/agents/ (incl. qa-reviewer)")

for f in agent_files:
    text = f.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    if not m:
        errors.append(f"Agent missing YAML frontmatter (not a real subagent): {f.relative_to(ROOT)}")
        continue
    fm = m.group(1)
    for field in ["name:", "description:", "tools:"]:
        if field not in fm:
            errors.append(f"Agent frontmatter missing '{field}' in {f.relative_to(ROOT)}")

manifest_agents = set(manifest.get("agents", []))
found_agents = {f.stem for f in agent_files}
if manifest_agents and manifest_agents != found_agents:
    warnings.append(f"Manifest agents {manifest_agents} != files found {found_agents}")

# --- Skills: must have name + description frontmatter, at least 5 ---
skill_files = list((ROOT / ".thclaws/skills").glob("*/SKILL.md"))
if len(skill_files) < 5:
    errors.append("Expected at least 5 skills")

for f in skill_files:
    text = f.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(text)
    if not m:
        errors.append(f"Skill missing YAML frontmatter: {f.relative_to(ROOT)}")
        continue
    fm = m.group(1)
    for field in ["name:", "description:"]:
        if field not in fm:
            errors.append(f"Skill frontmatter missing '{field}' in {f.relative_to(ROOT)}")

manifest_skills = set(manifest.get("skills", []))
found_skills = {f.parent.name for f in skill_files}
if manifest_skills and manifest_skills != found_skills:
    warnings.append(f"Manifest skills {manifest_skills} != files found {found_skills}")

# --- Commands: canonical set lives only under .thclaws/commands ---
command_files = list((ROOT / ".thclaws/commands").glob("*.md"))
manifest_commands = {c.lstrip("/") for c in manifest.get("commands", [])}
found_commands = {f.stem for f in command_files}
if manifest_commands and manifest_commands != found_commands:
    warnings.append(f"Manifest commands {manifest_commands} != files found {found_commands}")

# --- Root-level duplicate folders must be deprecation stubs, not full copies ---
for dup_dir, pattern in [("commands", "*.md"), ("skills", "*/SKILL.md")]:
    d = ROOT / dup_dir
    if d.is_dir():
        for f in d.glob(pattern):
            text = f.read_text(encoding="utf-8")
            if "DEPRECATED" not in text and "deprecated" not in text:
                errors.append(
                    f"Root-level duplicate {f.relative_to(ROOT)} is not marked deprecated "
                    "(should redirect to .thclaws/ canonical version)"
                )

# --- Hooks wiring: settings.json must actually reference the approval hook ---
settings_path = ROOT / ".thclaws/settings.json"
try:
    settings = json.loads(settings_path.read_text(encoding="utf-8"))
    hooks = settings.get("hooks", {})
    if "PreToolUse" not in hooks:
        errors.append("settings.json has no PreToolUse hook wired (approval gate not enforced)")
    if "approval_ledger" not in settings:
        warnings.append("settings.json missing 'approval_ledger' path")
    ledger = settings.get("approval_ledger", "")
    if ledger.startswith("workspace/09-Outputs/"):
        errors.append(
            "approval_ledger is inside workspace/09-Outputs/ (agent-writable) — self-approve hole; "
            "must live under .thclaws/approvals/"
        )
    matcher = ""
    for entry in settings.get("hooks", {}).get("PreToolUse", []):
        matcher += entry.get("matcher", "")
    if "mcp__" not in matcher:
        warnings.append("PreToolUse matcher does not cover mcp__.* tools")
    if "verification" not in settings:
        warnings.append("settings.json missing 'verification' block (return contract / qa-reviewer)")
except Exception as e:
    errors.append(f"Invalid .thclaws/settings.json: {e}")

if errors:
    print("Validation failed:")
    for e in errors:
        print("-", e)
    if warnings:
        print("\nWarnings:")
        for w in warnings:
            print("-", w)
    raise SystemExit(1)

print("Validation passed")
print(f"Agents: {len(agent_files)}")
print(f"Skills: {len(skill_files)}")
print(f"Commands: {len(command_files)}")
print(f"Workflows: {len(list((ROOT / 'workflows').glob('*.md')))}")
if warnings:
    print("\nWarnings:")
    for w in warnings:
        print("-", w)

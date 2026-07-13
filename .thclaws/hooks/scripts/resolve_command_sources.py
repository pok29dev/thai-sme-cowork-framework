#!/usr/bin/env python3
"""Resolve canonical Demo command sources from machine-readable profiles."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
from datetime import date as Date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
PROFILES_PATH = ROOT / ".thclaws/discovery-profiles.json"
PERIOD_RE = re.compile(r"^\d{4}-(?:0[1-9]|1[0-2])$")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]*$")
SKU_RE = re.compile(r"^[A-Z0-9][A-Z0-9-]*$")


class DiscoveryError(ValueError):
    """A valid invocation whose source selection is unsafe or unusable."""


def display(path: Path) -> str:
    return str(path.relative_to(ROOT))


def validate_arg(value: str, arg_type: str) -> str:
    if arg_type == "date":
        if Date.fromisoformat(value).isoformat() != value:
            raise ValueError("date must be zero-padded YYYY-MM-DD")
    elif arg_type == "period" and not PERIOD_RE.fullmatch(value):
        raise ValueError("period must be YYYY-MM")
    elif arg_type == "slug" and not SLUG_RE.fullmatch(value):
        raise ValueError("customer slug must contain lowercase letters, digits or hyphens")
    elif arg_type == "sku" and not SKU_RE.fullmatch(value):
        raise ValueError("SKU must contain uppercase letters, digits or hyphens")
    elif arg_type == "positive_int" and (not value.isdigit() or int(value) <= 0):
        raise ValueError("quantity must be a positive integer")
    return value


def safe_files(path: Path, recursive: bool = False, exclude: set[str] | None = None) -> list[Path]:
    exclude = exclude or set()
    resolved = path.resolve()
    allowed = [(ROOT / "workspace").resolve(), (ROOT / ".thclaws/kms").resolve(), (ROOT / "templates").resolve()]
    if not any(resolved == base or base in resolved.parents for base in allowed):
        raise DiscoveryError(f"source outside approved roots: {path}")
    if path.is_symlink():
        raise DiscoveryError(f"symlink source is not allowed: {path}")
    if path.is_file():
        return [path]
    if not path.is_dir():
        return []
    candidates = path.rglob("*") if recursive else path.glob("*")
    files = []
    for candidate in candidates:
        if candidate.name in exclude or candidate.name.startswith("."):
            continue
        if candidate.is_symlink():
            raise DiscoveryError(f"symlink candidate is not allowed: {candidate}")
        if candidate.is_file():
            files.append(candidate)
    return sorted(files)


def hash_item(path: Path, role: str, override: bool) -> dict:
    data = path.read_bytes()
    if not data:
        raise DiscoveryError(f"empty source: {path}")
    return {"role": role, "path": display(path.resolve()), "sha256": hashlib.sha256(data).hexdigest(), "override": override}


def resolve_role(role: str, spec: dict, values: dict) -> list[Path]:
    kind = spec["kind"]
    if kind == "exact":
        path = ROOT / spec["path"].format(**values)
        return safe_files(path)
    if kind == "glob":
        files = []
        for path in sorted(ROOT.glob(spec["pattern"].format(**values))):
            files.extend(safe_files(path))
        return files
    if kind == "first_unique":
        matches = [ROOT / item.format(**values) for item in spec["paths"]]
        matches = [path for path in matches if path.is_file() and not path.is_symlink()]
        if len(matches) > 1:
            raise DiscoveryError(f"ambiguous role {role}: {', '.join(map(str, matches))}")
        return safe_files(matches[0]) if matches else []
    if kind == "first_tree":
        roots = [ROOT / item.format(**values) for item in spec["paths"]]
        roots = [path for path in roots if path.is_dir() and not path.is_symlink()]
        if len(roots) > 1:
            raise DiscoveryError(f"ambiguous role {role}: multiple customer roots")
        return safe_files(roots[0], recursive=True) if roots else []
    if kind == "direct_files":
        return safe_files(ROOT / spec["path"].format(**values), exclude=set(spec.get("exclude", [])))
    raise ValueError(f"unknown selector kind: {kind}")


def role_extensions(spec: dict) -> set[str]:
    """Derive the override file-type contract from the profile selector."""
    selectors = [spec[key] for key in ("path", "pattern") if key in spec] + spec.get("paths", [])
    return {Path(value).suffix.lower() for value in selectors if Path(value).suffix}


def resolve(command: str, raw_args: list[str], source_overrides: list[str], plan_only: bool, command_options: dict | None = None) -> dict:
    profiles_doc = json.loads(PROFILES_PATH.read_text(encoding="utf-8"))
    profile = profiles_doc["profiles"].get(command)
    if not profile:
        raise ValueError(f"unsupported discovery command: {command}")
    arg_specs = profile.get("args", [])
    if len(raw_args) != len(arg_specs):
        raise ValueError(f"expected syntax: {profile['syntax']}")
    values = {spec["name"]: validate_arg(value, spec["type"]) for spec, value in zip(arg_specs, raw_args)}
    command_options = command_options or {}
    supplied_options = set(command_options) | ({"plan_only"} if plan_only else set())
    unsupported = supplied_options - set(profile.get("allowed_options", []))
    if unsupported:
        raise ValueError(f"unsupported option for {command}: {', '.join(sorted(unsupported))}")
    if command == "organize-files" and not plan_only:
        raise ValueError("organize-files Demo requires --plan-only")

    overrides: dict[str, str] = {}
    for item in source_overrides:
        if "=" not in item:
            raise ValueError("--source must use role=workspace/path")
        role, path = item.split("=", 1)
        if role in overrides:
            raise ValueError(f"duplicate --source role: {role}")
        if role not in profile["roles"]:
            raise ValueError(f"unknown source role: {role}")
        overrides[role] = path

    selected = []
    missing = []
    rejected = []
    for role, spec in profile["roles"].items():
        is_override = role in overrides
        if is_override:
            override_path = Path(overrides[role])
            if override_path.is_absolute():
                raise ValueError("--source path must be repository-relative")
            if ".." in override_path.parts:
                raise ValueError("--source path traversal ('..') is not allowed")
            resolved_override = (ROOT / override_path).resolve()
            workspace_root = (ROOT / "workspace").resolve()
            if not (resolved_override == workspace_root or workspace_root in resolved_override.parents):
                raise ValueError("--source override must stay under workspace/")
            many = spec["kind"] in {"glob", "first_tree", "direct_files"}
            paths = safe_files(ROOT / override_path, recursive=many)
            if not many and len(paths) > 1:
                raise DiscoveryError(f"ambiguous override for single-file role {role}")
            if not many and (ROOT / override_path).is_dir():
                raise DiscoveryError(f"single-file role {role} cannot use a directory override")
            allowed_extensions = role_extensions(spec)
            invalid_types = [path for path in paths if allowed_extensions and path.suffix.lower() not in allowed_extensions]
            if invalid_types:
                names = ", ".join(display(path.resolve()) for path in invalid_types)
                raise DiscoveryError(f"invalid file type for role {role}: {names}")
        else:
            paths = resolve_role(role, spec, values)
        if command == "client-brief" and role == "customer_history":
            kept = []
            for path in paths:
                match = re.match(r"^(\d{4}-\d{2}-\d{2})_", path.name)
                if match and match.group(1) > values["as_of"]:
                    rejected.append({"role": role, "path": display(path.resolve()), "reason": "after_as_of"})
                else:
                    kept.append(path)
            paths = kept
        if not paths and spec.get("required"):
            missing.append({"role": role, "required": True})
        for path in paths:
            selected.append(hash_item(path, role, is_override))

    selected.sort(key=lambda item: (item["role"], item["path"]))
    if missing:
        status = "BLOCKED_SOURCE_DISCOVERY"
    elif command == "organize-files" and not selected:
        status = profile.get("empty_status", "NO_OP")
    else:
        optional_missing = [role for role, spec in profile["roles"].items() if not spec.get("required") and not any(item["role"] == role for item in selected)]
        status = "PARTIAL" if optional_missing else "PASS"
    return {
        "command": command,
        "profile_version": profiles_doc["profile_version"],
        "syntax": profile["syntax"],
        "arguments": values,
        "command_options": {**command_options, **({"plan_only": True} if plan_only else {})},
        "override_mode": "replace-role-default",
        "overrides": overrides,
        "status": status,
        "selected": selected,
        "rejected": sorted(rejected, key=lambda item: (item["role"], item["path"])),
        "missing": missing,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command")
    parser.add_argument("params", nargs="*")
    parser.add_argument("--source", action="append", default=[])
    parser.add_argument("--plan-only", action="store_true")
    parser.add_argument("--print-colors", type=int)
    parser.add_argument("--discount-request", type=float)
    parser.add_argument("--verify-manifest", help="Re-hash a saved discovery manifest before the workflow reads sources")
    args = parser.parse_args()
    try:
        options = {key: value for key, value in {"print_colors": args.print_colors, "discount_request": args.discount_request}.items() if value is not None}
        if args.print_colors is not None and args.print_colors <= 0:
            raise ValueError("--print-colors must be a positive integer")
        if args.discount_request is not None and (not math.isfinite(args.discount_request) or not 0 <= args.discount_request <= 100):
            raise ValueError("--discount-request must be a finite percentage from 0 to 100")
        result = resolve(args.command.lstrip("/"), args.params, args.source, args.plan_only, options)
        if args.verify_manifest:
            previous = json.loads(Path(args.verify_manifest).read_text(encoding="utf-8"))
            bound_fields = ("command", "profile_version", "arguments", "command_options", "override_mode", "overrides", "status", "selected", "rejected", "missing")
            previous_bound = {key: previous.get(key) for key in bound_fields}
            current_bound = {key: result.get(key) for key in bound_fields}
            if previous_bound != current_bound:
                result = {
                    "status": "BLOCKED_SOURCE_CHANGED",
                    "previous": previous.get("selected", []),
                    "current": result.get("selected", []),
                }
    except DiscoveryError as exc:
        print(json.dumps({"status": "BLOCKED_SOURCE_DISCOVERY", "error": str(exc)}, ensure_ascii=False, indent=2))
        raise SystemExit(1)
    except (ValueError, OSError, UnicodeError, json.JSONDecodeError) as exc:
        print(json.dumps({"status": "INVALID_ARGUMENT_OR_SOURCE", "error": str(exc)}, ensure_ascii=False, indent=2))
        raise SystemExit(2)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["status"] in {"PASS", "PARTIAL", "NO_OP"} else 1)


if __name__ == "__main__":
    main()

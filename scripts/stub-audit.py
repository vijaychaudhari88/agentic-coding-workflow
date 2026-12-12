#!/usr/bin/env python3
"""Deterministic zero-token quality, stub, skill, and link auditor."""

from __future__ import annotations

import argparse
import ast
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent

SKIP_PREFIXES = (
    "temp_repos/",
    "build/",
    "graphify-out/",
    "graphify-results/",
    "mapping-results/",
    "research-study/",
    "vendor/",
    ".git/",
    "node_modules/",
    "__pycache__/",
)

SKIP_TOP_DIRS = {
    "temp_repos",
    "build",
    "graphify-out",
    "graphify-results",
    "mapping-results",
    "research-study",
    "vendor",
    ".git",
    "node_modules",
    "__pycache__",
}

CODE_EXTS = {".py", ".sh", ".js", ".ts", ".tsx", ".mjs", ".cjs"}
IGNORE_FILENAMES = {".gitignore", ".ignore", ".agentignore", ".graphifyignore"}

STUB_PATTERN = re.compile(
    r"(?:"
    + r"#\s*(?:TO" + r"DO|FIX" + r"ME|X" + r"XX|HA" + r"CK)\b"
    + r"|//\s*(?:TO" + r"DO|FIX" + r"ME|X" + r"XX|HA" + r"CK)\b"
    + r"|/\*\s*(?:existing code remains|rest of code|\.\.\.)\s*\*/"
    + r"|\bNotImplemented" + r"Error\b"
    + r")",
    re.IGNORECASE,
)

SECRET_PATTERN = re.compile(
    r"(?:"
    + r"sk-ant-[A-Za-z0-9_-]{16,}"
    + r"|sk-proj-[A-Za-z0-9_-]{16,}"
    + r"|ghp_[A-Za-z0-9]{20,}"
    + r"|github_pat_[A-Za-z0-9_]{20,}"
    + r"|AKIA[0-9A-Z]{16}"
    + r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    + r")"
)

LEDGER_REQUIRED_SECTIONS = [
    "Modified Files",
    "Active Modules",
    "Active Errors",
    "Architectural Invariants",
    "Pending Tasks",
    "Operational Constraints",
]

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
INLINE_CODE_RE = re.compile(r"`[^`]*`")
MAX_STAGED_BYTES = 95 * 1024 * 1024


def has_nested_git_dir(path: Path) -> bool:
    cur = path.parent
    while cur != ROOT and cur.is_relative_to(ROOT):
        if (cur / ".git").exists():
            return True
        cur = cur.parent
    return False


def audit_staged_git_safety() -> list[str]:
    errors: list[str] = []
    res = subprocess.run(
        ["git", "diff", "--cached", "--raw", "-z"],
        cwd=ROOT,
        capture_output=True,
        check=False,
    )
    if res.returncode != 0:
        return errors

    records = res.stdout.split(b"\x00")
    i = 0
    while i < len(records):
        meta = records[i].decode("utf-8", errors="replace").strip()
        i += 1
        if not meta:
            continue
        if not meta.startswith(":"):
            continue
        parts = meta.split()
        if len(parts) < 5 or i >= len(records):
            continue
        new_mode = parts[1]
        status = parts[4]
        rel = records[i].decode("utf-8", errors="replace")
        i += 1
        if status.startswith(("R", "C")) and i < len(records):
            rel = records[i].decode("utf-8", errors="replace")
            i += 1
        if status.startswith("D"):
            continue
        if new_mode == "160000":
            errors.append(f"{rel}: staging nested git repository/gitlink (mode 160000) is forbidden")
            continue
        if "/temp_repos/" in f"/{rel}/" or "/graphify-out/" in f"/{rel}/":
            errors.append(f"{rel}: staging local-only cloned repo or graphify-out path is forbidden")
            continue
        candidate = ROOT / rel
        if candidate.exists() and has_nested_git_dir(candidate):
            errors.append(f"{rel}: file sits inside a nested .git cloned repository")
        elif candidate.exists() and candidate.is_file():
            size = candidate.stat().st_size
            if size > MAX_STAGED_BYTES:
                errors.append(
                    f"{rel}: staged file is {size / (1024 * 1024):.1f} MB (>95 MB GitHub safety cap)"
                )
    return errors


def is_skipped(rel: str) -> bool:
    return any(rel.startswith(prefix) for prefix in SKIP_PREFIXES)


def get_staged_files() -> list[Path]:
    res = subprocess.run(
        ["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if res.returncode != 0:
        return []
    return [ROOT / line.strip() for line in res.stdout.splitlines() if line.strip()]


def get_workspace_files() -> list[Path]:
    files: list[Path] = []
    for dirpath, dirnames, filenames in os.walk(ROOT, topdown=True):
        rel_dir = Path(dirpath).relative_to(ROOT).as_posix()
        if rel_dir == ".":
            dirnames[:] = sorted(d for d in dirnames if d not in SKIP_TOP_DIRS)
        else:
            dirnames[:] = sorted(
                d for d in dirnames if d not in {".git", "node_modules", "__pycache__", ".venv"}
            )
        for name in sorted(filenames):
            path = Path(dirpath) / name
            rel = path.relative_to(ROOT).as_posix()
            if not is_skipped(rel):
                files.append(path)
    return files


def audit_code_file(path: Path, rel: str) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8", errors="replace")

    for idx, line in enumerate(text.splitlines(), 1):
        if "audit:allow" in line:
            continue
        if STUB_PATTERN.search(line):
            errors.append(f"{rel}:{idx}: forbidden stub or placeholder pattern")

    if path.suffix == ".py":
        try:
            ast.parse(text, filename=rel)
        except SyntaxError as exc:
            errors.append(f"{rel}:{exc.lineno}: Python syntax error: {exc.msg}")
    elif path.suffix == ".sh":
        res = subprocess.run(
            ["bash", "-n", str(path)],
            capture_output=True,
            text=True,
            check=False,
        )
        if res.returncode != 0:
            errors.append(f"{rel}: bash syntax error: {res.stderr.strip()}")
    return errors


def audit_secret(path: Path, rel: str) -> list[str]:
    text = path.read_text(encoding="utf-8", errors="replace")
    errors: list[str] = []
    for idx, line in enumerate(text.splitlines(), 1):
        if SECRET_PATTERN.search(line):
            errors.append(f"{rel}:{idx}: potential hardcoded credential/secret detected")
    return errors


def audit_agents_md() -> list[str]:
    agents = ROOT / "AGENTS.md"
    if not agents.exists():
        return ["AGENTS.md: missing root instruction file"]
    lines = agents.read_text(encoding="utf-8").splitlines()
    if len(lines) >= 200:
        return [f"AGENTS.md: {len(lines)} lines (must stay strictly < 200 lines)"]
    return []


def audit_ledger_md() -> list[str]:
    ledger = ROOT / "CONTEXT_LEDGER.md"
    if not ledger.exists():
        return ["CONTEXT_LEDGER.md: missing anchored context ledger"]
    text = ledger.read_text(encoding="utf-8")
    missing = [sec for sec in LEDGER_REQUIRED_SECTIONS if sec not in text]
    if missing:
        return [f"CONTEXT_LEDGER.md: missing invariant section(s): {', '.join(missing)}"]
    return []


def audit_skill_md(path: Path, rel: str) -> list[str]:
    errors: list[str] = []
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if len(lines) >= 500:
        errors.append(f"{rel}: {len(lines)} lines (SKILL.md body should be < 500 lines)")
    if not lines or lines[0].strip() != "---":
        return errors + [f"{rel}: missing YAML frontmatter"]
    try:
        end_idx = lines.index("---", 1)
    except ValueError:
        return errors + [f"{rel}: unterminated YAML frontmatter"]

    fm_lines = lines[1:end_idx]
    name_val = None
    for idx, line in enumerate(fm_lines):
        if line.startswith("name:"):
            name_val = line.split(":", 1)[1].strip().strip("\"'")
        elif line.startswith("allowed-tools:"):
            rhs = line.split(":", 1)[1].strip()
            if rhs.startswith("[") or "," in rhs:
                errors.append(f"{rel}: allowed-tools must be a space-separated string, not list/comma")
            if rhs == "" and idx + 1 < len(fm_lines) and fm_lines[idx + 1].lstrip().startswith("- "):
                errors.append(f"{rel}: allowed-tools must be a space-separated string, not YAML list")
    expected_dir = path.parent.name
    if name_val != expected_dir:
        errors.append(f"{rel}: frontmatter name '{name_val}' != directory '{expected_dir}'")
    return errors


def check_markdown_links(md_dirs: list[Path]) -> list[str]:
    errors: list[str] = []
    targets: list[Path] = []
    for base in md_dirs:
        if base.is_file():
            targets.append(base)
        elif base.is_dir():
            targets.extend(sorted(base.rglob("*.md")))

    for md in targets:
        rel_md = md.relative_to(ROOT).as_posix()
        text = md.read_text(encoding="utf-8", errors="replace")
        in_fence = False
        for idx, line in enumerate(text.splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("```") or stripped.startswith("~~~"):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            scan_line = INLINE_CODE_RE.sub("", line)
            for match in LINK_RE.finditer(scan_line):
                raw = match.group(1).strip()
                if not raw or raw.startswith(("http://", "https://", "mailto:", "#")):
                    continue
                target_part = unquote(raw.split("#", 1)[0].strip())
                if not target_part:
                    continue
                resolved = (md.parent / target_part).resolve()
                if not resolved.exists():
                    errors.append(f"{rel_md}:{idx}: broken relative link -> {raw}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic workspace guardrail audit")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--staged", action="store_true", help="Audit staged git files")
    mode.add_argument("--all", action="store_true", help="Audit tracked/workspace files")
    mode.add_argument("--paths", nargs="+", help="Audit specific paths")
    parser.add_argument("--check-links", action="store_true", help="Validate relative links in study & root docs")
    args = parser.parse_args()

    if args.staged:
        candidates = get_staged_files()
    elif args.all:
        candidates = get_workspace_files()
    else:
        candidates = [(ROOT / p).resolve() for p in args.paths]

    errors: list[str] = []
    if args.staged:
        errors.extend(audit_staged_git_safety())

    for path in candidates:
        if not path.exists() or not path.is_file():
            continue
        rel = path.relative_to(ROOT).as_posix()
        if is_skipped(rel):
            continue
        if path.suffix in CODE_EXTS:
            errors.extend(audit_code_file(path, rel))
        if path.suffix in CODE_EXTS or path.suffix in {".md", ".json", ".yaml", ".yml", ".toml"} or path.name in IGNORE_FILENAMES:
            errors.extend(audit_secret(path, rel))
        if path.name == "SKILL.md":
            errors.extend(audit_skill_md(path, rel))

    if args.all or any(p.name in {"AGENTS.md", "CONTEXT_LEDGER.md"} for p in candidates):
        errors.extend(audit_agents_md())
        errors.extend(audit_ledger_md())

    if args.check_links:
        link_roots = [
            ROOT / "AGENTS.md",
            ROOT / "CONTEXT_LEDGER.md",
            ROOT / "skills",
            ROOT / "research-study" / "README.md",
            ROOT / "research-study" / "token-economy-optimization",
        ]
        errors.extend(check_markdown_links(link_roots))

    if errors:
        print(f"AUDIT FAILED ({len(errors)} issue(s)):", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print(f"AUDIT PASSED ({len(candidates)} file(s) checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())

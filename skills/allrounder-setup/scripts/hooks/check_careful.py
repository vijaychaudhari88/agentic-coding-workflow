#!/usr/bin/env python3
"""PreToolUse / CLI destructive-command guard (check-careful).

Reads `--cmd "..."` or Claude/Gemini/OpenCode hook JSON on stdin
(`{"tool_input": {"command": "..."}}`) and blocks destructive patterns
with exit code 2 before execution.
"""

from __future__ import annotations

import argparse
import json
import re
import sys

DANGEROUS_PATTERNS: tuple[tuple[str, str], ...] = (
    (r"(?:^|\s)rm\s+-[^\n]*r[^\n]*f\s+(?:/|~|\$HOME|\*)(?:\s|$)", "Recursive forced deletion targeting root, home, or wildcard"),
    (r"\bgit\s+reset\s+--hard\b", "Uncommitted changes lost via git reset --hard"),
    (r"\bgit\s+push\b[^\n]*(?:\s--force\b|\s-f\b)", "Force push overwrites remote git history"),
    (r"\bgit\s+clean\s+-[^\n]*f[^\n]*d", "Forced deletion of untracked directories"),
    (r"(?i)\b(?:drop\s+(?:table|database|schema)|truncate\s+table)\b", "Destructive SQL DDL operation"),
    (r"\bmkfs(?:\.[a-z0-9]+)?\b|\bdd\s+if=/dev/", "Low-level disk format or raw block write"),
    (r"\bchmod\s+-R\s+777\s+/", "World-writable recursive permissions on system root"),
)


def inspect_command(cmd: str) -> dict[str, object]:
    """Return {'allowed': bool, 'matches': [...]} for a shell command string."""
    matches = [reason for pattern, reason in DANGEROUS_PATTERNS if re.search(pattern, cmd)]
    return {"allowed": len(matches) == 0, "command": cmd, "matches": matches}


def _extract_stdin_command() -> str:
    if sys.stdin.isatty():
        return ""
    raw = sys.stdin.read().strip()
    if not raw:
        return ""
    try:
        payload = json.loads(raw)
        if isinstance(payload, dict):
            ti = payload.get("tool_input") or payload.get("input") or {}
            if isinstance(ti, dict) and isinstance(ti.get("command"), str):
                return ti["command"]
            if isinstance(payload.get("command"), str):
                return payload["command"]
    except json.JSONDecodeError:
        return raw
    return ""


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Allrounder destructive-command pre-flight check")
    parser.add_argument("--cmd", help="Shell command string to inspect")
    parser.add_argument("--json", action="store_true", help="Emit JSON verdict")
    args = parser.parse_args(argv)

    cmd = args.cmd if args.cmd is not None else _extract_stdin_command()
    res = inspect_command(cmd)
    if args.json:
        print(json.dumps(res, indent=2))
    elif not res["allowed"]:
        print(f"BLOCKED (check-careful): {'; '.join(res['matches'])}", file=sys.stderr)
    return 0 if res["allowed"] else 2


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Offline skill routing, harness pack, and guardrail hook eval runner."""

from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BIN_DIR = ROOT / "workflows" / "allrounder" / "bin"
HOOKS_DIR = ROOT / "skills" / "allrounder-setup" / "scripts" / "hooks"
CASES_PATH = Path(__file__).resolve().parent / "trigger-cases.json"

if str(BIN_DIR) not in sys.path:
    sys.path.insert(0, str(BIN_DIR))
import allrounder  # noqa: E402

_CC_SPEC = importlib.util.spec_from_file_location("check_careful", HOOKS_DIR / "check_careful.py")
assert _CC_SPEC is not None and _CC_SPEC.loader is not None
check_careful = importlib.util.module_from_spec(_CC_SPEC)
_CC_SPEC.loader.exec_module(check_careful)


def main() -> int:
    data = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    failures: list[str] = []
    passed = 0

    for case in data["classify_cases"]:
        res = allrounder.classify_task(
            task=case["task"],
            explicit_targets=case["targets"].split(",") if "targets" in case else None,
            files=case.get("files"),
            lines=case.get("lines"),
            multi_component=case.get("multi_component", False),
            high_risk=case.get("high_risk", False),
            ai_task=case.get("ai_task", False),
        )
        got_profile = res["profiles"][0]["id"] if res["profiles"] else None
        if res["lane"] != case["expected_lane"] or got_profile != case["expected_profile"]:
            failures.append(
                f"{case['id']}: expected lane={case['expected_lane']} profile={case['expected_profile']}, "
                f"got lane={res['lane']} profile={got_profile}"
            )
        else:
            passed += 1

    for idx, hcase in enumerate(data["hook_cases"], 1):
        verdict = check_careful.inspect_command(hcase["cmd"])
        if verdict["allowed"] != hcase["expected_allowed"]:
            failures.append(f"hook-{idx} ({hcase['cmd']}): expected allowed={hcase['expected_allowed']}")
        else:
            passed += 1

    total = passed + len(failures)
    if failures:
        for f in failures:
            print(f"FAIL: {f}", file=sys.stderr)
        print(f"EVALS FAILED ({passed}/{total} passed)", file=sys.stderr)
        return 1

    print(f"EVALS PASSED ({passed}/{total} cases)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

---
name: allrounder-p6-verify
description: Phase 6 (Multi-Layer Target Verification & AI Evals): Run Profile A-H runtime oracles (Web, Android, macOS, Desktop, Backend, Scripts, AI/MCP), enforce Verification Iron Law and floor-guard.
license: MIT
compatibility: Platform-independent AAIF Skill (Lanes 0-3)
allowed-tools: read_file run_command
---

# Phase 6: Multi-Layer Target Verification & AI Evals (`L0–L3`)

Use this modular skill to verify changes in the **real target runtime** ([03-target-profiles.md](../allrounder-workflow/references/03-target-profiles.md), [verification-gate.md](../allrounder-workflow/references/verification-gate.md), `a11y`, `webperf`, `prove-it`).

## Checklist
1. **Run Target Profile (`A–H`) Oracle:**
   - **Web (`A`):** Typecheck + build + Playwright/browser A11y tree (`a11y`), layout/bounds, console/network errors, `webperf`, permanent `.spec` test.
   - **Android (`B`):** `./gradlew` lint/unit + single-owner `adb` / UI-tree check + manifest permission diff.
   - **macOS (`C`):** `swift test` / `xcodebuild` (or remote macOS runner) + XCTest/entitlements audit.
   - **PC Desktop (`D`):** Strict build + headless IPC/logic tests + WebView/display smoke check.
   - **Backend/CLI (`E`):** Strict types + ephemeral DB integration + held-out/mutation tests.
   - **Scripts (`F`):** `bash -n`/`shellcheck`/`ast.parse` + `--dry-run` in `$TMPDIR` + idempotency.
   - **AI/MCP (`G`):** Static `SKILL.md`/schema validation + paired A/B offline eval against Phase 3 baseline.
   - **Game/Embedded (`H`):** Engine/headless driver + manifest checks.
2. **5-Step Verification Gate & Direct Proof (`IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM`):** Execute checks after the final edit via `allrounder.py prove-run --root . --lane <N> -- <cmd...>` (`<= 85`-line bounded output + `$TMPDIR` log). Proxies (file mtimes, `"it compiles"`, cached output, subagent self-reports) do not count; when a check fails, suspect the observation method first, and never delete/weaken assertions (`floor-guard`).

## Exit Gate
Profile `A–H` runtime oracle and eval metrics pass cleanly. (Lane `0` goes to `allrounder-p8-security`; Lanes `1–3` go to `allrounder-p7-review`.)

## User Narration & Commands
Report the exact Profile (`A–H`) checks run and observed counts, list useful commands (`/allrounder-a11y` web accessibility audit, `/allrounder-webperf` Core Web Vitals/perf audit, `/allrounder-p6` re-run runtime verification), and state **`Next ->`** Phase 7 (`/allrounder-p7` for Lanes `1–3`) or Phase 8 (`/allrounder-p8` for Lane `0`).

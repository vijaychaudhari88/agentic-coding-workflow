---
name: allrounder-p9-release
description: Phase 9 (Release, Telemetry, SRE Replay & Compound Learning): Emit HEAD-bound ship receipt, update CONTEXT_LEDGER.md, track shortcut debt, and convert /retro lessons into lints/hooks.
license: MIT
compatibility: Platform-independent AAIF Skill (Lanes 0-3)
allowed-tools: read_file edit_file write_file run_command
---

# Phase 9: Release, Telemetry, SRE Replay & Compound Learning (`L0–L3`)

Use this modular skill to close every task cleanly (`show-me-your-work`, `finishing-a-development-branch`, `handoff`, `retro`, `ponytail-debt`).

## Checklist
1. **`HEAD`-Bound Ship Receipt (`show-me-your-work`):** Cite exact commands run *after* the last edit, observed pass/fail/skip counts, and `git rev-parse --short HEAD` (plus `finishing-a-development-branch` cleanup if on a feature branch).
2. **Ledger & Debt Tracking:** Update all 6 sections of `CONTEXT_LEDGER.md` (`handoff`) and record any intentional shortcuts with `shortcut: <ceiling>, <trigger>` (`ponytail-debt`).
3. **Compound Learning (`/retro`):** Convert recurring friction or review catches into permanent lints, tests, pre-commit hooks, or skill rules (`encode-lessons-in-structure`).

## Exit Gate
Verification receipt is bound to current code state, `CONTEXT_LEDGER.md` is updated, and `/retro` improvements are codified.

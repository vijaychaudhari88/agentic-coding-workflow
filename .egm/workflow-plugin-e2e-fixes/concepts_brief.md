# Fix the Allrounder workflow plugin defects found in the E2E test

* **Author:** Vijay Chaudhari
* **Date:** 2026-12-13

## Overview

An end-to-end test of the Allrounder workflow plugin (install → scaffold → P1–P9 on a React Pomodoro app) found 1 blocker, 4 majors, and a set of minors. All 24 findings are now GitHub issues #1–#24 in `vijaychaudhari88/agentic-coding-workflow`. This design covers fixing the blocker and the four majors in the plugin source; the minors stay as tickets.

The workflow itself worked and found real app bugs. The plugin, as installed, has one defect that stops everything: the CLI imports a module the installer never ships.

## Analysis

The five in-scope issues share a theme: the plugin is correct in the source workspace but wrong once installed or driven by a fresh-context agent.

- **#1 (blocker):** `allrounder.py` resolves `vendor_upstream` from `parents[3]/scripts/`, which exists only in the source checkout. Installed under `.opencode/skills/`, that path is `<workspace>/.opencode/scripts/` and the module is absent. Every command crashes.
- **#3 (major):** scaffolded docs and skill cross-references assume a bare `skills/` directory, but harness installs put the pack under `.opencode/skills/` (or `.claude/skills/`, …). Documented commands fail as written.
- **#7 (major):** `check-gate --artifact` globs `workflow-run/P<N>-*.md`, so mandated auxiliary artifacts like `P1-capabilities.md` are judged against the phase-artifact schema.
- **#12 (major):** the gate policy demands `Result=PARTIAL` for non-`real` oracles, but the enum and validator accept only PASS/FAIL/N/A. A green static+DOM run can never be PASS.
- **#15 (major):** the proof-receipt fingerprint includes `CONTEXT_LEDGER.md` and `SPEC.md`, which the orchestrator legitimately edits between phases, so receipts go stale with zero app changes.

Counter-argument to consider: #12 and #15 could be "documented behavior" instead of bugs. They are not: #12 makes a required policy unsatisfiable, and #15 punishes the ledger contract the workflow mandates. Both need a source change.

## Goals vs. Non-Goals

* **In-Scope Goals:** fix #1, #3, #7, #12, #15 in the plugin source with tests; keep the installed CLI working from any harness layout; make the artifact gate reject only real phase artifacts; make green static/DOM verification recordable as PASS; keep receipts valid across orchestrator ledger edits.
* **Out-of-Scope Non-Goals:** the other 19 tickets (minors, docs, environment limits); re-running the full E2E; exporting/pushing the plugin repo; changing the Lane model or the phase count.

## Alternatives Weighed

* **Patch only the installed copy in the test workspace:** rejected by author — it hides the defect and breaks on the next install.
- **Ship `vendor_upstream.py` as a second bin file and keep the `parents[3]` path:** rejected by author — still layout-dependent; a package-relative import is the root-cause fix.
- **Make `--artifact` accept any file by loosening the schema:** rejected by author — weakens the gate instead of fixing the glob.
- **Remove the PARTIAL policy instead of extending the enum:** viable, but it loses the distinction between real and fallback oracles; extending the enum keeps the information.
- **Tell users to update the ledger only after the last receipt:** rejected by author — contradicts the ledger contract and loses state on interruption.

## Key Decisions & Staging for Next Steps

- All five fixes go in one design and one review, implemented as five independent commits (one per issue) so each can be reverted alone.
- Each fix needs a regression test in the existing unit suites (`test_update_system.py`, `test_adoption_check.py`, `test_allrounder.py`).
- Ticket links: #1, #3, #7, #12, #15 are closed by this work; #2, #4–#6, #8–#11, #13–#14, #16–#24 remain open.

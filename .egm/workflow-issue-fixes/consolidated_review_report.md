# Consolidated EGM Review Report — Allrounder Workflow Hardening

**Target:** `.egm/workflow-issue-fixes/design_draft.md` (283 lines)
**Process:** 9-stage EGM review (2 parallel Goldfish reviewers per stage, max 2 concurrent)
**Date:** 2026-12-10

---

## Executive Summary

**The design is not approvable.** All nine review stages converge on the same structural holes:

1. **Three persistent Blockers** (BL-1, BL-2, BL-3 from Stage 5; confirmed by Stages 7, 8, 9) — the new checks do not observe what they claim to guarantee.
2. **Five additional Blockers** from Stage 9 — capability probe, non-interactive stop, and missing wiring.
3. **29+ Major findings** — premises contradict the codebase, data models missing, gates unwired, migration absent.

The design correctly names the right contracts (ledger, artifact, severity/risk, capability, non-interactive, receipt) but applies its own medicine unevenly: several guarantees are enforced only by prose.

---

## All Blockers (8 total)

| ID | Stage | Finding | Fix Direction |
|---|---|---|---|
| **BL-1** | 5,7,8,9 | Receipt exclusion not shared between `prove-run` and `check-gate` (T2) | Pass excludes through shared `_compute_workspace_fingerprint`, persist in receipt (schema v2), replay in `check-gate`, cover `os.walk` path |
| **BL-2** | 5,7,8,9 | G6 (host limits) is a policy sentence, not a gate — artifact has no `Oracle` column | Add per-AC `Oracle` column; P6 probe emits JSON; validation rejects PASS when `Oracle != real` without approved override |
| **BL-3** | 5,7,8,9 | `check-artifact` created but never wired into an exit gate | Make `check-gate` the mediator validating current + completed phases; define `ARTIFACT_INVALID`/`ARTIFACT_MISSING` codes |
| **BL-4** | 7,9 | Capability probe cannot see the tools it reports (T5) | Define capability registry (PATH command, skill installed, MCP connected) with fallback per capability; extend `doctor --json` |
| **BL-5** | 7,9 | Non-interactive stop has no durable resume state (T6) | Define stable `DECISIONS NEEDED` block, `Status: BLOCKED` + exit code, write `workflow-run/P<N>-state.json` before stopping |
| **BL-6** | 8 | Ledger/artifact ordering deadlock + no crash recovery (T1, T3) | Define apply point (phase boundary), run strict checks only after apply, add reconcile mode, make deltas idempotent |
| **BL-7** | 8 | Ignore assertions test wrong mechanism (T9) | Assert with `rg --files` (positive: deps/build ignored; negative: lockfiles visible), fix all scaffolded ignore files |
| **BL-8** | 8 | Verification plan not reproducible (line 278c) | Check in sanitized golden fixtures under `workflows/allrounder/tests/fixtures/` or generate synthetic artifacts |

---

## Top Majors (must resolve before approval)

| ID | Stage | Finding | Fix Direction |
|---|---|---|---|
| **CM-1** | 7 | No Risks & Mitigations section | Add `## Risks & Mitigations` table with 6+ risks from the design's own changes |
| **CM-2** | 7 | Alternatives not documented for open decisions (Q1-Q3) | Resolve Q1-Q3 with trade-offs, or record each as a decision with alternatives/rejection reasons |
| **CM-3** | 7,8 | No traceability + unsourced metrics (74 items, 103 tests) | Appendix friction→T mapping; `Goal\|Tasks\|CUJ\|Verification` table; cite run record or drop metrics |
| **CM-4** | 7,8,9 | Stub-scan premise false — `check-gate` already scans with `STUB_REGEX` + `audit:allow` | Restate delta as diff-scoped new-stub detection; reuse regex; define baseline (HEAD or `--baseline`) |
| **CM-5** | 7,8,9 | Unborn-HEAD premise wrong; `--baseline` undefined | Keep fallback; define `--baseline` semantics; add unborn-HEAD test matrix or update test |
| **CM-6** | 7,8,9 | `doctor` exit mapping omits MISSING | Full mapping (FAIL/MISSING→1; WARN→0 or `--strict`); `doctor --json` stays parseable |
| **CM-7** | 7,8,9 | Ledger checks target wrong command; no data model | Put template detection + cross-check in `check-gate`'s strict branch; define structured phase-artifact table in ledger |
| **CM-8** | 7 | Receipt contract incomplete | Pass excludes through shared fingerprint, persist in receipt v2, bind artifact hashes separately, restrict `--exclude` to artifact root, define cross-worktree aggregation |
| **CM-9** | 7 | PARTIAL has no gate policy | PARTIAL blocks release unless accepted-risk entry (approver, rationale, expiry) exists; record capability probe per AC |
| **CM-10** | 7,8 | Contracts may never reach phase subagents; source of truth split | Specify delivery (required-reading ref, duplicated essentials, orchestrator brief); declare CLI normative; test doc/validator sync |
| **CM-11** | 7 | Accepted-risk policy undefined | PASS requires zero open blocker/major; accepted-risk requires approver/rationale/expiry; one vocabulary; reuse 5-round cap |
| **CM-12** | 7 | Artifact schema ambiguous & self-contradictory | Separate `Disposition`; define `Result` enum; case sensitivity; cross-field rules (PASS requires all criteria PASS/N/A + no open blocker/major) |
| **CM-13** | 7,8 | Artifact directory policy undecided (`workflow-run/`) | Decide committed vs ignored; update scaffold ignores; define retention and receipt interaction |
| **CM-14** | 7,8,9 | Breaking changes contradict "additive contracts" | Classify each breaking change with escape flag/migration note, or reclassify rollout as breaking |
| **CM-15** | 8,9 | Naming pass collides with real `scripts/` directories (T8) | Scope rename to profile ids/labels only; one A-H mapping table; acceptance = grep 0 outside table |
| **CM-16** | 8,9 | T5 maps to unshipped tool (`stub-audit.py`) | Map `staged-secret-scan`/`skill_scanner` to `check-gate` (already ships both) or ship `stub-audit.py` |

---

## Resolution Required From You

The EGM process requires the **Elephant** (you) to resolve each Blocker and Major before approval. For each item above, choose:

1. **Accept the fix direction** — implement as described
2. **Modify the fix direction** — specify the exact change
3. **Defer with rationale** — document why it's acceptable to ship without it
4. **Reject the finding** — explain why the finding is incorrect

**Recommended order:** Start with the 8 Blockers (they make the design unimplementable), then the 16 top Majors.

---

## What Happens Next

After you resolve each item, I will:
1. Update `design_draft.md` with the approved decisions
2. Run a final **Stage 10 (Approval)** check against the updated draft
3. If clean, proceed to implementation across the 10 target file groups (per the implementation plan)

---

## Appendix: All Stage Reports

| Stage | Report | Key Contribution |
|---|---|---|
| 1-4 | (pre-review) | Design draft authored |
| 5 | `zoom_out_report.md` | 3 Blockers, 18 Majors, 16 Nits — BL-1, BL-2, BL-3 identified |
| 6 | `comprehension_report.md` | 13 findings — doc not self-contained (undefined phases, lanes, receipts, profiles) |
| 7 | `critic_report.md` | 1 Blocker (capability probe), 29 Majors — converged on BL-1, BL-2, BL-3 |
| 8 | `intermediate_zoom_out_report.md` | 3 Blockers (unresolved), 13 Majors — altitude check: weeds in impl plan |
| 9 | *(this session)* | 5 additional Blockers, 19 Majors — implementability check |

All reports available in `.egm/workflow-issue-fixes/`.
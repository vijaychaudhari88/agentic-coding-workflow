# Consolidated Goldfish Review Report

**Target:** `.egm/workflow-plugin-e2e-fixes/design_draft.md`
**Flow:** `uninterrupted` (Stages 5–9), direct dispatch (no synthesizer)
**Personas run:** zoom-out ×2, inventive-catalyst, comprehension, design, structural, style ×3, implementation-readiness, codebase-details (10 Goldfish runs, max 2 concurrent)
**Re-audits:** Stage 9 style re-audited once after fixes (cap reached; remaining items are accepted trade-offs)

## Final Status

No open Blocker or Major. The design was revised after every stage; each accepted fix is in `design_draft.md`.

| Priority | Found | Resolved | Accepted trade-off |
|---|---|---|---|
| 🔴 Blocker | 4 | 4 | 0 |
| 🟡 Major | 21 | 21 | 0 |
| 🟢 Nit | 22 | 17 | 5 |

## Traceability Matrix (consolidated)

| Action | Raw findings | Where |
|---|---|---|
| Filter porcelain entries before hashing; share `RECEIPT_EXCLUDES`; normalize both path forms; preserve `.allrounder-freeze` skip; handle X/Y renames | Stage 5 B-1; Stage 8 #3, #5; Stage 9 codebase #10–#11, style #6–#7, #13 | §4, §5 |
| Treat PARTIAL as not-FAIL; `has_partial` by value; fix `PARTIAL_RELEASE_BLOCKED` predicate; docs enum | Stage 5 B-2, M-1; Stage 8 #1, #4; Stage 9 design M-1/M-2, readiness #8, style #2, #4 | §3, §4 |
| Derive canonical artifact names from `PHASES`; all-phase validates existing only; reuse in `prove-oracle`; sweep docs against consumers | Stage 5 M-2, M-3; Stage 9 readiness #3, #10–#11, codebase #12–#13, style #4 | §2, §3 |
| Both AGENTS renderers; portable `${ALLROUNDER_SKILLS:?...}` fallback; invoked (unresolved) skills path; exact tests | Stage 5 M-4, M-5, M-6; Stage 9 readiness #1–#2, codebase #1–#4, style #1, #9 | §5 |
| Inline the helper with `isalnum()` parity; smoke the real call site | Stage 5 N-4; Stage 9 readiness #6, codebase #3, #16, style #3, #8 | §1 |
| Exact file boundary, per-fix decisions, messages, phasing | Stage 9 readiness #1, #5, #7, #9, #13; codebase #5–#6; style #12 | File boundary + §1–§5 |

## Accepted Trade-offs

* **Committed docs still invalidate receipts (#15):** the HEAD binding is deliberate; only uncommitted orchestrator edits are excluded.
* **One-time `RECEIPT_STALE` after upgrade (#15):** old receipts were computed with the raw entry set; one `prove-run` resolves it.
* **`SPEC-*.md` may match a path segment starting with `SPEC-`:** `fnmatch` lets `*` cross `/`; documented and tested for the realistic nested case.
* **Legacy template mirror untouched:** only used in stripped layouts; noted as remaining work on #3.
* **No further re-audit:** the single allowed Stage 9 re-audit ran; remaining nits were fixed textually without another review.

## Evidence

Stage reports were produced by fresh-context reviewers and are summarized here; the full annotated Stage 5 report is in `goldfish_review_report.md`. No reviewer modified any file (read-only).

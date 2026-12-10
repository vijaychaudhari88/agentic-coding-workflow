# Stage 5 · Initial Zoom Out Report

- **Target:** `.egm/workflow-issue-fixes/design_draft.md` (283 lines)
- **Reviewers:** `egm-zoom-out`, `egm-inventive-catalyst`
- **Mode:** Uninterrupted, direct dispatch (no synthesizer)
- **Date:** 2026-12-10

## Verdict

The design is at the right altitude (contract-first hardening, correct rejection of phase-local patching) but is **not approvable as written**: 3 blockers, ~18 majors, ~13 nits. The recurring pattern: the design names a guarantee but does not make it observable or enforced by a gate.

---

## Blockers

### BL-1 · Receipt exclusion is not shared between `prove-run` and `check-gate` (T2)
`prove-run --exclude` is described for one caller, but `check-gate` recomputes the fingerprint with the same `_compute_workspace_fingerprint` and compares digests. Unless exclusion is applied in the shared function for both callers and persisted in the receipt, every receipt written with an exclusion reads back stale - the exact bug the design is fixing.
**Fix:** pass excludes into the shared fingerprint, persist the exclude set in the receipt (bump `schema_version`, default when absent), replay it in `check-gate`, and cover the non-git `os.walk` path.

### BL-2 · G6 is a policy sentence, not a gate (T7 / artifact schema)
"Host limits are recorded" does not prevent a false PASS. The artifact schema has no oracle field, `check-artifact` cannot see which oracle produced an AC result, and no test verifies the prohibition.
**Fix:** add a per-AC `Oracle` column (`real | dom-fallback | static | n/a`) to the artifact schema; have the P6 capability probe emit machine-readable JSON; make validation reject `Result: PASS` when `Oracle != real` unless an explicit approved override records why.

### BL-3 · `check-artifact` is created but never wired into an exit gate (T3)
A phase can skip validation entirely, so the artifact contract stays optional. "Fails when a Lane≥2 artifact is missing" is also ambiguous at P1 (P2-P9 are all missing).
**Fix:** make `check-gate` the mediator that validates the current phase's artifact and every completed phase (scoped by `--phase` or a `current_phase` field); define failure codes `ARTIFACT_INVALID` / `ARTIFACT_MISSING` like the existing `RECEIPT_*` codes.

---

## Majors

### F-1 · No traceability from the 74 friction items to the design
Overview asserts the items are "mostly structural" without a mapping; seven goals do not prove 74 items are covered (both reviewers).
**Fix:** appendix table friction item → T-section (or `deferred`/`app-level` with reason), plus an explicit "not addressed" list.

### F-2 · Design premises contradicted by the current code
- Stub scan: `check-gate` already scans code files with `STUB_REGEX` + `audit:allow` (`allrounder.py:741`, regex 85-93). Restate the delta as **diff-scoped detection of new stubs** and reuse the existing regex.
- Unborn HEAD: `_audit_diff_floor` deliberately falls back to cached + worktree (`allrounder.py:520-526`) and `test_unborn_head_check_diff_and_lane0` asserts it. The proposed fail-fast would invert a tested guarantee.
**Fix:** correct both premises; keep the fallback and add `--baseline` only as an explicit override (or justify and update the test in the same change).

### F-3 · Rollout claim is false (NFR)
"All changes are additive with a `--legacy-*` escape" is contradicted by the `doctor` exit-code change, default receipt exclusion, unconditional stub scan and `--check-diff` fail-fast. Only the ledger has an escape flag (both reviewers).
**Fix:** classify each change as bug fix vs policy change, give legacy flags where cheap, and add a migration note for the rest.

### F-4 · `doctor` exit semantics still incomplete
`run_doctor` emits MISSING (governance files) and WARN (ledger sections), not only FAIL. A project with no ledger would still exit 0. `doctor` is also called diagnostically by init/setup, which a non-zero exit could abort.
**Fix:** define the full status→exit mapping (FAIL/MISSING → 1; WARN → 0 or 1 only under `--strict`), and put gate semantics behind `--strict`/`--check` for diagnostic callers. `doctor --json` should stay parseable regardless.

### F-5 · Stale-path reporting has no data source
The receipt stores only `head_sha`, `tree_sha`, `tree_digest`, `dirty`, `unreadable` - no path list (mind the 4 KB cap).
**Fix:** schema v2 with a bounded changed-path manifest (path + short hash) in its own capped section; v1 receipts degrade to the generic message.

### F-6 · Excluding `workflow-run/**` severs the integrity binding for evidence
If artifacts are excluded and uncommitted, nothing binds evidence to the source state; shape validation is not truth validation.
**Fix:** keep the tree fingerprint clean but record artifact hashes in a separate receipt section verified by `check-artifact` (or commit artifacts and anchor them via the ledger).

### F-7 · Ledger/artifact ordering deadlock and no crash recovery
The orchestrator is the only ledger writer, yet strict verification cross-checks artifact references. A phase writes its artifact before the orchestrator applies the delta, so any strict gate in that window fails by construction; a crash between writes leaves the run stuck.
**Fix:** define the apply point (phase boundary), run strict checks only after apply, add a reconcile mode (`verify-ledger --from-artifacts`), make deltas idempotent.

### F-8 · Non-interactive stop has no durable resume state
A phase stopping on `DECISIONS NEEDED` must resume "in the next invocation", but no partial state format is defined.
**Fix:** write a `BLOCKED` partial artifact (or `workflow-run/P<N>-state.json`) with `## Decisions needed` and last-good state before stopping; next invocation reads it, applies answers and continues.

### F-9 · Artifact can contradict itself and still validate
`Status: PASS` may coexist with FAIL exit criteria or an open blocker; `Exit criteria.Result` has no enum.
**Fix:** `Result ∈ PASS | FAIL | N/A` plus cross-field rules: PASS requires all criteria PASS/N/A and no open blocker/major; BLOCKED requires a blocked criterion or a decisions section.

### F-10 · Severity is an enum without a policy; `accepted-risk` is unauditable
No rule for who accepts risk, no approver/reason/expiry, no blocking threshold; vocabulary already drifts ("Nit" vs `minor`). The delegated approval record has no field.
**Fix:** PASS requires zero open blocker/major; `accepted-risk` requires `Accepted by`, `Rationale`, `Expiry`; approver cannot be the phase agent; one vocabulary; reuse the existing 5-round fix-loop cap for `Round: n/max`.

### F-11 · T1 placement is wrong
Ledger template detection is assigned to `verify-ledger`, which audits `verify/ledger.tsv`, while `--strict-ledger` is a `check-gate` flag (logic at `allrounder.py:701-720`). The two sentences also contradict each other.
**Fix:** put template detection and the artifact cross-check in `check-gate`'s strict-ledger branch; keep `verify-ledger` scoped to `verify/ledger.tsv`; define "completed phase" (e.g. artifact with PASS/CONDITIONAL).

### F-12 · `T5` maps to an unshipped tool
`scripts/stub-audit.py` is workspace dev tooling, not shipped in the pack (only `md_section.py` ships from that area). Mapping `staged-secret-scan`/`skill_scanner` to it leaves the mandate unshipped, violating the design's own rule.
**Fix:** map both to `check-gate` (it already ships secret scan at `allrounder.py:739` and SKILL.md frontmatter checks at 753-773), or ship `stub-audit.py` in the manifest.

### F-13 · Ignore assertions are one-directional and test the wrong mechanism
`git check-ignore` reads `.gitignore`, not `.ignore` (ripgrep). If the check only asserts "ignored", a `.ignore` that still hides `pnpm-lock.yaml` passes. `init-project.py` scaffolds lockfile patterns into both `.ignore` and `.agentignore`, while T9 names only `.ignore`.
**Fix:** assert with `rg --files` (positive: deps/build ignored; negative: lockfiles visible), fix all scaffolded ignore files, and add a direct unit test that generated patterns do not match pnpm/npm/yarn/cargo lockfiles.

### F-14 · Q3 is open while paths are already hard-coded
T2/T3 depend on `workflow-run/` while Q3 asks whether it is the mandated directory.
**Fix:** resolve Q3 first, or route every path through one constant.

### F-15 · Naming pass has no inventory and collides with real dirs
"Normalize `scripts` → `script` in all docs and code paths" collides with real `scripts/` directories (`skills/allrounder-workflow/scripts/`, `skills/allrounder-setup/scripts/`). A-H also appears in files omitted from item 5 (`skills/README.md`, references 02-04, `commands/allrounder.md`, `allrounder-init.md`).
**Fix:** scope the rename to profile ids/labels only, keep one A-H mapping table, and make the acceptance criterion a grep (0 outside the table) instead of a partial file list.

### F-16 · T7 scope conflict with the web profile oracle
T7 mixes the P6 host-limit contract with unrelated items (network counter source, layer-3 mutation copy). "Remove the permanent `.spec` test that needs Playwright" contradicts the web profile oracle that mandates permanent `.spec`/`.test` suites.
**Fix:** split T7; make the suite capability-gated (skip with a recorded reason) instead of deleted; update the profile oracle text in one place.

### F-17 · P6 receipt path presupposes an executable oracle
`prove-run` executes a subprocess and rejects proxy-only commands; browser MCP checks are not subprocesses, and T7 proposes removing the Playwright test.
**Fix:** name the exact P6 oracle commands, or add `prove-run --record-evidence <log>` that hashes externally produced evidence, or explicitly accept artifact-only P6 evidence with a documented weaker guarantee.

### F-18 · Verification plan is not reproducible
"`check-artifact` accepts the nine real artifacts from the Recall run" - those artifacts are in the test project, not this repo.
**Fix:** check in sanitized golden fixtures under `workflows/allrounder/tests/fixtures/`, or generate nine synthetic artifacts from the template.

---

## Nits

- **N-1 · Count mismatch:** "Four contracts" is stated but five are named (ledger, artifact, severity/risk, capability, non-interactive); fix the count or fold severity into the artifact contract.
- **N-2 · Open questions already assumed:** Q1-Q3 are presented as open while the plan already depends on each answer; mark them decided or remove dependent items.
- **N-3 · `--exclude` semantics undefined:** does it extend or replace the `workflow-run/**` default, and how to re-include? Define extension + `--no-default-excludes`.
- **N-4 · `.spec` decision left as either/or:** pick opt-in (smaller change).
- **N-5 · Wrong tool path:** `check-freeze` ships at `skills/allrounder-setup/scripts/hooks/check_freeze.py`; `hooks/check_freeze.py` is only the installed layout - cite both.
- **N-6 · `Round: n/max` with undefined max:** use the existing 5-round cap and validate `n ≤ max`.
- **N-7 · Naming drift fixed once, not enforced:** single-source profile ids in `allrounder.py` and add a doc test rejecting A-H naming and missing `--targets`.
- **N-8 · Network counter single source can be unavailable:** define `N/A` + PARTIAL instead of silently zero.
- **N-9 · `workflow-run/` is not in `SKIP_DIRS`:** `check-gate` scans artifact markdown with `SECRET_REGEX`, so an artifact quoting a credential pattern would fail the gate. Exclude the artifact directory from secret scanning, not just the fingerprint.
- **N-10 · Artifact glob collision:** `workflow-run/P<N>-*.md` also matches `P1-capabilities.md`; use fixed names or an explicit exclusion.
- **N-11 · Q2 contradiction:** `check-artifact` is committed to while Q2 is open; YAGNI favors a `check-gate --artifact` mode first.
- **N-12 · Brief convention:** `SUBAGENT_BRIEF.template.md` already exists; say the brief is rendered from it.
- **N-13 · `--legacy-ledger` speculative:** name its audience and removal version or drop it.
- **N-14 · Diagram nesting:** receipt lifecycle is nested under the ledger branch although T2 treats it independently.
- **N-15 · Phantom paths:** `P9-release.md` is not in this repo (it is in the test project); `init-project.sh` does not exist.
- **N-16 · Template mirror unenforced:** the mirror check covers only two files; add the templates to `mirror_pairs` or a test.

---

## Coverage

All three severities have findings; no audit vector came back empty. Strongest observation from this stage: the design correctly identifies non-falsifiable gates as the root cause but applies its own medicine unevenly - BL-2, BL-3 and F-13 are cases where the new check does not observe the thing it claims to guarantee.

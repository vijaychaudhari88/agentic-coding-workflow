# Goldfish Annotated Review Report

**Target:** `.egm/workflow-plugin-e2e-fixes/design_draft.md` (full file)
**Status:** resolved

Stage 5 · Reviewers: `egm-zoom-out`, `egm-inventive-catalyst`.

## Prioritized Findings & AI Suggestions

### B-1 Receipt fingerprint still hashes raw porcelain entries · [`egm-zoom-out`, `egm-inventive-catalyst`] · Severity: Blocker
- **Affected Scope:** design §5, §Technical Plan
- **Discrepancy Description:** `_compute_workspace_fingerprint` hashes the unfiltered `git status --porcelain` entry list into `tree_digest` (`allrounder.py:1208-1213`) before excludes filter changed paths (`1224-1227`); an uncommitted ledger/spec edit still changes the digest and `dirty`.
- **AI Suggestion:** PROPOSE FIX
- **Justification:** Verified against the source. Excluding names from the changed-path set alone cannot keep the receipt valid.
- **Proposed Edit:** Parse porcelain entries (status + path, rename/copy pairs), normalize each path relative to `--root`, filter through the receipt exclude matcher, hash only the filtered entries, and derive `dirty` from them. Share one `RECEIPT_EXCLUDES` constant across `run_prove_run`, `check_gate`, and the fingerprint default. Tests: edit ledger/spec → no `RECEIPT_STALE`; edit an app file → stale.

### B-2 PARTIAL still fails the `all_pass_or_na` cross-field check · [`egm-zoom-out`] · Severity: Blocker
- **Affected Scope:** design §4, CUJ 2
- **Discrepancy Description:** `all_pass_or_na` is false for any result outside `{PASS, N/A}` (`allrounder.py:1607-1608`), so Status=PASS with PARTIAL criteria errors (`1635-1637`) even with an accepted risk.
- **AI Suggestion:** PROPOSE FIX
- **Justification:** Verified. The enum fix alone does not make the target scenario recordable.
- **Proposed Edit:** Treat PARTIAL as not-FAIL in `all_pass_or_na`; keep the `has_partial` + Accepted-risks gate as the condition for PASS with PARTIAL.

### M-1 Result enum documentation stays stale · [`egm-zoom-out`] · Severity: Major
- **Affected Scope:** design §4
- **Discrepancy Description:** The enum appears in `templates/PHASE-ARTIFACT.template.md:10`, `SKILL.md:70,73`, and error text at `allrounder.py:1523`.
- **AI Suggestion:** PROPOSE FIX
- **Justification:** Valid; docs must track the gate.
- **Proposed Edit:** Update all three documentation sites and keep the error text stable (see N-5).

### M-2 All-phase artifact mode can break Lane 1 · [`egm-zoom-out`] · Severity: Major
- **Affected Scope:** design §3
- **Discrepancy Description:** P3/P4 exist only on Lanes 2–3 and P7 only on Lanes 1–3; today a missing artifact is not an error (`allrounder.py:1480-1481`).
- **AI Suggestion:** PROPOSE FIX
- **Justification:** Requiring all nine would fail partial lanes.
- **Proposed Edit:** State explicitly: all-phase mode validates existing canonical artifacts only; `ARTIFACT_MISSING` remains single-phase-only. Add a Lane 1 test.

### M-3 prove-oracle shares the ambiguous glob · [`egm-zoom-out`, `egm-inventive-catalyst`] · Severity: Major
- **Affected Scope:** design §3
- **Discrepancy Description:** `prove-oracle` globs `workflow-run/{phase}-*.md`, takes the first sorted match (`allrounder.py:2075-2079`), so `P1-capabilities.md` can be updated instead of `P1-substrate.md`.
- **AI Suggestion:** PROPOSE FIX
- **Justification:** Same root cause as #7; fixing one consumer leaves the bug.
- **Proposed Edit:** Reuse the canonical slug table in `prove-oracle` as well.

### M-4 Skill cross-references stay hardcoded · [`egm-zoom-out`] · Severity: Major
- **Affected Scope:** design §2
- **Discrepancy Description:** `SKILL.md:34,67` and command docs still use `skills/allrounder-workflow/...`.
- **AI Suggestion:** PROPOSE FIX (narrowed)
- **Justification:** Pack docs are read in place and cannot be rendered per install; the generated project file is the one that must be correct. A comment on #3 will record the narrowing.
- **Proposed Edit:** Fix both AGENTS renderers; document that pack-relative references resolve from the pack root; append the narrowing to issue #3.

### M-5 Absolute pack path in a committed file · [`egm-zoom-out`] · Severity: Major
- **Affected Scope:** design §2, Open Question 2
- **Discrepancy Description:** A committed `AGENTS.md` with a machine-local absolute path is wrong for teammates, CI, or a reinstall.
- **AI Suggestion:** PROPOSE FIX
- **Justification:** Portability matters more than a concrete path in the fallback case.
- **Proposed Edit:** `{{SKILLS_ROOT}}` = relative path when the pack is inside the destination; otherwise the literal `${ALLROUNDER_SKILLS:?set to the installed skills dir}`, documented in one line of the AGENTS contract. Resolve Open Question 2 with this decision.

### M-6 #3 test plan is vacuous or destructive · [`egm-zoom-out`] · Severity: Major
- **Affected Scope:** design §2
- **Discrepancy Description:** `run_scaffold` never overwrites (`allrounder.py:555-559`), and `assertNotIn("skills/allrounder-workflow")` can never pass because the absolute path ends with it.
- **AI Suggestion:** PROPOSE FIX
- **Justification:** Verified; the existing test only passes by substring accident.
- **Proposed Edit:** Use a temp destination with a mocked `WORKFLOW_ROOT`, assert exact rendered lines, and cover both relative and env-var branches.

### N-1 Slug table duplicates phase data · [`egm-zoom-out`] · Severity: Nit
- **AI Suggestion:** PROPOSE FIX
- **Justification:** One source of truth is cheaper.
- **Proposed Edit:** Add a `slug` field to `PHASES` and derive the artifact names.

### N-2 Exclusion list is open-ended · [`egm-zoom-out`] · Severity: Nit
- **AI Suggestion:** PROPOSE FIX
- **Justification:** Decide now rather than leave "(or a shared constant)".
- **Proposed Edit:** `RECEIPT_EXCLUDES = ("workflow-run/**", ".git/allrounder/**", "CONTEXT_LEDGER.md", "SPEC*.md")` as one named constant.

### N-3 "Real oracle never PARTIAL" invents a rule · [`egm-zoom-out`, `egm-inventive-catalyst`] · Severity: Nit
- **AI Suggestion:** DECLINE (drop the rule)
- **Justification:** Not needed to satisfy the policy and could reject legitimate partial evidence.
- **Proposed Edit:** Remove that rule from the design.

### N-4 Parity test ignores the guarded import pattern · [`egm-zoom-out`] · Severity: Nit
- **AI Suggestion:** PROPOSE FIX
- **Justification:** `scripts/` is not shipped in every distribution.
- **Proposed Edit:** Reuse `test_update_system.py`'s `vendor_upstream_module()` + `skipUnless` pattern.

### N-5 Failure codes depend on error wording · [`egm-zoom-out`] · Severity: Nit
- **AI Suggestion:** PROPOSE FIX
- **Justification:** `PARTIAL_RELEASE_BLOCKED` is substring-derived (`allrounder.py:1108-1109`).
- **Proposed Edit:** Keep messages stable and add a test that the code still fires.

### N-6 Non-goal contradicts the fixes · [`egm-zoom-out`] · Severity: Nit
- **AI Suggestion:** PROPOSE FIX
- **Proposed Edit:** Reword to "no weakening beyond the five fixes".

### N-7 Excludes miss when --root is a subdirectory · [`egm-inventive-catalyst`] · Severity: Nit
- **AI Suggestion:** PROPOSE FIX
- **Justification:** Git-mode paths are repo-root-relative; the fallback is root-relative.
- **Proposed Edit:** Normalize each candidate path relative to `--root` before matching.

### N-8 Phase parsing is unspecified · [`egm-inventive-catalyst`] · Severity: Nit
- **AI Suggestion:** PROPOSE FIX
- **Proposed Edit:** Validate `--phase` against `P1..P9`; return `ARTIFACT_INVALID` otherwise.

### N-9 `"."` path case · [`egm-inventive-catalyst`] · Severity: Nit
- **AI Suggestion:** PROPOSE FIX
- **Proposed Edit:** Normalize `"."` so templates never render `./allrounder-workflow/...`.

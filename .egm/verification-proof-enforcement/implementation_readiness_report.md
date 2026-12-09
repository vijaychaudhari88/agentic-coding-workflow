# Stage 9: Implementation Readiness Test Report

**Target Document:** `.egm/verification-proof-enforcement/verification-proof-enforcement.md` (`DetailedRange: lines 183..264`)  
**Reviewers:** `implementation_readiness` (`9436d00a-087f-422f-946b-d9c4e5079193`), `codebase_details` (`2be8e4ae-2640-4025-af88-18dac406b866`), `style` (`8ca6f5e0-2f9d-4262-95b0-595b5ae8b7be`)

---

## Blockers

1. **Missing Phasing & Checkpoints (Impl Readiness #1):** Partition the 12 flat items into incremental phases (e.g., Phase 1: `allrounder.py` core + unit tests; Phase 2: `verification-gate.md` + skill/command updates; Phase 3: `upstream-sources.json` mirror, `verify/ledger.tsv`, `run_evals.py`, manifest/export).
2. **Unspecified Edge Cases in `allrounder.py` (Impl Readiness #2):** Specify `head_sha` when `vcs == "none"` or `UNBORN_HEAD`, exact eviction order when `checks[] > 4 KB`, `CODE_EXTS` vs doc-only allowlist for `lane == 0`, and `RECEIPT_PROXY_ONLY` matching rules.

## Majors

3. **Test Plan Specificity (Impl Readiness #3):** Enumerate concrete test cases in `test_allrounder.py` and `run_evals.py` (unborn git, non-git `$TMPDIR`, `> 4 KB` eviction, redaction, `LANE0_OVERFLOW` boundary at 2/3 files and 100/101 lines, `RECEIPT_STALE`, `RECEIPT_PROXY_ONLY`, sticky failure replacement).
4. **Target Scope & File Boundary (Impl Readiness #4):** Remove external repo slug `vijaychaudhari88/allrounder-workflow-plugins` from Target Files (keep strictly repo-relative paths + `scripts/export_plugin_repo.py` verification).

## Nits

5. **Command `.md`/`.toml` Field Precision (Impl Readiness #5):** Note exact `.toml` `prompt` field and `.md` section placement.
6. **Filler Adverbs (Style #1–#3):** Remove `"cleanly"` (L236, L251) and `"accurately"` (L241).

# Consolidated Review Report (`verification-proof-enforcement.md`)

**Target Document:** `.egm/verification-proof-enforcement/verification-proof-enforcement.md`  
**Stages Completed:** Stage 5 (`zoom_out_report.md`), Stage 6 (`comprehension_report.md`), Stage 7 (`critic_report.md`), Stage 8 (`intermediate_zoom_out_report.md`), Stage 9 (`implementation_readiness_report.md`)

---

## Consolidated Action Items (Deduplicated)

### 🔴 Blockers
1. **Add `## Risks & Mitigations` section** (`FeatureRange`): Cover threat-model limits, concurrency/eviction, fingerprint blind spots, and scalability limits (`feature-spec-standard.md`).
2. **Calibrate threat-model claims & tighten `RECEIPT_PROXY_ONLY`**: Replace `"unforgeable"` / `"cryptographic"` with `"subprocess-captured"` / `"hash-bound"`. Limit `allrounder.py` `RECEIPT_PROXY_ONLY` to self-referential/noop/inline one-liners (`check-gate`, `true`, `echo`, `python3 -c`/`node -e`), leaving semantic adequacy (`eslint`/`tsc`/mocks vs `SPEC.md`) to `P7` review.
3. **Add Phasing & Checkpoints + Zero-Decision edge-case specs** (`DetailedRange`): Group work into 3 incremental phases; specify `head_sha` for `vcs == "none"` / `UNBORN_HEAD`, oldest-first eviction at `> 4 KB`, `fcntl.flock` + `os.replace`, sticky-failure replacement on same `(command, cwd)`, and `--timeout` / `$TMPDIR` `0700`/`0600` log retention.

### 🟡 Majors
4. **Fix `upstream-sources.json` mirror drift & `verify/ledger.tsv` entry**: Update both `skills/allrounder-workflow/upstream-sources.json` and `workflows/allrounder/upstream-sources.json`; clarify replacing `workflows/allrounder/bin/allrounder.py` or anchoring `skills/allrounder-workflow/bin/allrounder.py` in `verify/ledger.tsv`.
5. **Unify `prove-run` output & remove `scripts/bounded-exec.sh` from `skills/`**: Keep `skills/` 100% self-contained; have `prove-run` stream/bound output directly (or pass through cleanly) without referencing `scripts/bounded-exec.sh`.
6. **Eliminate YAGNI fields & speculative `.allrounder/` ignore**: Drop unused `run_id`, `duration_ms`, `output_digest`, and regex `observed_counts` scraping if not consumed, OR keep only `(command, cwd, exit_code, recorded_at, log_path)` with concise `<= 4 KB` cap; drop Target File #9 (`init-project.py` `.allrounder/`).
7. **Fix `P9` `git commit` / `CONTEXT_LEDGER.md` invalidation & `Lane 0` / `NO_GIT` blind spots**: Use `HEAD^{tree}` / effective tree-SHA equivalence across clean commits, invert `Lane 0` exemption to a strict doc-only allowlist (`{.md, .txt, .rst}`), hash all non-ignored files in `NO_GIT`, and exclude `.allrounder-freeze` from `_compute_workspace_fingerprint`.
8. **Close opt-in `--lane` bypass & calibrate CI / rollback claims**: Document `P8` `--lane <N>` + explicit `--static-only` / bare `check-gate` CI boundary; calibrate `install-allrounder.py --update --prune` (sequential writes, manual restore) and `<1s` latency target.
9. **Improve self-containment & enumerate Test Plan** (`Comprehension` + `Impl Readiness`): Briefly define `P5`–`P9`, `Lane 0–3`, `Profile A–H`, `Goldfish`, `Next ->`, `RTK`, and `6-property`/`planted-bug` inline; list concrete unit/eval test cases; remove external repo slug from Target Files.

### 🟢 Nits
10. **Formatting, links, and filler**: Add blank lines after `### 1.`–`### 5.`, standardize `*   ` bullets in `## Open Questions`, remove asymmetric `---` at L172, clarify `../references/verification-gate.md` (inside `commands/`) vs `../allrounder-workflow/references/verification-gate.md` (inside `allrounder-p*/SKILL.md`), add hook-capture alternative, and remove filler adverbs (`"cleanly"`, `"accurately"`).

---

## Traceability Matrix

| Consolidated Item | Source Stage Findings |
| :--- | :--- |
| #1 `## Risks & Mitigations` | Stage 7 (`Design Critic #1`, `Structural #1`) |
| #2 Threat-model & `RECEIPT_PROXY_ONLY` | Stage 5 (`IC #4`, `ZO #3`), Stage 7 (`DC #2`, `Style #1, #3`), Stage 8 (`ZO #6`) |
| #3 Phasing & Zero-Decision specs | Stage 7 (`DC #5, #6`), Stage 9 (`IR #1, #2`) |
| #4 `upstream-sources.json` mirror & `ledger.tsv` | Stage 5 (`ZO #1`), Stage 6 (`Comp #2`), Stage 8 (`ZO #1`) |
| #5 `prove-run` vs `bounded-exec.sh` | Stage 5 (`IC #3`, `ZO #4`), Stage 7 (`DC #7`), Stage 8 (`ZO #2`) |
| #6 YAGNI fields & `.allrounder/` | Stage 5 (`ZO #2`), Stage 6 (`Comp #5, #6`), Stage 8 (`ZO #3`) |
| #7 `P9` tree equivalence & `Lane 0` / `NO_GIT` | Stage 5 (`IC #1`), Stage 6 (`Comp #3, #4`), Stage 7 (`DC #3, #4`), Stage 8 (`ZO #4, #6`) |
| #8 `--lane` bypass & calibrated claims | Stage 5 (`IC #2`), Stage 7 (`Style #2, #4, #5`), Stage 8 (`ZO #5`) |
| #9 Self-containment & Test Plan | Stage 6 (`Comp #1, #6, #7`), Stage 9 (`IR #3, #4`) |
| #10 Formatting, links & filler | Stage 7 (`Structural #2–#4`, `DC #8`, `Style #6–#8`), Stage 8 (`ZO #7, #8`), Stage 9 (`IR #5`, `Style #1–#3`) |

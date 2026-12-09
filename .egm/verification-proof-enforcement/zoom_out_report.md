# Stage 5: Initial Zoom Out Review Report

**Target Document:** `.egm/verification-proof-enforcement/verification-proof-enforcement.md` (lines 1–264)  
**Reviewers:** `zoom_out` (`0c321678-809c-4c49-85c2-0798f4ce776a`), `inventive_catalyst` (`55f1cf30-ebc0-49cb-955a-2b80940c6dc5`)

---

## Major Findings

1. **Mirror Invariant Missing on `upstream-sources.json` (Zoom Out #1):**
   - `Target Files #10` modifies `skills/allrounder-workflow/upstream-sources.json` without its mirror pair `workflows/allrounder/upstream-sources.json`, which would trigger `_audit_skill_pack_integrity()` `mirror drift` failure in `check-gate`. Also clarify replacing or anchoring `skills/allrounder-workflow/bin/allrounder.py` vs wrapper `workflows/allrounder/bin/allrounder.py` in `verify/ledger.tsv`.
2. **P9 Commit & Ledger Update Invalidation vs. Effective Content Snapshot (Inventive Catalyst #1):**
   - Coupling freshness to `(head_sha, relative_dirty_delta)` causes P9's `git commit` or `CONTEXT_LEDGER.md` update to invalidate `proof-receipt.json` even when code bytes did not change. Hashing the **effective workspace tree snapshot** (`HEAD^{tree}` overlaid with working-tree/untracked state) or scoping code freshness to source tree leaves clean commits and doc-only ledger updates valid.
3. **Opt-In `--lane` Bypass Risk (Inventive Catalyst #2):**
   - Leaving bare `check-gate --root . --strict-ledger` passing with zero receipt checks preserves a prompt-compliance bypass when an agent omits `--lane`. Consider persisting active session lane in `<git-dir>/allrounder/session-state.json` (or auto-enforcing on uncommitted `CODE_EXTS` diffs) with an explicit `--static-only` flag for CI/exports.
4. **Overlap Between `prove-run` Logging & `scripts/bounded-exec.sh` Self-Containment (Inventive Catalyst #3, Zoom Out #4):**
   - `skills/allrounder-p6-verify` references `bounded-exec.sh` (which lives outside `skills/` and is absent in installed projects), while `prove-run` simultaneously defines a parallel `$TMPDIR` log writer + regex count extractor. Either make `prove-run` a thin passthrough wrapper (letting `rtk`/caller handle output) OR absorb compact bounded head/tail formatting into `prove-run` directly without referencing `scripts/bounded-exec.sh`.
5. **YAGNI Receipt Fields & Speculative `.allrounder/` Ignore Rule (Zoom Out #2):**
   - `run_id`, `duration_ms`, `output_digest`, `log_path`, regex count scraping, and `.allrounder/` in `.gitignore` add complexity with no consumer in `check-gate`/`P7` (only `fingerprint`, `command`, `exit_code`, and `.allrounder-freeze` are consumed).
6. **Brittle `RECEIPT_PROXY_ONLY` Denylist & Undefined Non-Git `Lane 0` Behavior (Inventive Catalyst #4, Zoom Out #3):**
   - A 4-item command denylist in `allrounder.py` fails to catch `eslint`/`tsc`/`python3 -c 'pass'` proxies while conflicting with Non-Goal #3, and `check-gate --lane 0` relies on `git diff --numstat HEAD` without defining non-git (`vcs == "none"`) behavior.

## Nits

1. **Implementation Weeds in Design Sections (Zoom Out #5):** Trim private helper names/slices and repetitive per-command entries in favor of architectural behavior and grouped patterns.
2. **Prompt Placeholder Clarity & Inline Link Hygiene (Zoom Out #6):** Preserve explicit un-laned `check-gate --root . --strict-ledger` CI note in `P8` docs and keep `verification-gate.md` links strictly inside `skills/`.

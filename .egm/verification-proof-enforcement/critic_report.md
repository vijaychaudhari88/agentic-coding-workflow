# Stage 7: Critic Review Report

**Target Document:** `.egm/verification-proof-enforcement/verification-proof-enforcement.md` (`FeatureRange: lines 1..182`)  
**Reviewers:** `design_critic` (`0e2c7714-f6ad-424a-b7a1-7afc1de8d941`), `structural` (`62e263ae-a574-4872-8fcb-21b4df385b5e`), `style` (`564b910b-1fb3-4104-a3eb-c4c3ec2f702b`)

---

## Blockers

1. **Missing `## Risks & Limits` / `## Risks & Mitigations` Section (Design Critic #1, Structural #1):**
   - `feature-spec-standard.md` mandates an explicit Risks & Limits / Mitigations section covering failure modes, security implications, scalability limits, and complexity risks; `## Non-Functional Requirements` (lines 174–179) only states target caps without analyzing bypasses or failure modes.
2. **Threat-Model Overclaim: `"unforgeable"` / `"cryptographic"` Plain JSON + Narrow Proxy Denylist (Design Critic #2, Style #1, #3):**
   - Plain JSON at `<git-dir>/allrounder/proof-receipt.json` or `$TMPDIR/allrounder-proofs/` can still be edited by an agent or satisfied by `python3 -c "print('14 passed')"`, `tsc --noEmit`, or `eslint`, contradicting `"unforgeable"` / `"cryptographic"` / `"non-proxy"` claims. Either narrow claims (`subprocess-captured`, `hash-bound`, `RECEIPT_PROXY_ONLY` denylist vs P7 semantic review) and/or add `PreToolUse`/`BeforeTool` write-guard or tighter command checks.

## Majors

3. **Phase 9 Commit & `CONTEXT_LEDGER.md` Circular Invalidation (Design Critic #3):**
   - Updating `CONTEXT_LEDGER.md` in P9 after commit dirties `tree_digest`, and requiring a full `prove-run` re-run solely because `git commit` moved `HEAD` (identical tracked tree) doubles runtime on slow suites. Support tree-SHA equivalence (`HEAD^{tree}`) or clear clean-tree sealing semantics.
4. **Fingerprint Blind Spots: `NO_GIT` `SCAN_EXTS`, `Lane 0` `CODE_EXTS`, Committed Trees, `.allrounder-freeze` (Design Critic #4):**
   - Non-git `"NO_GIT"` hashing only `SCAN_EXTS` misses `.html`, `.css`, `.sql`, `Dockerfile`, `.env*`, `.tsv`.
   - `Lane 0` `CODE_EXTS` misses CI workflows (`.github/workflows/*.yml`), `package.json`, `.sql`, `Dockerfile`; invert to a strict doc-only allowlist (e.g. `.md`, `.txt`, `.rst`) excluding manifests/CI, define `UNBORN_HEAD`/untracked/committed handling, and exclude `.allrounder-freeze` from `_compute_workspace_fingerprint`.
5. **Receipt Concurrency, Sticky Failure Lock, and Unspecified Eviction (Design Critic #5):**
   - Concurrent `prove-run` calls need `fcntl.flock` + atomic `os.replace`; re-running a passing check for the same `(command, cwd)` at the same fingerprint must replace prior failed entries (fixing sticky `RECEIPT_NONZERO_EXIT`); define oldest-first eviction at `> 4 KB`.
6. **Subprocess Timeout, Log Pruning/Permissions, and Expanded Redaction (Design Critic #6):**
   - Stream/bound output with a `--timeout`, prune `$TMPDIR/allrounder-proofs/logs/` with `0700`/`0600` permissions, and redact `Basic` auth headers, `?token=`/`?key=` query strings, and `.env` `KEY=VALUE` secrets.
7. **Self-Containment & CLI Interface Gaps (`bounded-exec.sh`, `--profile`, `--cwd`) (Design Critic #7):**
   - Remove `scripts/bounded-exec.sh` dependency from `skills/` (absent in installed projects), add `--cwd` inside `root` to `prove-run`, and remove reliance on unpassed `--profile` for `RECEIPT_PROXY_ONLY`.
8. **Uncalibrated Claims on Installer Rollback, `check-gate --strict-ledger`, and Performance (Style #2, #4, #5):**
   - Calibrate `--update --prune` description (sequential writes, `--prune` unlinks without backup, manual restore from `$TMPDIR/allrounder-update-backup`), align `--strict-ledger` + `verify-ledger` backward-compatibility wording across CUJ 4 / Goals / §5 / NFRs, and frame `<1s` / linear file-byte scanning as a latency budget rather than measured complexity.

## Nits

9. **Formatting & Symmetry (Structural #2, #3, #4):** Add blank lines after `### 1.`–`### 5.` headings, use `*   ` bullets in `## Open Questions`, and remove asymmetric `---` at line 172.
10. **Wording & Link Precision (Design Critic #8, Style #6, #7, #8):** Clarify relative links (`../references/verification-gate.md` inside `commands/` vs `../allrounder-workflow/references/verification-gate.md` inside `allrounder-p*/SKILL.md`), add hook-capture alternative, scope Goal 6 to local `export_plugin_repo.py` verification, define catchphrases inline on first use, tighten `"Reason for Rejection"`, and justify or replace `"~5,000–8,000 tokens"`.

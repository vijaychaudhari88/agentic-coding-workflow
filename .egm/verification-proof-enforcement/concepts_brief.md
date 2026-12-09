# Verification Before Completion & Proof-Run Enforcement

* **Author:** Vijay Chaudhari
* **Date:** 2026-12-09

## Overview

Allrounder currently relies on short prose reminders (`Verification Iron Law` in `P6`, `prove-it` in `P5`, `show-me-your-work` in `P9`) and static file checks in `allrounder.py check-gate`. Nothing in the workflow prevents an AI agent from citing stale test output, substituting a proxy check (such as syntax lint or a mocked test) for real runtime behavior, or writing `"All tests pass"` after subsequent edits. This design embeds the 5-step `verification-before-completion` gate (`IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM`), anti-proxy `principle-prove-it-works` checks, and anti-rationalization rules across `P5`, `P6`, `P7`, `P9`, and `/allrounder-prove-it`, backed by a deterministic execution wrapper (`allrounder.py prove-run`) and lane-scaled enforcement in `check-gate`.

## Analysis

Seven independent Goldfish lenses (`design_critic`, `codebase_details`, `zoom_out`, `comprehension`, `implementation_readiness`, `structural`, `inventive_catalyst`) identified five structural contradictions and their resolutions:

1. **Receipt Authenticity & `HEAD`-Only Blind Spot vs. Fast `check-gate` Determinism**
   - If agents hand-write proof receipts, a hallucinating model can fabricate `"exit_code": 0` just as easily as prose `"Done!"`. Conversely, re-running test suites inside `check-gate` would double execution time and break CI.
   - Binding a receipt only to `git rev-parse HEAD` fails when uncommitted edits happen *after* tests run (same `HEAD`, stale proof) and breaks in non-git directories (`$TMPDIR` fixtures, exported plugin CI).
   - **Resolution:** Extract execution into `allrounder.py prove-run --root . [--lane N] -- <cmd...>`, which runs the command via `subprocess.run(..., shell=False)` with secret env vars stripped, records the real exit code, duration, UTC timestamp, redacted summary/count digest, and `$TMPDIR` log path, and seals it with a composite workspace fingerprint (`head_sha` or `"NO_GIT"` plus a SHA-256 over `git status --porcelain`, working-tree diff, and untracked non-ignored files). `check-gate` verifies receipt freshness in milliseconds without re-running suites.
2. **Worktree Contention & Receipt Self-Invalidation**
   - Writing a receipt inside the tracked repo dirties `git status` (breaking `P9` cleanup) and alters the working-tree hash it attests to; sharing one global file breaks parallel `Lane 2/3` git worktrees.
   - Modifying `verify/ledger.tsv` to store command runs breaks existing 5-column `verify-ledger` tests (`id\tfile\tsha256\tproperty\tstatus`) and is not distributed/valid inside external projects lacking `verify/ledger.tsv`.
   - **Resolution:** Store ephemeral execution receipts inside `git rev-parse --git-dir` (`<git-dir>/allrounder/proof-receipt.json`), which git isolates per worktree and excludes from working-tree status, falling back to `$TMPDIR/allrounder-proofs/<root-sha>.json` when `.git` is absent. Keep `verify/ledger.tsv` strictly for long-lived file-SHA invariants (`verify-ledger`).
3. **Backward Compatibility vs. Strict Enforcement & `Lane 0` Escape Hatches**
   - Existing CI workflows (`.github/workflows/ci.yml`, `sync-plugins-repo.yml`, `scripts/export_plugin_repo.py`), `workflows/allrounder/tests/test_allrounder.py`, and setup commands invoke `allrounder.py check-gate --root .` without `--lane` or prior test runs. Changing default `check-gate` breaks them.
   - Conversely, allowing an unconstrained `Lane 0` `"verification N/A"` artifact creates a rationalization loophole where an agent labels multi-file code changes as `Lane 0` to bypass testing.
   - **Resolution:** Keep bare `check-gate` backward-compatible for static hygiene/pack integrity. Gate proof-receipt enforcement behind `--lane <0|1|2|3>` or `--require-receipt`. Under `--lane 0`, check `git diff --numstat HEAD` and fail closed if touched files `>= 3` or changed lines `> 100` (auto-requiring `Lanes 1–3` proof); allow `N/A` exemption without a receipt file **only** when zero executable code files (`CODE_EXTS`) were modified and static syntax/link checks pass. Under `--lane 1..3`, require a fresh workspace-bound receipt with non-proxy commands (`exit_code == 0`, rejecting self-referential `check-gate` or syntax-only receipts when code changed on non-`script` profiles).
4. **Prompt Token Bloat vs. Multi-Phase Enforcement & `READ Full Output` vs. `bounded-exec.sh`/`rtk`**
   - Duplicating the full 5-step gate, failure table, and rationalization table across `P5`, `P6`, `P7`, `P9`, `allrounder-prove-it`, and paired `.toml` files wastes thousands of tokens across phase transitions and risks manifest/eval drift (`<500` line caps, `Next ->`, `release-manifest.json`).
   - Naive `"READ full output"` rules can dump 100 KB+ Gradle/Playwright logs into the main context, conflicting with `scripts/bounded-exec.sh` and `rtk`.
   - **Resolution:** Centralize the canonical gate, claim-to-evidence table, anti-proxy rules, and rationalization table in one self-contained doc (`skills/allrounder-workflow/references/verification-gate.md`), and keep `P5`, `P6`, `P7`, `P9`, and `/allrounder-prove-it` (`.md` + `.toml`) to 2–5 line phase-specific triggers (`<= 250` added tokens per phase). Require bounded inspection of exact exit code + summary/tail via `prove-run` / `bounded-exec.sh` / `rtk`, capping receipt JSON at `<= 4 KB` (secret-redacted) with full raw logs saved to `$TMPDIR`.
5. **Phase 8 / Phase 9 Ordering & `P7` Review Edit Invalidation**
   - `P8 check-gate` runs before `P9` commit, and `P7` fresh-context review fixes invalidate `P6` runtime proof.
   - **Resolution:** Capture proof via `prove-run` in `P5/P6`; if `P7` modifies files, require re-running `prove-run` before `P8 check-gate --lane <N>`; emit the `P9` final receipt referencing `check-gate` output, `verify-ledger` (when present), and `git rev-parse --short HEAD` (never writing tracked edits *after* `P8` unless re-verified).

## Goals vs. Non-Goals

* **In-Scope Goals:**
  * Single canonical reference `skills/allrounder-workflow/references/verification-gate.md` containing the 5-step `IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM` gate, claim-to-evidence table, anti-proxy (`principle-prove-it-works`) rules, and rationalization table.
  * Phase-scoped updates (2–5 lines each, preserving `Next ->` and `<500` line caps) in `allrounder-p5-execute/SKILL.md`, `allrounder-p6-verify/SKILL.md`, `allrounder-p7-review/SKILL.md`, `allrounder-p9-release/SKILL.md`, and paired `.md`/`.toml` commands (`allrounder-p5`, `p6`, `p7`, `p9`, `allrounder-prove-it`, `allrounder-show-me-your-work`).
  * `allrounder.py prove-run` subcommand capturing real command argv, exit code, duration, redacted summary/count digest, `$TMPDIR` log path, `run_id` correlation, and composite workspace fingerprint (`head_sha` + working-tree digest) into `<git-dir>/allrounder/proof-receipt.json` (or `$TMPDIR` non-git fallback).
  * Backward-compatible `allrounder.py check-gate --lane <0..3> [--require-receipt]` enforcement with structured failure codes (`RECEIPT_MISSING`, `RECEIPT_STALE`, `RECEIPT_NONZERO_EXIT`, `RECEIPT_PROXY_ONLY`, `LANE0_OVERFLOW`), secret redaction, and `verify-ledger` tracking both `workflows/allrounder/bin/allrounder.py` and `skills/allrounder-workflow/bin/allrounder.py`.
  * Unit tests (`workflows/allrounder/tests/test_allrounder.py`), eval checks (`skills/allrounder-workflow/evals/run_evals.py`), updated `skills/release-manifest.json`, and synced `vijaychaudhari88/allrounder-workflow-plugins`.
* **Out-of-Scope Non-Goals:**
  * Replacing `verify/ledger.tsv` 5-column TSV format or breaking existing `CONTEXT_LEDGER.md` 6-section invariants.
  * Breaking stateless bare `allrounder.py check-gate --root .` CI calls without `--lane`/`--require-receipt`.
  * Hardcoding language-specific test commands into `allrounder.py` receipt validation, or adding LLM-judge semantic grading inside `check-gate` (semantic proxy auditing stays in `P7` fresh-context review).
  * Writing `Lane 0` `"verification N/A"` ceremony files for routine doc/comment changes.

## Alternatives Weighed

* **Pure prompt-only enforcement in `SKILL.md` without `allrounder.py` support:** Rejected because LLM agents under context pressure ignore prose checklists and report stale or fabricated passes; no mechanical catch exists for post-test dirty edits.
* **Agent-authored receipt JSON/TSV validated by `check-gate`:** Rejected by Goldfish reviews because a model that hallucinates completion can fabricate `"exit_code": 0` in JSON as easily as in chat, violating `principle-prove-it-works`.
* **Overloading `verify/ledger.tsv` with command/exit-code rows:** Rejected because `verify/ledger.tsv` anchors static file hashes (`id\tfile\tsha256\tproperty\tstatus`) in committed repo files, whereas execution receipts are ephemeral per-worktree state that would cause circular commit-hash invalidation.
* **Enforcing strict receipts on bare `check-gate --root .` with no `--lane` flag:** Rejected because `.github/workflows/ci.yml`, `export_plugin_repo.py`, setup commands, and existing scaffold tests invoke `check-gate` statelessly without active task execution receipts.
* **Duplicating full rationalization/gate tables across all 10+ `.md`/`.toml` phase files:** Rejected due to prompt-cache/token overhead (~5k–8k extra tokens) and high risk of multi-file drift.

## Key Decisions & Staging for Next Steps

* Store ephemeral per-worktree receipts under `<git-dir>/allrounder/proof-receipt.json` (with `$TMPDIR/allrounder-proofs/<repo-sha>.json` fallback for non-git paths), keeping `git status` clean and parallel worktrees isolated.
* Separate `verify/ledger.tsv` (committed file-invariant hashes) from `proof-receipt.json` (ephemeral command-run proof), composing both when `--lane >= 2` and `verify/ledger.tsv` is present.
* Require deterministic command recording via `allrounder.py prove-run` (stripping secret env vars, redacting output secrets, capping JSON at `<= 4 KB`, rejecting proxy-only receipts on non-`script` Lanes 1–3 code edits).
* Preserve backward compatibility on bare `check-gate` while activating strict proof checks whenever `--lane <0..3>` or `--require-receipt` is passed (and updating `P8` instructions/commands to pass `--lane`).
* Resolve `upstream-sources.json` references so both `obra/superpowers` (`verification-before-completion`) and `cursor/plugins/pstack` (`principle-prove-it-works`) remain explicitly mapped for future `--upstream-watch` updates.

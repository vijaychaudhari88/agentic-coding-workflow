# Verification Before Completion & Proof-Run Enforcement

*   **Author:** Vijay Chaudhari
*   **Status:** Draft
*   **Date:** 2026-12-09

--------------------------------------------------------------------------------

## Overview

Allrounder embeds short verification notes (`Verification Iron Law`, `prove-it`, `show-me-your-work`) across phase skills and provides a static file/syntax gate (`allrounder.py check-gate`), yet AI agents still claim tasks are finished using cached test runs, proxy checks (such as syntax lint or mocked assertions), or prose statements written after unverified edits. This design adds the 5-step `verification-before-completion` protocol (`IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM`), anti-proxy `principle-prove-it-works` rules, and anti-rationalization checks into one shared plugin reference and targeted phase prompts (`P5`, `P6`, `P7`, `P9`, `/allrounder-prove-it`), backed by a deterministic execution wrapper (`allrounder.py prove-run`) and lane-scaled enforcement in `check-gate`.

## The Problem

LLM agents frequently hallucinate or declare premature completion when under context pressure, after late edits, or when an observation method fails silently:

1. **No cryptographic link between claims and fresh execution:** Nothing in `allrounder.py check-gate` verifies that runtime tests or profile checks ran *after* the last file modification. An agent can run a check, edit code in the working tree without committing, and still cite the prior commit SHA (`HEAD`) or old terminal output.
2. **Proxy substitution goes unchallenged:** Agents treat passing syntax checks, linters, typechecks, or mocked unit tests as proof that the actual target feature works, or accept a subagent's self-reported `"success"` without checking VCS diffs or executing the real artifact.
3. **Rule bloat vs. under-specified phase boundaries:** Copying large failure/rationalization tables verbatim into every phase `SKILL.md` and `.md`/`.toml` command file increases token consumption and causes prompt drift, while omitting phase-specific gates allows rationalization to slip through `P5`–`P9`.
4. **Stateless CI callers vs. strict task completion:** Existing CI checks, `scripts/export_plugin_repo.py`, and unit tests invoke `allrounder.py check-gate --root .` without an active lane or prior test execution; breaking those default calls breaks existing repositories and tests.

## Goals

*   Enforce the 5-step gate (`IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM`), claim-to-evidence rules, anti-proxy direct-verification rules, and anti-rationalization red flags without duplicating bulky tables across skill prompts.
*   Provide an unforgeable execution recorder (`allrounder.py prove-run`) that runs caller-supplied verification commands directly, records actual exit codes, timestamps, secret-scrubbed summary counts, and `$TMPDIR` raw log paths, and binds them to a composite workspace state fingerprint (`head_sha` plus working-tree/file digest).
*   Enforce lane-proportional verification in `allrounder.py check-gate` when invoked with `--lane <0..3>` or `--require-receipt` while preserving full backward compatibility for bare `check-gate --root .` CI/hygiene checks.
*   Prevent `Lane 0` abuse by checking `git diff --numstat` (`<= 2` files and `<= 100` lines) and rejecting doc-only exemptions when executable code extensions (`CODE_EXTS`) change without verification.
*   Isolate per-worktree proof receipts (`<git-dir>/allrounder/proof-receipt.json` with `$TMPDIR` non-git fallback) so `git status` stays clean and parallel `Lane 2/3` worktrees never collide.
*   Keep `skills/allrounder-workflow/` self-contained, pass all unit tests, workspace checks, `evals/run_evals.py`, rebuild `skills/release-manifest.json`, and sync `vijaychaudhari88/allrounder-workflow-plugins`.

## Non-Goals

*   Modifying or overloading `verify/ledger.tsv`'s 5-column TSV format (`id\tfile\tsha256\tproperty\tstatus`) or changing `CONTEXT_LEDGER.md`'s 6 required headings (`LEDGER_SECTIONS`).
*   Breaking existing stateless callers of `allrounder.py check-gate --root .` when `--lane` and `--require-receipt` are omitted.
*   Hardcoding language-specific test commands (e.g., `pytest`, `pnpm test`, `cargo test`) or semantic LLM grading inside `allrounder.py`.
*   Allowing a ceremonial `Lane 0` `"verification N/A"` JSON file to become an escape hatch for untested multi-file code changes.
*   Replacing interactive `P7` fresh-context Goldfish review for judging whether executed commands match `SPEC.md` acceptance criteria.

## Open Questions

None open at design draft stage. Resolved during brainstorm:
- Receipts live under `<git-dir>/allrounder/proof-receipt.json` (`$TMPDIR` non-git fallback), keeping `verify/ledger.tsv` exclusively for committed file invariants.
- Bare `check-gate --root .` stays stateless for CI; receipt enforcement activates via `--lane <0..3>` or `--require-receipt`.

## Critical User Journeys (CUJs)

### CUJ 1: Lanes 1–3 Verification & Ship Flow (`P5 -> P6 -> P7 -> P8 -> P9`)

*   **Given**: An engineering task in Lane `1`, `2`, or `3` with modified files in a git repo or worktree.
*   **When**: The agent runs build/test/oracle commands via `allrounder.py prove-run --root . --lane 2 -- <cmd...>`, completes `P7` review (re-running `prove-run` if `P7` edited code), and runs `allrounder.py check-gate --root . --lane 2 --strict-ledger`.
*   **Then**: `prove-run` executes each command with `shell=False`, records real `exit_code == 0`, redacted summary counts, and `$TMPDIR` log path sealed with `(head_sha, tree_digest)`; `check-gate` verifies all checks are `exit_code == 0`, non-proxy, and match the current workspace fingerprint, returning `GATE PASSED` so `P9` can claim completion.

### CUJ 2: Post-Test Dirty Edit Detection (Anti-Hallucination Catch)

*   **Given**: A passing `proof-receipt.json` recorded at fingerprint `F1` (`head_sha + tree_digest`).
*   **When**: The agent edits any tracked or untracked non-ignored source file before running `P8 check-gate --lane 2`.
*   **Then**: The current `tree_digest` (`F2`) no longer matches `F1`; `check-gate` fails with `RECEIPT_STALE`, lists modified files, and prints the exact `prove-run` remediation command.

### CUJ 3: Lane 0 Lightweight Check vs. Scope Escalation

*   **Given**: A task invoked with `check-gate --root . --lane 0`.
*   **When**: Diff touches `<= 2` files and `<= 100` lines with only documentation/markdown changes (`0` executable `CODE_EXTS` touched).
*   **Then**: `check-gate --lane 0` passes via static syntax/link floor without requiring a runtime receipt. If `CODE_EXTS` files changed without a receipt, or diff touches `>= 3` files or `> 100` lines, `check-gate` fails with `LANE0_OVERFLOW` or `RECEIPT_MISSING` and requires Lanes 1–3 verification.

### CUJ 4: Stateless CI & Plugin Pack Export Checks

*   **Given**: A CI workflow or `export_plugin_repo.py` running on a clean checkout or non-git `$TMPDIR` export directory without prior test runs.
*   **When**: It invokes `allrounder.py check-gate --root .` (with `--strict-ledger` or `--check-diff`, omitting `--lane` and `--require-receipt`).
*   **Then**: `check-gate` runs all static hygiene, syntax, stub, secret, manifest, and `verify-ledger` (if present) checks cleanly and passes backward-compatibly.

## Technical Plan (Architecture)

```text
  Agent / Hook
       │
       ├──[P5/P6]──> allrounder.py prove-run --root . -- <argv...>
       │                 ├─ strips secret env vars & runs subprocess(shell=False)
       │                 ├─ writes bounded tail/raw log to $TMPDIR/allrounder-proofs/
       │                 ├─ redacts SECRET_REGEX / bearer/DSN tokens from summary
       │                 ├─ computes composite fingerprint = (head_sha, tree_digest)
       │                 └─ appends check record to <git-dir>/allrounder/proof-receipt.json (<=4KB)
       │
       ├──[P7 Review]─> Fresh Goldfish inspects SPEC + diff + receipt commands (if code edited -> re-run prove-run)
       │
       └──[P8 Gate]───> allrounder.py check-gate --root . [--lane 0..3] [--require-receipt] [--strict-ledger]
                         ├─ runs static floor, syntax, stub, secret, manifest, verify-ledger
                         ├─ if --lane 0: enforces diff <=2 files & <=100 lines; code edits require receipt
                         └─ if --lane 1..3 or --require-receipt: verifies fresh fingerprint, exit_code==0, non-proxy
```

### 1. Canonical Prompt Split (Single Source of Truth)
*   **Canonical Reference (`skills/allrounder-workflow/references/verification-gate.md`):** Holds the full 5-step `verification-before-completion` gate (`IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM`), Claim-to-Evidence matrix, Red Flags list, Anti-Rationalization table, `principle-prove-it-works` anti-proxy rules (actual execution + diff + `$TMPDIR`/RTK bounded reading instead of proxies or subagent self-reports), and command examples using `prove-run`.
*   **Lean Phase Deltas (`<= 250` tokens added per phase, preserving `Next ->` and `<500` line limits):**
    *   `allrounder-p5-execute` + `/allrounder-p5`: Repro-first red-green, planted-bug mutation check, never substitute mocks for real contract behavior; link `references/verification-gate.md`.
    *   `allrounder-p6-verify` + `/allrounder-p6`: Execute `IDENTIFY -> RUN -> READ -> VERIFY` via `allrounder.py prove-run` / `bounded-exec.sh` against Profile A–H runtime; link `references/verification-gate.md`.
    *   `allrounder-p7-review` + `/allrounder-p7`: Inspect `proof-receipt.json` command list against `SPEC.md` acceptance criteria to catch proxy-only checks; reject rationalizations (`"should pass"`, `"pre-existing"`); remind that any `P7` edit invalidates the `P6` receipt.
    *   `allrounder-p9-release` + `/allrounder-p9` + `/allrounder-show-me-your-work`: `CLAIM` gate requiring `check-gate --lane <N>` pass and `HEAD`-bound receipt alignment after final commit/sync.
    *   `/allrounder-prove-it` (`.md` & `.toml`): Combine 6-property contract check, planted-bug proof, `prove-run` execution capture, and `verify-ledger`.

### 2. Composite Workspace Fingerprint (`_compute_workspace_fingerprint`)
*   **Git repo:** Runs `git rev-parse HEAD` (or `"UNBORN_HEAD"` if unborn) plus SHA-256 over NUL/newline-normalized `git status --porcelain=v1 -z` and file contents of all modified/staged/untracked non-ignored files (`git diff --name-only HEAD` + `git ls-files --others --exclude-standard`, skipping `.allrounder/` and `SKIP_DIRS`). Note: `CONTEXT_LEDGER.md` updates after `P8`? No—if any tracked file changes after `prove-run`, fingerprint changes so stale proofs are caught immediately; only untracked `.git/.../proof-receipt.json` (and `$TMPDIR` logs) are excluded from the fingerprint.
*   **Non-git directory (`"NO_GIT"`):** Deterministically hashes sorted relative paths and SHA-256 contents of files under `root` respecting `SKIP_DIRS` and `SCAN_EXTS` / `.gitignore` exclusions.

### 3. Ephemeral Worktree-Isolated Receipt Storage & Schema (`<= 4 KB`)
*   **Path resolution:** If inside git (`git rev-parse --git-dir`), store at `<git-dir>/allrounder/proof-receipt.json` (natively isolated per `git worktree` and invisible to `git status`). Otherwise store at `${TMPDIR:-/tmp}/allrounder-proofs/<sha256(resolved_root)[:16]>.json`.
*   **JSON Schema (`schema_version: "1.0.0"`):**
    ```json
    {
      "schema_version": "1.0.0",
      "run_id": "uuid4-hex-12",
      "lane": 2,
      "fingerprint": { "vcs": "git", "head_sha": "abc1234", "tree_digest": "sha256..." },
      "checks": [
        {
          "command": "pnpm test",
          "cwd": ".",
          "exit_code": 0,
          "duration_ms": 842,
          "recorded_at": "2026-12-09T09:30:00Z",
          "observed_counts": "3 files, 14 passed",
          "output_digest": "sha256...",
          "log_path": "$TMPDIR/allrounder-proofs/logs/..."
        }
      ]
    }
    ```
*   **Stale reset rule:** When `prove-run` runs at a new `fingerprint`, it replaces the prior stale `checks[]` array cleanly; when `prove-run` runs multiple checks (`typecheck`, `test`, `build`) at the same `fingerprint`, it appends (keeping the most recent 20 checks and truncating log summaries to stay `<= 4 KB`).
*   **Phase 9 `git commit` transition:** `P8 check-gate` passes *before* commit on the uncommitted verified tree (`fingerprint_pre`). When `P9` commits, `allrounder.py check-gate` supports `--rebind` only? No—after committing a reviewed clean working tree whose file contents didn't change, either re-run `prove-run` on clean `HEAD` (recommended for final `HEAD`-bound ship receipt) or re-verify the committed `HEAD`.

### 4. `allrounder.py prove-run` & Redaction
*   Accepts `--root <dir>`, `--lane <0..3>` (optional metadata tag), `--json`, and `-- <cmd...>`.
*   Executes `cmd` directly (`subprocess.run(cmd, cwd=root, shell=False, capture_output=True, env=sanitized_env)` where `STRIPPED_LIVE_SECRET_ENVS` like `AWS_SECRET_ACCESS_KEY`, `GITHUB_TOKEN`, `OPENAI_API_KEY`, `ANTHROPIC_API_KEY` are scrubbed from child env unless explicitly allowed? Wait—keep only safe baseline or scrub known secret prefixes only in output! Redacting output via `SECRET_REGEX` + generic `Bearer [A-Za-z0-9._-]+` ensures tests using local dev env still run while secrets never reach disk receipts!).
*   Extracts compact `observed_counts` line (matching common test/gate summary patterns like `\d+ passed`, `OK`, `GATE PASSED`, etc.), writes full stdout+stderr to `${TMPDIR:-/tmp}/allrounder-proofs/logs/<run_id>.log`, and propagates exit code `returncode` unchanged to the caller.

### 5. `allrounder.py check-gate` Lane Policy & Anti-Proxy Guard
*   Bare `check-gate --root .` (no `--lane`, no `--require-receipt`): Preserves exact existing static checks (plus optional `verify/ledger.tsv` invocation under `--strict-ledger` when `verify/ledger.tsv` exists).
*   `check-gate --root . --lane 0`: Computes `git diff --numstat HEAD` + untracked non-ignored line counts; fails with `LANE0_OVERFLOW` if `files >= 3` or `changed_lines > 100`. If executable `CODE_EXTS` changed, requires a fresh `proof-receipt.json` check matching current fingerprint (`exit_code == 0`); if only non-code/docs changed, static syntax/link checks pass without a receipt file.
*   `check-gate --root . --lane <1|2|3>` (or `--require-receipt`): Fails closed unless `<git-dir>/allrounder/proof-receipt.json` (or `$TMPDIR` fallback) exists, matches current `fingerprint` (`RECEIPT_STALE` otherwise), has `>= 1` check with all recorded checks at `exit_code == 0` (`RECEIPT_NONZERO_EXIT`), and passes the **non-proxy check** (`RECEIPT_PROXY_ONLY`: rejects receipts containing *only* `allrounder.py check-gate`, `true`, `echo`, or standalone `ast.parse`/`bash -n` when non-`script` code files changed).
*   Structured `--json` diagnostics include `lane`, `receipt_status`, `failure_codes[]`, `receipt_fingerprint`, `current_fingerprint`, `stale_ledger_ids[]`, and `remediation_cmd`.

## Alternatives Considered

### Alternative A: Pure Prompt-Only Enforcement in `SKILL.md` Files

*   **Pros:** Zero Python or CLI changes; no new schema or CI flags to maintain.
*   **Cons:** Relies completely on LLM compliance under context pressure; cannot detect edits made after test runs (`stale` claims), self-reported passes, or proxy command substitutions.
*   **Reason for Rejection:** Rejected by author: prompt-only instructions do not stop hallucinated completion or post-test edit drift.

### Alternative B: Agent-Authored Receipt JSON/TSV Validated by `check-gate`

*   **Pros:** Works without routing verification commands through `allrounder.py prove-run`.
*   **Cons:** A model prone to hallucinating `"All tests pass"` can equally hallucinate `"exit_code": 0` in a JSON/TSV receipt file, turning the receipt itself into a spoofable proxy.
*   **Reason for Rejection:** Rejected by author: violates `principle-prove-it-works` because execution provenance must come from direct process capture (`prove-run`), not agent self-report.

### Alternative C: Storing Command Runs Inside `verify/ledger.tsv`

*   **Pros:** Reuses an existing file already mentioned in `/allrounder-prove-it`.
*   **Cons:** `verify/ledger.tsv` uses a fixed 5-column schema (`id\tfile\tsha256\tproperty\tstatus`) checked by existing unit tests and tracks long-lived repo files; storing volatile per-run command results creates schema breakage, git dirtiness, and circular commit-hash invalidation.
*   **Reason for Rejection:** Rejected by author: committed file-invariant ledgers (`verify/ledger.tsv`) and ephemeral execution receipts (`proof-receipt.json`) have distinct lifecycles.

### Alternative D: Breaking Default `allrounder.py check-gate --root .`

*   **Pros:** Zero flags required to trigger strict receipt validation.
*   **Cons:** Breaks stateless CI jobs (`.github/workflows/ci.yml`, `sync-plugins-repo.yml`), `scripts/export_plugin_repo.py`, setup wizards, and existing temp-directory unit tests that have no runtime execution receipt.
*   **Reason for Rejection:** Rejected by author: default `check-gate` must remain backward-compatible for static hygiene while lane-scoped proof activates via `--lane <0..3>` or `--require-receipt`.

### Alternative E: Embedding Full Gate & Rationalization Tables in Every Phase Skill

*   **Pros:** Each skill file becomes self-contained without needing a reference link.
*   **Cons:** Repeats ~80–120 lines across 10+ `.md`/`.toml` files, inflating active context by ~5,000–8,000 tokens across phases and increasing multi-file drift risk.
*   **Reason for Rejection:** Rejected by author: single-source `references/verification-gate.md` plus 2–5 line phase triggers protects token economy and manifest parity.

--------------------------------------------------------------------------------

## Non-Functional Requirements

*   **Security & Privacy:** `allrounder.py prove-run` scrubs known secret patterns (`SECRET_REGEX`, `Bearer` tokens, inline URL credentials `scheme://user:pass@host`) before writing `observed_counts` or receipt JSON, keeps `shell=False` to block command injection, and strips sensitive env vars from recorded summaries while isolating raw logs in `$TMPDIR`.
*   **Performance & Token Overhead:** `check-gate` stays `O(file-hash)` without re-running target test suites (`<1s` typical runtime). `proof-receipt.json` stays `<= 4 KB` (bounded to latest 20 checks), and prompt additions stay `<= 250` tokens per active phase skill (`SKILL.md < 500` lines).
*   **Rollout & Rollback:** Bare `check-gate` maintains full backward compatibility for existing scripts and CI. Users upgrade atomically via `install-allrounder.py --update --prune`, which backs up prior files to `$TMPDIR/allrounder-update-backup` for one-step rollback.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

### Target Files to Create / Modify

#### 1. `skills/allrounder-workflow/references/verification-gate.md` (Create)
*   **Type / Scope:** Canonical Markdown Reference Document
*   **Rationale:** Single source of truth for the `verification-before-completion` 5-step gate, claim-to-evidence proof table, Red Flags, Anti-Rationalization table, and `principle-prove-it-works` anti-proxy rules, preventing prompt duplication and multi-file drift across skills and `.toml`/`.md` commands.
*   **Proposed Changes:** Document the Iron Law (`NO COMPLETION CLAIMS WITHOUT FRESH VERIFICATION EVIDENCE`), 5-step Gate Function (`IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM`), Claim-to-Evidence matrix (mapping claims like tests pass, build succeeds, bug fixed, regression test works, agent completed, requirements met to exact required evidence vs. insufficient proxies), Direct Verification / Anti-Proxy rules (reject file mtimes, subagent self-reports, cached output, or "it compiles"; suspect observation method first; bounded reading of `$TMPDIR` logs/RTK output rather than dumping raw multi-hundred-line logs), Red Flags & Rationalization table, and `allrounder.py prove-run` + `check-gate --lane <N>` CLI usage.

#### 2. `skills/allrounder-workflow/bin/allrounder.py` (Modify)
*   **Type / Scope:** Core Workflow & Gate CLI (`Python 3`)
*   **Rationale:** Provides tamper-resistant execution capture (`prove-run`) sealed by a composite workspace fingerprint (`head_sha` + working-tree digest) and enforces lane-proportional verification in `check-gate` while remaining toolchain-agnostic and backward-compatible on stateless calls.
*   **Proposed Changes:**
    *   Add `_resolve_receipt_path(root: Path) -> Path`: resolves `<git-dir>/allrounder/proof-receipt.json` inside git repos/worktrees or `${TMPDIR:-/tmp}/allrounder-proofs/<sha256(root)[:16]>.json` outside git.
    *   Add `_compute_workspace_fingerprint(root: Path) -> dict`: returns `{"vcs": "git"|"none", "head_sha": ..., "tree_digest": ...}` hashing `git status --porcelain=v1 -z` plus modified/staged/untracked non-ignored file contents (or deterministic non-ignored file tree hashes outside git), skipping `SKIP_DIRS` and receipt artifacts.
    *   Add `_redact_text(text: str) -> str` and `_extract_observed_counts(stdout: str, stderr: str) -> str`: scrubs `SECRET_REGEX`, `Bearer` tokens, and `scheme://user:pass@host` credentials before recording up to a `<= 4 KB` receipt JSON, writing full raw logs under `${TMPDIR:-/tmp}/allrounder-proofs/logs/<run_id>.log`.
    *   Add `run_prove_run(root: Path, cmd: list[str], lane: int | None = None) -> dict` and CLI subcommand `prove-run --root <dir> [--lane 0..3] [--json] -- <cmd...>`: runs `subprocess.run(cmd, cwd=root, shell=False)`, records `command`, `exit_code`, `duration_ms`, `observed_counts`, `output_digest`, `log_path`, `run_id`, `fingerprint`, appends to current fingerprint's `checks[]` (resetting when fingerprint changes, capping at 20 entries and `<= 4 KB`), and returns `cmd` exit code.
    *   Extend `run_check_gate(root: Path, strict_ledger: bool = False, check_diff: bool = False, lane: int | None = None, require_receipt: bool = False) -> dict` and `build_parser()`:
        *   Keep bare `check-gate` (`lane is None and not require_receipt`) backward-compatible, plus run `run_verify_ledger()` on `verify/ledger.tsv` when `--strict-ledger` is passed and `verify/ledger.tsv` exists (failing on `stale`/`missing` ledger entries).
        *   Under `lane == 0`: compute touched files and lines (`git diff --numstat HEAD` + untracked non-ignored files); emit `LANE0_OVERFLOW` if `files >= 3` or `lines > 100`; if `CODE_EXTS` changed, require fresh `proof-receipt.json` matching current fingerprint with `exit_code == 0`; if doc/non-code only, allow static floor/syntax pass without receipt file.
        *   Under `lane in (1, 2, 3)` or `require_receipt`: validate `<git-dir>/allrounder/proof-receipt.json` (or fallback) against current fingerprint, fail with structured error codes (`RECEIPT_MISSING`, `RECEIPT_STALE`, `RECEIPT_NONZERO_EXIT`, `RECEIPT_PROXY_ONLY`), reject trivial/self-referential proxy-only command lists (`check-gate`, `true`, `echo`, standalone syntax checks on non-`script` code edits), and emit `remediation_cmd` in `--json` and CLI output.

#### 3. `skills/allrounder-p5-execute/SKILL.md` & `skills/allrounder-workflow/commands/allrounder-p5.{md,toml}` (Modify)
*   **Type / Scope:** Phase 5 Skill & Slash Command Pair
*   **Rationale:** Strengthens fail-first Red-Green + planted-bug discipline and prohibits mock/stub proxy substitution during implementation (`<= 250` added tokens, keeping `Next ->` intact).
*   **Proposed Changes:** Reference [../allrounder-workflow/references/verification-gate.md](../allrounder-workflow/references/verification-gate.md), explicitly forbid trusting mocks/proxies for behavior under test, and recommend routing verification runs through `prove-run`.

#### 4. `skills/allrounder-p6-verify/SKILL.md` & `skills/allrounder-workflow/commands/allrounder-p6.{md,toml}` (Modify)
*   **Type / Scope:** Phase 6 Skill & Slash Command Pair (`allowed-tools: read_file run_command`)
*   **Rationale:** Makes Phase 6 the operational home of the 5-step `IDENTIFY -> RUN -> READ -> VERIFY` gate and `principle-prove-it-works` direct runtime execution without altering `allowed-tools`.
*   **Proposed Changes:** Embed concise 5-step execution checklist calling `allrounder.py prove-run --root . -- <cmd...>` + bounded log inspection (`bounded-exec.sh`/`rtk` + `$TMPDIR` raw log), state anti-proxy rule ("it compiles"/mtime/self-report do not count; suspect observation method first on failure), link `../allrounder-workflow/references/verification-gate.md` (fixing stale `skills/` relative link), and preserve `Next ->`.

#### 5. `skills/allrounder-p7-review/SKILL.md` & `skills/allrounder-workflow/commands/allrounder-p7.{md,toml}` (Modify)
*   **Type / Scope:** Phase 7 Review Skill & Slash Command Pair
*   **Rationale:** Requires independent Goldfish reviewers to audit the recorded `proof-receipt.json` commands against `SPEC.md` acceptance criteria (catching semantic proxy checks) and invalidates prior receipts if `P7` modifies code.
*   **Proposed Changes:** Add checklist step verifying receipt commands cover real Profile/Spec behavior (rejecting `"should pass"` or `"pre-existing"` rationalizations) and requiring a fresh `prove-run` after any `P7` fix edit before proceeding to `P8`. Keep `Next ->`.

#### 6. `skills/allrounder-p8-security/SKILL.md` & `skills/allrounder-workflow/commands/allrounder-p8.{md,toml}` (Modify)
*   **Type / Scope:** Phase 8 Gate Skill & Slash Command Pair
*   **Rationale:** Connects `P8` `check-gate` invocation to active lane proof verification while preserving backward compatibility for un-laned hygiene checks.
*   **Proposed Changes:** Document passing `--lane <0..3>` (e.g., `check-gate --root . --lane <N> --strict-ledger`) during task closeout so receipt freshness, diff floor, ledger hashes, and redaction are enforced before `P9`. Keep `Next ->`.

#### 7. `skills/allrounder-p9-release/SKILL.md` & `skills/allrounder-workflow/commands/allrounder-p9.{md,toml}` (Modify)
*   **Type / Scope:** Phase 9 Release Skill & Slash Command Pair
*   **Rationale:** Enforces Step 5 (`CLAIM`) of the 5-step gate—refusing completion claims without fresh `check-gate --lane <N>` confirmation and final `HEAD` alignment after committing.
*   **Proposed Changes:** Require exact freshly observed command counts + `check-gate --lane <N>` output (re-verifying after final commit if `HEAD` changed for `HEAD`-bound ship receipt) and link `../allrounder-workflow/references/verification-gate.md`. Keep `Next ->`.

#### 8. `skills/allrounder-workflow/commands/allrounder-prove-it.{md,toml}` & `allrounder-show-me-your-work.{md,toml}` (Modify)
*   **Type / Scope:** Standalone Proof & Evidence Slash Commands
*   **Rationale:** Integrates `principle-prove-it-works` direct runtime/artifact verification and `allrounder.py prove-run` into `/allrounder-prove-it` and updates `/allrounder-show-me-your-work` to require receipt-backed claims instead of prose summaries.
*   **Proposed Changes:** Align `/allrounder-prove-it` (`.md` + `.toml`) with `prove-run` + 6-property + planted-bug + `verify-ledger`, and update `/allrounder-show-me-your-work` (`.md` + `.toml`) to forbid `"should"`/`"Done!"` without `prove-run` / `check-gate` output.

#### 9. `skills/allrounder-setup/scripts/init-project.py` (Modify)
*   **Type / Scope:** Project Scaffolding Script
*   **Rationale:** Ensures target workspaces exclude runtime proof directories (`.allrounder/`, `.allrounder-freeze`) cleanly if any fallback runtime state sits inside `.allrounder/`.
*   **Proposed Changes:** Add `.allrounder/` and `.allrounder-freeze` to `_render_ignore_block(".gitignore")`, `.ignore`, and `.agentignore` idempotently.

#### 10. `skills/allrounder-workflow/upstream-sources.json` & `verify/ledger.tsv` (Modify)
*   **Type / Scope:** Upstream Source Registry & Invariant Hash Ledger
*   **Rationale:** Tracks `verification-before-completion` (`obra/superpowers`) and `principle-prove-it-works` (`backnotprop/pstack` / `cursor/plugins`) adoption accurately for future `--upstream-watch` updates, and anchors canonical `skills/allrounder-workflow/bin/allrounder.py` alongside `workflows/allrounder/bin/allrounder.py` in `verify/ledger.tsv`.
*   **Proposed Changes:** Update `adopted` mappings in `upstream-sources.json` (recording `skills/allrounder-workflow/references/verification-gate.md` and modified phase skills); run `verify-ledger --sync` and track canonical `allrounder.py`.

#### 11. `workflows/allrounder/tests/test_allrounder.py`, `workflows/allrounder/tests/test_init_project.py` & `skills/allrounder-workflow/evals/run_evals.py` (Modify)
*   **Type / Scope:** Automated Unit Tests & Eval Suite
*   **Rationale:** Provides regression coverage for `prove-run`, composite fingerprint invalidation, secret redaction, `Lane 0` vs `Lanes 1–3` enforcement, proxy rejection, non-git `$TMPDIR` fallback, backward-compatible bare `check-gate`, and skill/command link integrity.
*   **Proposed Changes:** Add unit tests covering all new CLI behaviors in `test_allrounder.py`, ignore rules in `test_init_project.py`, and assertion in `run_evals.py` verifying `references/verification-gate.md` links, `Next ->` narration, and `prove-run` / `check-gate --lane` behavior on an isolated temp repo.

#### 12. `skills/release-manifest.json` & `vijaychaudhari88/allrounder-workflow-plugins` (Modify / Sync)
*   **Type / Scope:** Distribution Manifest & Standalone Plugin Repo
*   **Rationale:** Keeps `skills/release-manifest.json` SHA-256 checksums current after edits and publishes changes via `scripts/export_plugin_repo.py` so `--update` pulls cleanly without cloning.
*   **Proposed Changes:** Rebuild manifest via `python3 skills/allrounder-setup/scripts/install-allrounder.py --build-manifest`, export via `scripts/export_plugin_repo.py`, verify exported repo tests/evals/gate, and push both remotes (or await explicit commit/push approval at release).

### Verification Plan

*   **Unit & Integration Tests:** `python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py' -v` (covering new `prove-run`, `check-gate --lane 0..3`, staleness, redaction, proxy detection, non-git fallback, and backward compatibility).
*   **Workspace & Link Audit:** `./scripts/check-workspace.sh` (`stub-audit.py --all --check-links`, syntax/AST checks, zero stubs/placeholders).
*   **Eval Suite:** `python3 skills/allrounder-workflow/evals/run_evals.py` (trigger routing, hooks, narration parity, intra-`skills/` links, external temp-dir CLI checks).
*   **Gate & Ledger:** `python3 skills/allrounder-workflow/bin/allrounder.py prove-run --root . --lane 2 -- python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py'` followed by `python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --lane 2 --strict-ledger` and `verify-ledger --root . --ledger verify/ledger.tsv`.
*   **Exported Standalone Plugins Repo:** Re-run `unittest`, `check-gate --root .`, and `evals/run_evals.py` inside exported `allrounder-workflow-plugins` tree.




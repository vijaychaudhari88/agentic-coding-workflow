# Verification Before Completion & Proof-Run Enforcement

*   **Author:** Vijay Chaudhari
*   **Status:** Proposed
*   **Date:** 2026-12-09

--------------------------------------------------------------------------------

## Overview

Allrounder is a 9-phase agentic coding workflow (`P1` Substrate through `P9` Release) scaled across four risk lanes (`Lane 0`: trivial `<= 2`-file/`<= 100`-line edits; `Lane 1`: standard feature; `Lane 2`: multi-component spec-anchored with parallel git worktrees; `Lane 3`: AI/eval pipelines) and eight target runtime profiles (`Profile A–H`, e.g., Web, Android, Backend, Scripts, AI). Currently, Allrounder embeds short prose reminders (`Verification Iron Law` in `P6`, `prove-it` in `P5`, `show-me-your-work` in `P9`) and provides a static hygiene/syntax gate (`allrounder.py check-gate`), yet LLM agents can still declare premature completion using cached test outputs, proxy checks (such as syntax lint or mocked unit tests), or prose claims written after unverified edits. This design embeds the 5-step `verification-before-completion` protocol (`IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM`), direct-verification `principle-prove-it-works` rules (verify real artifacts/diffs, not proxies or subagent self-reports), and anti-rationalization checks into one shared plugin reference and targeted phase prompts, backed by a direct execution recorder (`allrounder.py prove-run`) and lane-scaled enforcement in `check-gate`.

## The Problem

1. **No hash-bound link between claims and fresh execution:** Nothing in `allrounder.py check-gate` verifies that runtime tests or profile checks ran *after* the last file modification. An agent can run a check, edit code in the working tree without committing, and still cite the prior commit SHA (`HEAD`) or stale terminal output.
2. **Proxy substitution goes unchallenged:** Agents treat passing syntax checks, linters, typechecks, or mocked unit tests as proof that the actual target feature works, or accept a subagent's self-reported `"success"` without checking VCS diffs or executing the real artifact.
3. **Rule bloat vs. under-specified phase boundaries:** Copying large failure/rationalization tables verbatim into every phase `SKILL.md` and `.md`/`.toml` command file (`~80–120` lines across `10+` files) increases token consumption and causes prompt drift, while omitting phase-specific gates allows rationalization to slip through `P5`–`P9`.
4. **Stateless CI callers vs. strict task completion:** Existing CI checks, `scripts/export_plugin_repo.py`, and unit tests invoke `allrounder.py check-gate --root .` without an active lane or prior test execution; breaking those default calls breaks existing repositories and tests.

## Goals

*   Enforce the 5-step gate (`IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM`), claim-to-evidence rules, direct-verification (`principle-prove-it-works`) rules, and anti-rationalization red flags without duplicating bulky tables across skill prompts.
*   Provide a subprocess-captured execution recorder (`allrounder.py prove-run`) that runs caller-supplied verification commands directly, records actual exit codes and bounded redacted logs, and binds them to a composite workspace state fingerprint (`head_sha`, `tree_sha`, and working-tree digest).
*   Enforce lane-proportional verification in `allrounder.py check-gate` when invoked with `--lane <0..3>` or `--require-receipt` while preserving backward compatibility for unflagged `check-gate --root .` CI/hygiene checks.
*   Prevent `Lane 0` abuse by checking `git diff --numstat` (`<= 2` files and `<= 100` lines) and restricting doc-only exemptions to a strict allowlist (`{.md, .txt, .rst}`).
*   Isolate per-worktree proof receipts (`<git-dir>/allrounder/proof-receipt.json` with `$TMPDIR` non-git fallback) so `git status` stays clean and parallel `Lane 2/3` worktrees never collide.
*   Keep `skills/allrounder-workflow/` self-contained, pass all unit tests, workspace checks, `evals/run_evals.py`, rebuild `skills/release-manifest.json`, and verify standalone export via `scripts/export_plugin_repo.py`.

## Non-Goals

*   Modifying or overloading `verify/ledger.tsv`'s 5-column TSV format (`id\tfile\tsha256\tproperty\tstatus`) or changing `CONTEXT_LEDGER.md`'s 6 required headings (`LEDGER_SECTIONS`).
*   Breaking existing stateless callers of `allrounder.py check-gate --root .` when `--lane`, `--require-receipt`, and `--strict-ledger` are omitted.
*   Hardcoding language-specific test commands (e.g., `pytest`, `pnpm test`, `cargo test`) or semantic LLM grading inside `allrounder.py`.
*   Adding a `Lane 0` `"verification N/A"` bypass file to exempt multi-file code edits from verification.
*   Replacing interactive `P7` fresh-context Goldfish review (unbiased subagent review without prior chat history) for judging whether executed commands match `SPEC.md` acceptance criteria.

## Open Questions

None open at design draft stage. Resolved during brainstorm:

*   Receipts live under `<git-dir>/allrounder/proof-receipt.json` (`$TMPDIR` non-git fallback), keeping `verify/ledger.tsv` exclusively for committed file invariants.
*   Bare `check-gate --root .` stays stateless for CI; receipt enforcement activates via `--lane <0..3>` or `--require-receipt`.

## Critical User Journeys (CUJs)

### CUJ 1: Lanes 1–3 Verification & Ship Flow (`P5 -> P6 -> P7 -> P8 -> P9`)

*   **Given**: An engineering task in Lane `1`, `2`, or `3` with modified files in a git repo or worktree.
*   **When**: The agent runs build/test/oracle commands via `allrounder.py prove-run --root . --lane 2 -- <cmd...>`, completes `P7` review (re-running `prove-run` if `P7` edited code), and runs `allrounder.py check-gate --root . --lane 2 --strict-ledger`.
*   **Then**: `prove-run` executes each command with `shell=False`, records real `exit_code == 0` sealed with `(head_sha, tree_sha, tree_digest)`, and `check-gate` verifies all checks are `exit_code == 0`, pass the `RECEIPT_PROXY_ONLY` denylist, and match the current workspace snapshot (including clean `HEAD^{tree}` equivalence after `P9` `git commit`), returning `GATE PASSED`.

### CUJ 2: Post-Test Dirty Edit Detection (Anti-Hallucination Catch)

*   **Given**: A passing `proof-receipt.json` recorded at fingerprint `F1`.
*   **When**: The agent edits any tracked or untracked non-ignored source file before running `P8 check-gate --lane 2`.
*   **Then**: The current `tree_digest` (`F2`) no longer matches `F1`; `check-gate` fails with `RECEIPT_STALE`, lists modified files, and prints the exact `prove-run` remediation command.

### CUJ 3: Lane 0 Lightweight Check vs. Scope Escalation

*   **Given**: A task invoked with `check-gate --root . --lane 0`.
*   **When**: Diff touches `<= 2` files and `<= 100` lines with only documentation files (`{.md, .txt, .rst}`).
*   **Then**: `check-gate --lane 0` passes via static syntax/link floor without requiring a runtime receipt. If any non-doc file changed without a receipt, or diff touches `>= 3` files or `> 100` lines, `check-gate` fails with `LANE0_OVERFLOW` or `RECEIPT_MISSING` and requires Lanes 1–3 verification.

### CUJ 4: Stateless CI & Plugin Pack Export Checks

*   **Given**: A CI workflow or `export_plugin_repo.py` running on a clean checkout or non-git `$TMPDIR` export directory without prior test runs.
*   **When**: It invokes bare `allrounder.py check-gate --root .` (omitting `--lane`, `--require-receipt`, and `--strict-ledger`, or passing `--static-only`).
*   **Then**: `check-gate` runs all static hygiene, syntax, stub, secret, and manifest checks and passes backward-compatibly.

## Technical Plan (Architecture)

```text
  Agent
   │
   ├──[P5/P6]──> allrounder.py prove-run --root . [--cwd sub] [--timeout 300] -- <argv...>
   │                 ├─ runs subprocess(shell=False), streams/bounds output, writes $TMPDIR log
   │                 ├─ computes composite snapshot = (head_sha, tree_sha, tree_digest)
   │                 └─ atomically updates <git-dir>/allrounder/proof-receipt.json (<=4KB, flock)
   │
   ├──[P7 Review]─> Fresh Goldfish inspects SPEC + diff + receipt commands (if code edited -> re-run prove-run)
   │
   └──[P8/P9]────> allrounder.py check-gate --root . [--lane 0..3] [--require-receipt] [--strict-ledger]
                     ├─ runs static floor, syntax, stub, secret, manifest, verify-ledger (if --strict-ledger)
                     ├─ if --lane 0: enforces diff <=2 files & <=100 lines; non-doc edits require receipt
                     └─ if --lane 1..3 or --require-receipt: verifies fresh snapshot/tree_sha, exit_code==0, proxy denylist
```

### 1. Canonical Prompt Split (Single Source of Truth)

*   **Canonical Reference (`skills/allrounder-workflow/references/verification-gate.md`):** Holds the full 5-step `verification-before-completion` gate (`IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM`), Claim-to-Evidence matrix, Red Flags list, Anti-Rationalization table, `principle-prove-it-works` direct-verification rules (reject proxies, mtimes, cached output, and subagent self-reports), and `allrounder.py prove-run` + `check-gate --lane <N>` usage.
*   **Lean Phase Deltas (`<= 250` added tokens per phase, preserving `Next ->` self-narration and `<500` line limits):**
    *   `allrounder-p5-execute` + `/allrounder-p5`: Repro-first red-green, planted-bug mutation check (confirming tests fail on a planted bug before trusting a pass), 6-property contract check (`States`, `Transitions`, `Preconditions`, `Postconditions`, `Invariants`, `Liveness`), and no mock proxy substitution; link `../allrounder-workflow/references/verification-gate.md` (and `../references/verification-gate.md` inside `commands/`).
    *   `allrounder-p6-verify` + `/allrounder-p6`: Execute `IDENTIFY -> RUN -> READ -> VERIFY` via `allrounder.py prove-run` against Profile A–H runtime (self-contained, no `scripts/bounded-exec.sh` dependency); fix stale `skills/` relative link in `SKILL.md` to `../allrounder-workflow/references/03-target-profiles.md`.
    *   `allrounder-p7-review` + `/allrounder-p7`: Inspect `proof-receipt.json` command list against `SPEC.md` acceptance criteria to catch semantic proxy checks (`eslint`/`tsc`/mocks); reject rationalizations; require a fresh `prove-run` if `P7` modifies code.
    *   `allrounder-p8-security` + `/allrounder-p8`: Pass `--lane <0..3>` during task closeout (`check-gate --root . --lane <N> --strict-ledger`), while keeping bare `check-gate --root .` documented for stateless CI hygiene.
    *   `allrounder-p9-release` + `/allrounder-p9` + `/allrounder-show-me-your-work`: `CLAIM` gate requiring `check-gate --lane <N>` pass and `HEAD`-bound receipt alignment.
    *   `/allrounder-prove-it` (`.md` & `.toml`): Combine 6-property contract check, planted-bug proof, `prove-run`, and `allrounder.py verify-ledger`.

### 2. Composite Workspace Snapshot (`_compute_workspace_fingerprint`)

*   **Git repo:** Computes `head_sha` via `git rev-parse HEAD` (or `"UNBORN_HEAD"` if unborn), `tree_sha` via `git rev-parse HEAD^{tree}` (or `"UNBORN_TREE"`), and `tree_digest` as SHA-256 over normalized `git status --porcelain=v1 -z` plus modified, staged, and untracked non-ignored file contents, excluding `.allrounder-freeze`, `SKIP_DIRS`, and receipt paths.
*   **Clean-commit equivalence (`P8 -> P9`):** When `check-gate` compares a pre-commit receipt against a clean post-commit `HEAD` (`git status --porcelain` is empty), if `HEAD^{tree}` matches the receipt's effective pre-commit tree (or only `CONTEXT_LEDGER.md` changed with zero code-file changes), `check-gate` accepts the receipt without forcing a full slow-suite re-run.
*   **Non-git directory (`"NO_GIT"`):** Sets `head_sha = "NO_GIT"`, `tree_sha = "NO_GIT"`, and hashes all sorted non-ignored files under `root` (respecting `SKIP_DIRS`, `.allrounder-freeze`, and binary/size guard).

### 3. Ephemeral Worktree-Isolated Receipt Storage & Schema (`<= 4 KB`)

*   **Path resolution:** Inside git (`git rev-parse --git-dir`), receipts are stored at `<git-dir>/allrounder/proof-receipt.json` (isolated per `git worktree` and invisible to `git status`). Outside git, receipts are stored at `${TMPDIR:-/tmp}/allrounder-proofs/<sha256(resolved_root)[:16]>.json`.
*   **Minimal JSON Schema (`schema_version: "1.0.0"`):**
    ```json
    {
      "schema_version": "1.0.0",
      "lane": 2,
      "fingerprint": { "vcs": "git", "head_sha": "abc1234", "tree_sha": "def5678", "tree_digest": "sha256..." },
      "checks": [
        { "command": "pnpm test", "cwd": ".", "exit_code": 0, "recorded_at": "2026-12-09T09:30:00Z" }
      ]
    }
    ```
*   **Concurrency, Sticky-Failure Replacement & Cap:** Writes use `fcntl.flock` + atomic `os.replace`. Re-running `(command, cwd)` at the same fingerprint replaces the prior entry for `(command, cwd)` (clearing transient `exit_code != 0` failures once passing). A new fingerprint resets `checks[]`; if serialized JSON exceeds `4 KB` or `20` entries, oldest entries are evicted first.

### 4. `allrounder.py prove-run` & Bounded Redacted Logs

*   Accepts `--root <dir>`, `--cwd <rel_dir>` (validated inside `root`), `--lane <0..3>`, `--timeout <sec>` (default `300`), `--json`, and `-- <cmd...>`.
*   Executes `cmd` directly (`subprocess.run(cmd, cwd=target_cwd, shell=False, timeout=timeout)`), forwarding its real exit code unchanged and printing bounded head+tail output (with full redacted log saved to `${TMPDIR:-/tmp}/allrounder-proofs/logs/` using `0700`/`0600` permissions, retaining latest 50 logs).
*   Redacts `SECRET_REGEX`, `Bearer` / `Basic` auth headers, inline URL credentials, `?token=`/`?key=` query params, and `.env`-style `KEY=VALUE` lines in saved logs.

### 5. `allrounder.py check-gate` Lane Policy & Anti-Proxy Guard

*   Bare `check-gate --root .` (no `--lane`, no `--require-receipt`, no `--strict-ledger`): Preserves existing static checks. Passing `--strict-ledger` also runs `run_verify_ledger()` when `verify/ledger.tsv` exists.
*   `check-gate --root . --lane 0`: In git repos, computes touched files and lines (`git diff --numstat HEAD` + untracked non-ignored files, or all non-ignored files on `UNBORN_HEAD`); in `NO_GIT` dirs, inspects all non-ignored files. Fails with `LANE0_OVERFLOW` if `files >= 3` or `changed_lines > 100`. If any file outside `{.md, .txt, .rst}` changed, requires a fresh `proof-receipt.json` (`exit_code == 0`).
*   `check-gate --root . --lane <1|2|3>` (or `--require-receipt`): Fails closed unless `proof-receipt.json` matches current `fingerprint` (or clean `HEAD^{tree}` equivalence), has `>= 1` check with all checks at `exit_code == 0` (`RECEIPT_NONZERO_EXIT`), and passes `RECEIPT_PROXY_ONLY` (rejects receipts containing *only* self-referential/noop/inline one-liners: `allrounder.py check-gate`, `true`, `echo`, `python3 -c`, `node -e`). Semantic proxy adequacy (`eslint`/`tsc`/mocks vs `SPEC.md`) is audited in `P7` review.

## Alternatives Considered

### Alternative A: Pure Prompt-Only Enforcement in `SKILL.md` Files

*   **Pros:** Zero Python or CLI changes; no new schema or CI flags to maintain.
*   **Cons:** Relies completely on LLM compliance under context pressure; cannot detect edits made after test runs (`stale` claims), self-reported passes, or proxy command substitutions.
*   **Reason for Rejection:** Prompt-only instructions do not stop premature completion claims or post-test edit drift.

### Alternative B: Agent-Authored Receipt JSON/TSV Validated by `check-gate`

*   **Pros:** Works without routing verification commands through `allrounder.py prove-run`.
*   **Cons:** A model that hallucinates `"All tests pass"` can equally write `"exit_code": 0` in a JSON/TSV receipt file.
*   **Reason for Rejection:** Execution provenance must come from direct subprocess capture (`prove-run`), not agent self-report.

### Alternative C: Automatic Harness Hook Capture (`PreToolUse` / `PostToolUse`) Only

*   **Pros:** Zero CLI wrapper (`prove-run`) needed if hooks intercept every shell command.
*   **Cons:** Hook payloads and matchers vary across harnesses (Claude Code, Gemini/Antigravity, Codex, OpenCode) and are absent in plain CLI/CI runs.
*   **Reason for Rejection:** Harness-agnostic `allrounder.py prove-run` works identically across all 13 supported harnesses and CI.

### Alternative D: Storing Command Runs Inside `verify/ledger.tsv`

*   **Pros:** Reuses an existing file already mentioned in `/allrounder-prove-it`.
*   **Cons:** `verify/ledger.tsv` uses a fixed 5-column schema (`id\tfile\tsha256\tproperty\tstatus`) checked by existing unit tests and tracks long-lived repo files; storing volatile per-run command results causes schema breakage and uncommitted working-tree changes.
*   **Reason for Rejection:** Committed file-invariant ledgers (`verify/ledger.tsv`) and ephemeral execution receipts (`proof-receipt.json`) have distinct lifecycles.

### Alternative E: Breaking Default `allrounder.py check-gate --root .`

*   **Pros:** Zero flags required to trigger strict receipt validation.
*   **Cons:** Breaks stateless CI jobs (`.github/workflows/ci.yml`, `sync-plugins-repo.yml`), `scripts/export_plugin_repo.py`, setup wizards, and existing temp-directory unit tests that have no runtime execution receipt.
*   **Reason for Rejection:** Default `check-gate` must remain backward-compatible for static hygiene while lane-scoped proof activates via `--lane <0..3>` or `--require-receipt`.

### Alternative F: Embedding Full Gate & Rationalization Tables in Every Phase Skill

*   **Pros:** Each skill file becomes self-contained without needing a reference link.
*   **Cons:** Repeats `~80–120` lines across `10+` `.md`/`.toml` files, increasing per-file maintenance surface and multi-file drift risk.
*   **Reason for Rejection:** Single-source `references/verification-gate.md` plus 2–5 line phase triggers protects token economy and manifest parity.

## Non-Functional Requirements

*   **Security & Privacy:** `allrounder.py prove-run` scrubs sensitive patterns (`SECRET_REGEX`, `Bearer`/`Basic` headers, inline URL credentials, `?token=`/`?key=` params, `.env` `KEY=VALUE` lines) before writing `$TMPDIR` logs, keeps `shell=False` to block command injection, and creates `$TMPDIR/allrounder-proofs` with `0700`/`0600` permissions.
*   **Performance & Token Overhead:** `check-gate` runs in time linear in scanned file bytes without re-running target test suites (latency budget `<1s` on typical repos). `proof-receipt.json` stays `<= 4 KB`, and prompt additions stay `<= 250` tokens per active phase skill (`SKILL.md < 500` lines).
*   **Rollout & Rollback:** Unflagged `check-gate` maintains backward compatibility for existing scripts and CI. Users upgrade via `install-allrounder.py --update --prune` (sequential writes with pre-write SHA-256 verification; prior updated files backed up to `$TMPDIR/allrounder-update-backup` for manual restoration, while `--prune` removes orphaned files).

## Risks & Mitigations

*   **Threat-Model Limit (Unsigned Local JSON):** Because `proof-receipt.json` is an unsigned local JSON file, an adversarial process with filesystem access could still edit it directly or run a trivial script. **Mitigation:** Narrow claims to accidental staleness and workflow discipline (`subprocess-captured`, `hash-bound`), block `check-gate`/`true`/`echo`/`-c`/`-e` one-liners in `RECEIPT_PROXY_ONLY`, and rely on `P7` fresh-context Goldfish review for semantic adequacy.
*   **Large-Repo Hashing Cost:** Hashing all untracked non-ignored files in `NO_GIT` mode on huge trees could exceed the `<1s` budget. **Mitigation:** Respect `SKIP_DIRS` and `.gitignore` exclusions, skip binaries `> 2 MB` in `NO_GIT` hashing, and fail fast on `timeout`.
*   **Opt-In `--lane` Bypass:** If an agent omits `--lane` at `P8`, bare `check-gate` skips receipt validation. **Mitigation:** Update `P8`/`P9` skills and slash commands to pass `--lane <N>` explicitly and surface `--lane` usage in `check-gate` output.

--------------------------------------------------------------------------------

## Detailed Implementation Plan

### Phase 1: Core CLI (`allrounder.py`) & Unit Tests

1. **`skills/allrounder-workflow/bin/allrounder.py` (Modify):**
   *   Add `_resolve_receipt_path`, `_compute_workspace_fingerprint` (git `head_sha`/`tree_sha`/`tree_digest`, `UNBORN_HEAD`, `NO_GIT` fallback, excluding `.allrounder-freeze`), `_redact_text`, `run_prove_run` (`--root`, `--cwd`, `--lane`, `--timeout`, `--json`, `fcntl.flock` + `os.replace`, `<= 4 KB` oldest-first eviction, sticky-failure replacement on same `(command, cwd)`), and `run_check_gate` (`--lane 0..3`, `--require-receipt`, `LANE0_OVERFLOW`, `RECEIPT_MISSING`, `RECEIPT_STALE`, `RECEIPT_NONZERO_EXIT`, `RECEIPT_PROXY_ONLY`, `--strict-ledger` `verify-ledger` integration).
2. **`workflows/allrounder/tests/test_allrounder.py` (Modify):**
   *   Add unit tests covering: `prove-run` success/failure + `$TMPDIR` log redaction, `NO_GIT` `$TMPDIR` fallback, `UNBORN_HEAD`, `> 4 KB` oldest-first eviction, sticky-failure replacement on re-run, `LANE0_OVERFLOW` boundary (`2` vs `3` files, `100` vs `101` lines, doc-only `{.md, .txt, .rst}` vs `.py`/`.yml`), `RECEIPT_STALE` on dirty edit, `HEAD^{tree}` equivalence after clean `git commit`, `RECEIPT_PROXY_ONLY` (`check-gate`, `true`, `echo`, `python3 -c`), and backward-compatible bare `check-gate`.

### Phase 2: Canonical Reference, Phase Skills & Slash Commands

3. **`skills/allrounder-workflow/references/verification-gate.md` (Create):**
   *   Single source of truth for the 5-step `IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM` gate, Claim-to-Evidence matrix, `principle-prove-it-works` direct-verification rules, Red Flags, Anti-Rationalization table, and `prove-run` + `check-gate --lane <N>` usage.
4. **`skills/allrounder-p5-execute/SKILL.md`, `allrounder-p6-verify/SKILL.md`, `allrounder-p7-review/SKILL.md`, `allrounder-p8-security/SKILL.md`, `allrounder-p9-release/SKILL.md` (Modify):**
   *   Add 2–5 line phase-specific gates linking `../allrounder-workflow/references/verification-gate.md` (fixing `P6`'s stale `skills/` link to `../allrounder-workflow/references/03-target-profiles.md`, removing any `bounded-exec.sh` reference, preserving `allowed-tools` and `Next ->`).
5. **`skills/allrounder-workflow/commands/allrounder-{p5,p6,p7,p8,p9,prove-it,show-me-your-work}.{md,toml}` (Modify):**
   *   Update `.md` instructions and `.toml` `prompt` fields in lockstep to link `../references/verification-gate.md`, route verification through `prove-run`, enforce `--lane <N>` in `P8`/`P9`, and preserve `Next ->`.

### Phase 3: Upstream Mirrors, Ledger, Evals & Distribution

6. **`skills/allrounder-workflow/upstream-sources.json` & `workflows/allrounder/upstream-sources.json` (Modify):**
   *   Update `obra/superpowers` and `plugins/pstack` `adopted` mappings identically in both mirrored files to avoid `mirror drift`.
7. **`verify/ledger.tsv` (Modify):**
   *   Anchor canonical `skills/allrounder-workflow/bin/allrounder.py` (replacing or alongside `workflows/allrounder/bin/allrounder.py` wrapper) and run `verify-ledger --sync`.
8. **`skills/allrounder-workflow/evals/run_evals.py` (Modify):**
   *   Verify `verification-gate.md` intra-`skills/` links, `Next ->` narration, and `prove-run` + `check-gate --lane` behavior on an isolated temp repo.
9. **`skills/release-manifest.json` (Modify via `--build-manifest`) & `scripts/export_plugin_repo.py` (Verify):**
   *   Regenerate `skills/release-manifest.json` (`install-allrounder.py --build-manifest`) and run `scripts/export_plugin_repo.py` to verify standalone export.

### Verification Plan

*   **Unit & Integration Tests:** `python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py' -v`
*   **Workspace & Link Audit:** `./scripts/check-workspace.sh` (`stub-audit.py --all --check-links`, syntax/AST checks, zero stubs)
*   **Eval Suite:** `python3 skills/allrounder-workflow/evals/run_evals.py`
*   **Gate & Ledger:** `python3 skills/allrounder-workflow/bin/allrounder.py prove-run --root . --lane 2 -- python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py'` followed by `python3 skills/allrounder-workflow/bin/allrounder.py check-gate --root . --lane 2 --strict-ledger` and `python3 skills/allrounder-workflow/bin/allrounder.py verify-ledger --root . --ledger verify/ledger.tsv`
*   **Standalone Export Check:** Run `unittest`, `check-gate --root .`, and `evals/run_evals.py` inside the `scripts/export_plugin_repo.py` output directory.

--------------------------------------------------------------------------------

*Drafted with EGM*

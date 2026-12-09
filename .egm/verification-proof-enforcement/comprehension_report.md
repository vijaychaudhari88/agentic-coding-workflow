# Stage 6: Comprehension Test Report

**Target Document:** `.egm/verification-proof-enforcement/verification-proof-enforcement.md` (`FeatureRange: 1..182`, `DetailedRange: 183..264`)  
**Reviewer:** `comprehension` (`82b09005-9c73-440f-b683-a1f41b1539b1`)

---

### What this proposes
This design introduces a 5-step verification protocol (`IDENTIFY -> RUN -> READ -> VERIFY -> CLAIM`) and anti-proxy rules into a single canonical reference (`skills/allrounder-workflow/references/verification-gate.md`), linked from phase prompts (`P5`–`P9`) and standalone commands (`/allrounder-prove-it`, `/allrounder-show-me-your-work`). To enforce claims deterministically, it adds `allrounder.py prove-run`, which runs verification commands directly (`shell=False`), scrubs secrets, saves redacted logs to `$TMPDIR`, and writes a capped (`<= 4 KB`, max 20 checks) `proof-receipt.json` bound to a composite workspace fingerprint (`head_sha` + working-tree/file digest). It also extends `allrounder.py check-gate` to require fresh, passing, non-proxy receipts when `--lane <0..3>` or `--require-receipt` is passed, while keeping bare `check-gate --root .` backward-compatible for stateless CI and plugin-export checks.

### How the existing system works, per this document
Per this document, Allrounder currently embeds short verification reminders (`Verification Iron Law`, `prove-it`, `show-me-your-work`) across phase skills and `.md`/`.toml` slash commands, and provides a static file/syntax/hygiene gate (`allrounder.py check-gate`), a 5-column committed file-invariant ledger (`verify/ledger.tsv`), and `CONTEXT_LEDGER.md`. Currently, `check-gate --root .` runs static hygiene, syntax, stub, secret, manifest, and optional ledger checks without verifying whether runtime tests executed after the last edit or whether proxy checks were substituted. Existing CI workflows, `scripts/export_plugin_repo.py`, setup wizards, and unit tests invoke `check-gate --root .` without `--lane` or prior runtime test execution, and distribution relies on `install-allrounder.py`, `skills/release-manifest.json`, and `export_plugin_repo.py`.

---

### Findings

1. **Severity**: Major
   **Affected Scope**: Core workflow taxonomy — `P5`–`P9`, `Lane 0`–`Lane 3`, `Profile A–H`, `SPEC.md`, and `Goldfish` (FeatureRange: L11, L17, L19–20, L27–28, L37, L47–63, L82, L92–97; DetailedRange: L204–227)
   **Discrepancy Description & Rationale**: Several foundational project concepts are used throughout both scopes without inline definitions or documentation links:
   - **Phases (`P5`–`P9`)**: Overview and CUJ 1 refer to `P5`, `P6`, `P7`, `P8`, `P9` without explaining the Allrounder phase model or what precedes `P5`; their roles only partially emerge from directory names in Detailed Plan items #3–#7 (L204–227).
   - **Lanes (`Lane 0`–`Lane 3`)**: Lanes `0`, `1`, `2`, and `3` are central to the gate policy, yet the document never defines what distinguishes `Lane 1`, `Lane 2`, and `Lane 3` from one another, who selects the lane, or why `Lane 2/3` specifically implies parallel worktrees (L28) while `check-gate` applies identical validation to `lane in (1, 2, 3)` (L137, L202).
   - **`Profile A–H` / `SPEC.md` / `Goldfish`**: "Profile A–H runtime" (L94), "profile checks" (L17), `SPEC.md` (L37, L82, L95, L216–217), and "fresh-context Goldfish review" / "Goldfish reviewers" (L37, L82, L216) are never defined or linked. A newcomer cannot know what Profiles A–H are, what a Goldfish reviewer is, or where `SPEC.md` comes from.

2. **Severity**: Major
   **Affected Scope**: Target Files #2 & #10 — `skills/allrounder-workflow/bin/allrounder.py` vs `workflows/allrounder/bin/allrounder.py` (DetailedRange: L191, L241–242)
   **Discrepancy Description & Rationale**: Target File #2 (L191) only lists `skills/allrounder-workflow/bin/allrounder.py` for modification, whereas Target File #10 (L241) states that `verify/ledger.tsv` "anchors canonical `skills/allrounder-workflow/bin/allrounder.py` alongside `workflows/allrounder/bin/allrounder.py`". The document never explains why two `allrounder.py` files exist, whether one is a symlink or mirror of the other, or how `workflows/allrounder/bin/allrounder.py` stays updated when `skills/allrounder-workflow/bin/allrounder.py` changes.

3. **Severity**: Major
   **Affected Scope**: Anti-proxy & file-extension rules — `RECEIPT_PROXY_ONLY`, "standalone syntax checks", "non-`script` code files", and `allrounder.py` constants (`CODE_EXTS`, `SCAN_EXTS`, `SKIP_DIRS`, `SECRET_REGEX`) (FeatureRange: L27, L62–63, L78, L100–101, L132, L136–137, L176; DetailedRange: L196–197, L201–202)
   **Discrepancy Description & Rationale**: Section 5 (L137) and Target File #2 (L202) state that `RECEIPT_PROXY_ONLY` rejects receipts containing only `allrounder.py check-gate`, `true`, `echo`, or "standalone syntax checks when non-`script` code files changed". Neither "standalone syntax checks" (e.g., which tools/flags qualify) nor "`script`" vs "non-`script` code files" is defined anywhere. Similarly, internal constants `CODE_EXTS`, `SCAN_EXTS`, `SKIP_DIRS`, and `SECRET_REGEX` are referenced by identifier without summarizing what extensions/directories/patterns they cover or linking to where they are defined.

4. **Severity**: Major
   **Affected Scope**: `P8` -> `P9` post-commit flow and `HEAD`-bound receipt alignment (FeatureRange: L47–51, L82–88, L96, L127; DetailedRange: L219–227)
   **Discrepancy Description & Rationale**: CUJ 1 (L50–51) and the Architecture diagram (L84–88) depict a linear sequence where `P8 check-gate` returns `GATE PASSED` so `P9` can claim completion. However, §1 (L96), §3 (L127), and Target File #7 (L227) state that committing in `P9` advances `HEAD`, invalidating the `P8` pre-commit fingerprint and requiring a re-run of `prove-run` (and `check-gate --lane <N>` per L96/L227) after "final commit/sync". CUJ 1 omits this second `prove-run` + `check-gate` cycle entirely, and "sync" (L96) is unexplained in this context.

5. **Severity**: Major
   **Affected Scope**: Receipt schema & storage mechanics — `run_id`, `log_path`, and `<= 4 KB` cap (FeatureRange: L104–126, L132; DetailedRange: L197–198)
   **Discrepancy Description & Rationale**: Three implementation details in the receipt design are ambiguous:
   - **Multi-run `run_id` lifecycle**: Top-level `run_id` is singular (L109), while L126 says multiple `prove-run` calls at the same fingerprint append to `checks[]`, and L132 writes logs to `<run_id>.log`. It is unstated whether appending generates a new `run_id` per invocation (overwriting top-level `run_id` while `checks[i].log_path` keeps each run's `<run_id>.log`) or reuses `run_id` (risking log overwrites).
   - **`log_path` representation**: L104 and L132 use `${TMPDIR:-/tmp}`, whereas L121 shows `"log_path": "$TMPDIR/allrounder-proofs/logs/..."`, leaving unclear whether `log_path` records a literal `$TMPDIR` placeholder or an expanded filesystem path.
   - **Size cap fallback**: L126 states it retains the latest 20 checks and truncates `observed_counts` to stay `<= 4 KB`, without specifying what happens if 20 check objects still exceed `4 KB` after truncating `observed_counts`.

6. **Severity**: Major
   **Affected Scope**: Undefined project-specific artifacts, checks, and CLI invocation — `Next ->`, `6-property contract check`, `planted-bug`, `.allrounder/`, `.allrounder-freeze`, `verify-ledger` (FeatureRange: L33, L42, L69, L92–97, L100, L135, L156–158; DetailedRange: L200, L206, L212, L217, L222, L227, L232, L236–237, L242, L247, L259)
   **Discrepancy Description & Rationale**:
   - **`Next ->`**: Referenced 7 times (L92, L206, L212, L217, L222, L227, L247) as something to "preserve" or check in `run_evals.py` (`Next ->` narration), with no explanation of what `Next ->` is or why preserving it matters.
   - **`6-property contract check` and `planted-bug` check**: Referenced in `P5` and `/allrounder-prove-it` (L93, L97, L206, L232) without defining the 6 properties or the planted-bug workflow.
   - **`.allrounder/` and `.allrounder-freeze`**: Section 3 and Open Questions state receipts reside in `<git-dir>/allrounder/` or `$TMPDIR` to keep the workspace clean, yet L100 excludes `.allrounder/` from fingerprinting and Target File #9 (L236–237) adds `.allrounder/` and `.allrounder-freeze` to ignore files "if any fallback runtime state sits inside `.allrounder/`". Neither `.allrounder/`'s fallback conditions nor `.allrounder-freeze` is defined anywhere.
   - **`verify-ledger` CLI vs internal function**: L135/L200 refer to `run_verify_ledger()`, whereas L242 writes `run verify-ledger --sync` and L259 writes `verify-ledger --root . --ledger verify/ledger.tsv` without clarifying whether `verify-ledger` is an `allrounder.py` subcommand or a separate binary.

7. **Severity**: Nit
   **Affected Scope**: Auxiliary tooling and conventions — `RTK`, `bounded-exec.sh`, `allowed-tools`, `--check-diff`, `.md`/`.toml` pairs, `upstream-sources.json` / `--upstream-watch`, `install-allrounder.py`, stale `skills/` link (FeatureRange: L68, L91, L94, L169, L178; DetailedRange: L189, L204, L210–212, L229, L239–242, L252)
   **Discrepancy Description & Rationale**: Several supporting references assume prior familiarity with the repo: `RTK` (L91, L189, L212) is an unexplained acronym; `bounded-exec.sh` (L94, L212) lacks its `scripts/` path and description; `allowed-tools: read_file run_command` (L210–211) is cited without explaining the frontmatter constraint; `--check-diff` (L68, L199) is unexplained; dual `.md`/`.toml` command pairs are mentioned without noting why both formats exist; `upstream-sources.json` and `--upstream-watch` (L239–242) lack context; `install-allrounder.py` (L178) omits its path until L252; and L212 mentions "fixing stale `skills/` relative link" without stating what the existing broken link is.

# Allrounder Workflow Hardening (P1→P9 contract fixes)

* **Author:** Vijay Chaudhari
* **Status:** Draft
* **Date:** 2026-12-10

--------------------------------------------------------------------------------

## Overview

The Allrounder 9-phase workflow completed a full end-to-end run (Recall app: P1→P9, 103 tests, release-ready) but produced **74 recorded friction items**. Most are structural, not incidental: the phase contract leaves state ownership, evidence format, severity policy, receipt lifecycle, and tool availability undefined. This design defines those contracts once, in the workflow's own skills and CLI, so every phase behaves the same way and every gate can actually fail.

This is a hardening pass on the workflow. It does not change the 9-phase structure, add phases, or change what a workflow user builds.

## The Problem

A full Lane-2 run exposed recurring defects across all nine phases:

- **Ledger drift (9/9 phases):** every phase skill assumes some other actor updates `CONTEXT_LEDGER.md`; it stayed template state for eight phases, and `--strict-ledger` still passed it.
- **Receipt lifecycle (5 phases):** writing phase artifacts invalidates the receipt that proves the work; `RECEIPT_STALE` recurs, P6 has no receipt path, and staleness never names the changed files.
- **Missing artifact/evidence contracts (5 phases):** no phase artifact format, no red-evidence minimum, no round state, no brief convention.
- **No severity or accepted-risk policy (3 phases):** reviewers have no shared scale or way to accept a risk.
- **Non-falsifiable gates:** `doctor` always exits 0; ignore checks test existence only; `--check-diff` is a no-op without a committed baseline; `--strict-ledger` accepts template text; the gate does not scan for stubs.
- **Unshipped tool mandates (3 phases):** skills require `check-freeze`, `egm-*`, `staged-secret-scan`, `skill_scanner`, `floor-guard`, and `qmd` even when absent or pointless.
- **Interactive steps in a non-interactive harness (2 phases):** `/clear` is mandated where it is a no-op; interrogation blocks a subagent run.
- **Worktree assumption without a single-writer path (2 phases):** the worktree gate cannot pass for a sequential writer.
- **Host limits unmodeled (P6):** real browser input, viewport control and screenshots are not always available; ACs can be marked PASS from a fallback oracle.
- **Naming drift:** stale A–H profile naming, examples without `--targets`, `scripts`/`script` mismatch.
- **Scaffolded `.ignore` hides the lockfile**, weakening supply-chain review.

## Goals

- **G1:** Exactly one ledger owner, stated in one place, enforced by a check that fails on template state.
- **G2:** Every gate is falsifiable: a bad input produces a non-zero exit with a specific error.
- **G3:** Phase agents use only tools that exist in the run, and never block waiting for input.
- **G4:** One artifact schema with severity and round state, validated by the CLI.
- **G5:** Receipts stay valid across phase-artifact writes and name what made them stale.
- **G6:** A real-target AC cannot be marked PASS from a fallback oracle; host limits are recorded.
- **G7:** Profiles, examples and ids are consistent across all skills.

## Non-Goals

- Changing the 9-phase structure, phase names, or lane model.
- Rewriting the workflow prose or the 40-repo provenance matrix.
- Adding network features, a GUI, telemetry, or cloud sync.
- Fixing app-level findings from the Recall run (those belong to the app, not the workflow).
- Reworking the EGM, Ponytail or Chisle integrations.

## Open Questions (Resolved for CM-2)

* **Q1:** `--strict-ledger` rejects template-state ledgers by default; `--legacy-ledger` downgrades to warning for one release. **Decision: fail-by-default with escape flag.**
* **Q2:** Artifact validator is a **mode of `check-gate`** (`check-gate --artifact`), not a separate subcommand. Reuses shared logic, single entry point.
* **Q3:** `workflow-run/` is the **mandated artifact directory** for target projects. It is added to `.gitignore` (local-only artifacts); receipt excludes it by default. Phase skills write to `workflow-run/P<N>-<phase>.md`.

## Critical User Journeys (CUJs)

### CUJ 1: Lane-2 run with subagent phases

* **Given:** a target project initialized with the plugin and a task classified Lane 2.
* **When:** an orchestrator runs P1→P9, one phase agent at a time.
* **Then:** each phase writes a schema-valid `workflow-run/P<N>-*.md` with findings and a ledger delta; the orchestrator applies the delta; `check-gate --lane 2 --strict-ledger` passes only with real ledger state; the receipt stays valid after artifacts are written.

### CUJ 2: Non-interactive phase

* **Given:** a phase agent running as a subagent with no TTY.
* **When:** it hits a decision point (grilling, approval, review round).
* **Then:** it never calls an interactive prompt; it emits `DECISIONS NEEDED` with the options and stops, and the orchestrator answers in the next invocation.

### CUJ 3: Host-limited browser verification

* **Given:** a browser oracle where real input, viewport control or screenshots are unavailable.
* **When:** P6 verifies UI ACs.
* **Then:** it records the capability probe result, uses dispatched DOM events only as a documented fallback, marks affected ACs PARTIAL, and never reports PASS from the fallback.

## Technical Plan (Architecture)

Fix by contract, not by phase-local patch. Four contracts are owned by the workflow core and referenced by every phase skill.

```text
                 skills/allrounder-workflow/SKILL.md
                 (single source of truth for contracts)
                                |
   +----------------------------+-----------------------------+
   |                |                 |             |          |
   v                v                 v             v          v
 Ledger contract  Artifact schema  Severity &   Capability  Non-interactive
 (owner: orch.)   (validator)      risk policy  probe       contract
   |                |                 |             |          |
   v                v                 v             v          v
 allrounder.py    check-artifact    findings     doctor --json  DECISIONS NEEDED
 verify-ledger    (new subcmd)      enum +        P1-capabilities  (no blocking)
 check-gate                        accepted-risk   matrix
   |
   +--> receipt lifecycle: prove-run excludes workflow-run/**, reports stale paths
```

### T1 · Ledger ownership (9 phases)

- **Decision:** the **orchestrator** owns `CONTEXT_LEDGER.md`. Phase agents emit a `Ledger delta` block in their artifact (modified files, active modules, errors, pending tasks) and never edit the ledger themselves.
- `skills/allrounder-workflow/SKILL.md` states the rule once; each P1–P9 skill references it instead of implying its own update.
- **Apply point defined:** The orchestrator applies the delta and writes `CONTEXT_LEDGER.md` **after** the phase artifact is written and **before** the next phase starts. Strict ledger checks (`check-gate --strict-ledger`) run only after apply.
- **Template detection moved to `check-gate`:** `check-gate --strict-ledger` validates: (a) no unfilled `<...>` placeholders in required sections, (b) `Modified Files` not empty unless phase legitimately has no changes (explicit `None` marker allowed), (c) each completed phase artifact is referenced in the ledger (structured table: `phase | artifact_path | status`).
- **Reconcile mode:** `verify-ledger --from-artifacts` reads all `workflow-run/P<N>-*.md` artifacts, reconstructs the expected ledger, and diffs against `CONTEXT_LEDGER.md` (for crash recovery).
- **Idempotent deltas:** Phase artifacts include a `Ledger delta` with explicit `phase` field; applying the same delta twice is a no-op.
- `--strict-ledger` fails on template state; `--legacy-ledger` downgrades to a warning for one release.

### T2 · Receipt lifecycle (5 phases) — CM-8 addressed

- **Shared fingerprint with excludes:** `prove-run` and `check-gate` both call the shared `_compute_workspace_fingerprint(root, excludes)` function. The exclude set is threaded through this single function for both git and `os.walk` paths.
- `prove-run` defaults to excluding `workflow-run/**` (repeatable `--exclude <glob>`, `--no-default-excludes` to opt out) so writing an artifact cannot invalidate the receipt. **`--exclude` restricted to artifact root** (must be a subpath of the repo root).
- **Receipt schema v2:** The receipt persists the exclude set used (`excludes: ["workflow-run/**", ...]`) under `schema_version: "2.0.0"`. v1 receipts without excludes are read with an implicit empty set.
- `RECEIPT_STALE` prints the changed paths that invalidated it (requires receipt schema v2 with a bounded changed-path manifest; v1 degrades to the generic message).
- **Artifact hashes bound separately:** Receipt includes `artifact_hashes: { "workflow-run/P3-spec.md": "sha256:..." }` so artifact tampering is detectable independent of workspace fingerprint.
- P6 gets a defined receipt path: the oracle commands are recorded with `prove-run` after browser checks, and the artifact is written after the receipt.
- **Cross-worktree aggregation:** If a phase uses a worktree, `prove-run` runs in each worktree with its own excludes; receipts are merged by the orchestrator before the next phase.
- `--check-diff` keeps the existing unborn-HEAD fallback (`--cached` + worktree diff) and adds an optional `--baseline` (ref/patch/dir) as an explicit override; fail-fast is not the default.

### T3 · Artifact schema, severity and round state (5 phases) — CM-9, CM-11, CM-12 addressed

- New `skills/allrounder-workflow/templates/PHASE-ARTIFACT.template.md`:

```markdown
# P<N> · <Phase name>
- Status: PASS | CONDITIONAL | FAIL | BLOCKED
- Round: <n>/<max>  (max = 5 per existing fix-loop cap)
## Exit criteria
| # | Criterion | Result | Oracle | Evidence |
|---|-----------|--------|--------|----------|
(Result ∈ PASS | FAIL | N/A; Oracle ∈ real | dom-fallback | static | n/a)
## Evidence
## Findings
| ID | Severity | File:line | Issue | Disposition | Fix |
|---|----------|-----------|-------|-------------|-----|
(Severity ∈ blocker | major | minor | info; Disposition ∈ fixed | deferred | accepted-risk)
## Accepted risks
| ID | Rationale | Approver | Expiry |
## Ledger delta
## Next-phase inputs
```

- **Case sensitivity:** Enum values are lower-case in JSON (`real`, `dom-fallback`, `static`, `n/a`), Title Case in Markdown tables (`PASS`, `FAIL`, `N/A`). Validator normalizes.
- **Cross-field rules (CM-12):**
  - `PASS` requires: all criteria `Result` ∈ {`PASS`, `N/A`} AND no open `blocker`/`major` findings AND no `PARTIAL` criteria unless an `Accepted risks` entry exists with `Approver`, `Rationale`, `Expiry` (CM-9, CM-11).
  - `BLOCKED` requires: a blocked criterion OR a `DECISIONS NEEDED` section (T6).
  - `fixed` finding → must name a `File:line` that exists.
- **Accepted-risk policy (CM-11):** `accepted-risk` entries require `Approver` (name/id), `Rationale` (string), `Expiry` (ISO date or `never`). Vocabulary: `blocker` > `major` > `minor` > `info`. Reuses 5-round fix-loop cap (`Round` field).
- **PARTIAL gate policy (CM-9):** Any criterion with `Oracle != real` → `Result` MUST be `PARTIAL` (never `PASS`). `PARTIAL` blocks release unless covered by an `Accepted risks` entry.
- New `allrounder.py check-gate --artifact --root . [--phase P<N>] [--lane N]`: validates required sections, the severity/status enums, cross-field rules above, and that every `fixed` finding names a file; fails with `ARTIFACT_INVALID` / `ARTIFACT_MISSING` when a Lane≥2 phase artifact is missing or invalid. (Not a new subcommand; reuses `check-gate`.)
- `allrounder.py prove-oracle --profile <id> --json`: capability probe emitting `{"oracle": "real|dom-fallback|static|n/a", "details": "..."}`; P6 records per-AC Oracle in the artifact.
- Brief convention: `workflow-run/briefs/P<N>-brief.md`.
- `to-tickets` output contract: `workflow-run/P4-tickets.json` entries `{id, title, acs, depends_on, write_globs}` (AC traceability + serialized DAG).
- P4 records an explicit `Shape decision` section: chosen shape, why, and the ADR path (`docs/adr/ADR-NNN-*.md`).

### T4 · Falsifiable gates

- `doctor` exits 1 when any status is FAIL or MISSING (0 for PASS/WARN; WARN configurable via `--strict`). `doctor --json` stays parseable (CM-6).
- **Ignore-boundary checks assert the right mechanism**: `rg --files --ignore-file .ignore` (positive: deps/build dirs absent; negative: `pnpm-lock.yaml`, `yarn.lock`, `package-lock.json`, `Cargo.lock` present). Fix scaffolded `.ignore` and `.agentignore` (both hide lockfiles currently at `init-project.py:152,153`). Add a direct unit test that generated patterns do not match lockfiles.
- **Stub scan (CM-4):** `check-gate` already scans with `STUB_REGEX` (covers TODO/FIXME/XXX/HACK/NotImplementedError) and `audit:allow` escape. The delta is **diff-scoped new-stub detection**: compare against baseline (HEAD commit, or `--baseline <ref|patch|dir>`), fail on new matches. Reuses existing regex.
- **Baseline semantics (CM-5):** `--check-diff` keeps the existing unborn-HEAD fallback (`--cached` + worktree diff). `--baseline` accepts: a git ref (e.g., `HEAD~1`), a patch file, or a directory tree. If neither baseline nor HEAD exists, error with hint. Test matrix covers: unborn HEAD, normal HEAD, explicit ref, patch file, directory.
- `--strict-ledger` template detection (T1); `--check-diff` baseline requirement (T2).
- P1's undefined "activate token savers" becomes the capability probe (T5).

### T5 · Capability probe instead of unshipped tool mandates

- **Capability registry** in `allrounder.py`: a list of objects `{id, type, check, fallback}` where `type ∈ {command, skill, mcp}`. `run_doctor --json` emits `capabilities: [{id, type, available: bool, path?: string, fallback?: string}]`.
  - `command`: `shutil.which(id)` on PATH
  - `skill`: `WORKFLOW_ROOT.parent / "skills" / id / "SKILL.md"` exists
  - `mcp`: `os.environ.get("MCP_SERVERS", "").split(",")` or config file presence
- P1 runs `allrounder.py doctor --json` and writes `workflow-run/P1-capabilities.md` with `available`, `absent`, `optional` lists derived from the registry.
- Phase skills say "if available, use X; otherwise use the shipped fallback Y or record N/A with a reason". No phase may mandate a tool that is not shipped.
- Registry entries (covers all currently mandated tools, all shipped):
  - `check-freeze` → `{type: "command", id: "check_freeze", fallback: "shipped at skills/allrounder-setup/scripts/hooks/check_freeze.py"}`
  - `egm-*` → `{type: "skill", id: "egm-*", fallback: "optional external skills"}`
  - `staged-secret-scan` → `{type: "command", id: "check-gate", fallback: "built-in secret scan (allrounder.py:739)"}`
  - `skill_scanner` → `{type: "command", id: "check-gate", fallback: "built-in SKILL.md frontmatter check (allrounder.py:753-773)"}`
  - `floor-guard` → `{type: "command", id: "check-gate", fallback: "built-in"}`
  - `qmd` → `{type: "command", id: "qmd", fallback: "optional (skip when P2 found zero hits)"}`
  - `prove-run` → `{type: "command", id: "allrounder.py", fallback: "built-in"}`
  - `verify-ledger` → `{type: "command", id: "allrounder.py", fallback: "built-in"}`
  - `check-gate` → `{type: "command", id: "allrounder.py", fallback: "built-in"}`
- `stub-audit.py` is **not shipped** (only `md_section.py` ships from that area per release-manifest.json) — remove it from the mapping.

### T6 · Non-interactive contract

- **Machine-readable `DECISIONS NEEDED` block** emitted to stdout and written to `workflow-run/P<N>-state.json` when a phase stops for input in non-interactive mode:
  ```json
  {
    "phase": "P3",
    "status": "BLOCKED",
    "exit_code": 3,
    "decisions_needed": [
      {"id": "P3-Q1", "question": "Which profile?", "options": ["web", "backend"], "impact": "changes oracle", "recommendation": "web"}
    ],
    "last_good_state": {"completed_criteria": [1,2], "artifacts_written": ["workflow-run/P3-SPEC.md"]}
  }
  ```
- Phase skills check `sys.stdin.isatty()` and `os.environ.get("CI")` — if non-interactive, emit the block, write state, exit 3.
- Orchestrator or next invocation reads `P<N>-state.json`, applies answers (via CLI args or env), and continues from `last_good_state`.
- `/clear` reworded: "reset context if the harness has a reset mechanism; fresh-subagent execution already satisfies this".
- P3 records delegated approval explicitly: `Approved by: delegated (orchestrator)` when the user has delegated; delegation recorded in ledger before P3 may use it.
- P7 `interrogate` gets a non-interactive path (emits `DECISIONS NEEDED` for redline items instead of prompting).

### T7 · Host-limited browser oracle (P6)

- P6 begins with a capability probe: real input, viewport control, screenshot, console/network logs.
- Fallback: dispatched DOM events, documented; affected ACs are marked PARTIAL, never PASS.
- Static UI redline fallback in P7: computed contrast from tokens, marked PARTIAL.
- Remove the permanent `.spec` test that needs Playwright, or make it opt-in.
- Network counter comes from one source (the browser network log) to avoid disagreement.
- Layer-3 mutation runs against a copy/worktree, not the live source.

### Contract Delivery to Subagents (CM-10)

- **CLI is normative:** The `allrounder.py` commands (`doctor`, `check-gate`, `prove-run`, `verify-ledger`, `prove-oracle`) are the authoritative contract. Phase skills reference them via `run_command` tool calls.
- **Required-reading ref:** Each phase skill's SKILL.md has a `## Contracts` section linking to the canonical definitions in `skills/allrounder-workflow/SKILL.md` (one paragraph per contract).
- **Duplicated essentials:** Orchestrator brief (`SUBAGENT_BRIEF.md` passed to subagent) includes the critical enums, artifact path, ledger delta format, and exit codes — so subagents don't need to parse SKILL.md.
- **Doc/validator sync test:** `test_contract_sync.py` asserts that the enums in `PHASE-ARTIFACT.template.md` match the validator's expected values (run in CI).

### T8 · Naming and examples — CM-15 addressed

- Replace A–H naming with the real profile ids (`web, android, macos, desktop, backend, script, ai, game, custom`).
- **Scope of rename:** Only profile ids/labels in docs, CLI help, and skill metadata. Real `scripts/` directories in target projects are NOT renamed — they are project source, not workflow naming.
- **Acceptance test:** `rg "profile.*[A-H]" skills/ --type md` returns 0 matches outside the single A–H mapping table (if retained for history).
- Add `--targets` to the P2 example.
- Normalize `scripts` → `script` in workflow docs and code paths only (profile id, not project directories).
- P4 greenfield: "clean baseline tests" becomes N/A with a reason; the worktree gate gets an explicit single-writer path.

### T9 · Scaffolded `.ignore` and lockfile

- **Fix all three ignore files**: `.gitignore`, `.ignore`, and `.agentignore` (at `init-project.py:148-153`) must not hide lockfiles (`pnpm-lock.yaml`, `yarn.lock`, `package-lock.json`, `Cargo.lock`, `pnpm-lock.yaml`). Only dependency and build output dirs (`node_modules/`, `.venv/`, `__pycache__/`, `dist/`, `build/`) are hidden.
- Assert with `rg --files --ignore-file .ignore` (positive: deps/build dirs absent; negative: lockfiles present). Add unit test for pattern matching.

### Artifact Directory Policy (CM-13)

- **Decision:** `workflow-run/` is **mandated and ignored** (added to `.gitignore` by `init-project.py`). Artifacts are local-only; receipt excludes it by default. Retention: kept until next full run (orchestrator cleans `workflow-run/` at P1 start).
- **Receipt interaction:** Since `workflow-run/` is excluded from fingerprint, artifact writes never invalidate receipts. `verify-ledger --from-artifacts` reads from the local `workflow-run/` without git involvement.
- **Scaffold update:** `.gitignore` template gains `workflow-run/`.

### Breaking Changes Classification (CM-14)

| Change | Breaking? | Escape Flag / Migration |
|--------|-----------|------------------------|
| `--strict-ledger` fail on template | Yes (was warn) | `--legacy-ledger` (one release) |
| `doctor` exit 1 on FAIL/MISSING | Yes (was 0) | `--legacy-doctor` keeps 0 (one release) |
| Receipt schema v2 (excludes, artifact hashes) | Yes (v1 readers) | `--legacy-receipt` reads v1 with implicit empty excludes |
| `--check-diff` requires baseline | Yes (was no-op) | `--legacy-check-diff` allows unborn HEAD without baseline |
| Artifact validator (`check-gate --artifact`) | No (new mode) | N/A — additive |
| Capability probe / `P1-capabilities.md` | No (new output) | N/A — additive |
| Non-interactive `DECISIONS NEEDED` | No (new behavior) | N/A — only activates in non-TTY |
| Profile id A–H → real names | Yes (docs/examples) | Mapping table in SKILL.md; `--targets` uses real ids |
| `.ignore` no longer hides lockfiles | Yes (new scaffolds) | Re-run `init-project.py` on existing projects |

## Alternatives Considered

### Alternative A: Fix each phase skill locally, no shared contracts

* **Pros:** smallest individual diffs; each phase can be fixed independently.
* **Cons:** the same three contracts (ledger, artifact, severity) would be re-invented nine times and drift immediately; the run already proved the drift.
* **Reason for Rejection:** rejected; the defects are cross-cutting and need one owner.

### Alternative B: Rewrite the workflow as a single orchestrator script

* **Pros:** one place for state, receipts and validation; less prose.
* **Cons:** large rewrite, loses the progressive phase skills and harness portability, high regression risk against a workflow that just completed a full run.
* **Reason for Rejection:** rejected; hardening the existing contracts is cheaper and testable.

### Alternative C: Leave the workflow as is and document the friction

* **Pros:** zero risk.
* **Cons:** the same 74 items recur on the next run; gates that cannot fail are worse than no gates.
* **Reason for Rejection:** rejected; the user asked for the issues to be fixed.

--------------------------------------------------------------------------------

## Non-Functional Requirements

- **Security:** no new network surface; the artifact validator reads local files only; no secrets in artifacts.
- **Performance & Token Economy:** the capability probe is one `doctor --json` call; artifact validation is bounded file reads; no phase gains a mandatory long-running step.
- **Rollout & Rollback:** all changes are additive contracts with a `--legacy-*` escape for one release; the workflow stays runnable from the current manifest; rollback is `git revert`.

## Risks & Mitigations (CM-1)

| ID | Risk | Likelihood | Impact | Mitigation |
|----|------|------------|--------|------------|
| R1 | Phase skills don't emit Ledger delta blocks (T1) | Medium | High | Add validation in `check-gate --artifact`; fail CI if missing; provide emit-helper in SKILL.md |
| R2 | Artifact schema drift between template and CLI validator (T3) | Medium | High | Single-source generator: `PHASE-ARTIFACT.template.md` is normative; validator loads it at runtime |
| R3 | Capability probe false negatives on Windows/macOS PATH | Low | Medium | Probe uses `shutil.which` (cross-platform); tests run in container; document known gaps |
| R4 | Non-interactive state file (`P<N>-state.json`) race on parallel runs | Low | Medium | Phase-dir isolation (`workflow-run/P<N>/`); orchestrator serializes phases |
| R5 | Receipt v2 breaks v1 consumers during one-release transition | Low | High | `--legacy-receipt` reads v1 with implicit empty excludes; both schemas accepted |
| R6 | `workflow-run/` committed vs ignored policy (CM-13) changes receipt behavior | Medium | Medium | Decide now: `workflow-run/` is **ignored** (`.gitignore`); receipt excludes it by default; artifacts are local-only |

--------------------------------------------------------------------------------

### Additional Resources

* `P9-release.md` (test project `workflow-run/`), sections 6.1–6.4.
* `ALLROUNDER_FIX_REPORT.md` (previous two fix rounds).
* `skills/allrounder-workflow/SKILL.md`, `skills/allrounder-p1-substrate/SKILL.md` … `p9-release/SKILL.md`.

### Future Improvements

* **The idea:** move the contracts into a machine-readable `workflow.yaml` that the CLI and skills both render from.
* **The idea:** add an eval suite covering each lane with the new artifact schema.

--------------------------------------------------------------------------------

## Traceability Appendix (CM-3)

### Friction Item → Technical Fix (T1–T9) Mapping

The 74 friction items from the Recall run (P1→P9, Lane 2) cluster into these root causes:

| Friction Cluster | Count | Root Cause | Fix (T#) |
|------------------|-------|------------|----------|
| Ledger never updated / template state | 9 | No owner, no apply point | T1 |
| Receipt stale after artifact write | 5 | Excludes not shared, no schema v2 | T2 |
| Phase artifact format inconsistent | 5 | No schema, no validator | T3 |
| Gate passes on bad input | 5 | doctor=0, ignore=exist, stub=none | T4 |
| Tool mandated but not shipped | 3 | No capability probe | T5 |
| Interactive prompt in subagent | 2 | No non-interactive contract | T6 |
| Worktree gate no single-writer | 2 | No explicit path | T8 |
| Host limits unmodeled in P6 | 2 | No oracle column, no probe | T7 |
| A–H naming, scripts/script mismatch | 3 | Stale docs | T8 |
| Lockfiles hidden by .ignore | 2 | Scaffold template wrong | T9 |
| No severity/risk vocabulary | 2 | No shared enum | T3 |

### Goal → Tasks → CUJ → Verification Table

| Goal | Tasks | CUJ | Verification |
|------|-------|-----|--------------|
| G1: One ledger owner | T1 (apply point, template detection, reconcile, idempotent deltas) | CUJ 1 | `--strict-ledger` fails on template; `--from-artifacts` reconstructs |
| G2: Falsifiable gates | T4 (doctor non-zero, ignore boundary, stub scan, strict-ledger, check-diff) | CUJ 1 | Broken project → exit 1; lockfiles visible; new stubs fail |
| G3: Tools exist, no blocking | T5 (capability registry, doctor emits matrix), T6 (DECISIONS NEEDED) | CUJ 1, 2 | P1-capabilities.md lists available/absent; subagent emits BLOCKED |
| G4: One artifact schema | T3 (template, validator, severity/risk enums, accepted risks) | CUJ 1 | `check-gate --artifact` accepts 9 fixtures, rejects malformed |
| G5: Receipt stays valid | T2 (shared fingerprint, excludes in v2, stale paths, P6 path) | CUJ 1 | Write artifact → receipt valid; RECEIPT_STALE names paths |
| G6: Real oracle only for PASS | T7 (capability probe, PARTIAL rule, per-AC oracle) | CUJ 3 | Fallback → PARTIAL; real → PASS; probe recorded in artifact |
| G7: Consistent naming | T8 (profile ids, --targets, script normalization) | CUJ 1 | grep A–H = 0 outside mapping table |

**Sources:** 74 friction items from Recall run (P9-release.md sections 6.1–6.4); 103 tests from Recall test suite (tsc 0, build OK, vitest all pass).

## Detailed Implementation Plan

### Target Files to Create/Modify

#### 1. `skills/allrounder-workflow/SKILL.md` (Modify)

* **Type / Scope:** Workflow contract.
* **Proposed Changes:** add the four contracts (ledger owner, artifact schema, severity/risk policy, capability probe, non-interactive rule) with one canonical paragraph each; reword `/clear`; replace A–H naming.

#### 2. `skills/allrounder-workflow/bin/allrounder.py` (Modify)

* **Type / Scope:** CLI implementation.
* **Proposed Changes:** `doctor` non-zero on FAIL; ignore-boundary assertion; stub scan in `check_gate`; strict-ledger template detection + artifact cross-check; `--legacy-ledger`; `check-artifact` subcommand; `prove-run --exclude` with `workflow-run/**` default; stale-path reporting; `--check-diff` baseline error; profile id normalization; size-capped streaming hash stays.

#### 3. `skills/allrounder-workflow/templates/PHASE-ARTIFACT.template.md` (Create)

* **Type / Scope:** Artifact contract.
* **Proposed Changes:** the schema in T3, with the severity/status enums and the ledger-delta block.

#### 4. `skills/allrounder-p1-substrate/SKILL.md` … `allrounder-p9-release/SKILL.md` (Modify, 9 files)

* **Type / Scope:** Phase skills.
* **Proposed Changes:** reference the shared contracts; P1 writes the capability matrix; P2/P7 use the non-interactive path; P4 adds the shape decision and tickets contract; P5 defines red-evidence minimum and round state; P6 adds the host probe, receipt path and PARTIAL rule; P7 adds severity/accepted-risk policy; P8 uses the capability matrix and the lockfile-safe `.ignore`; P9 applies the ledger delta and final gate.

#### 5. `skills/allrounder-workflow/commands/allrounder-p1.md, -p2.md, -p4.md, -p6.md, -p7.md, -p8.md, -to-tickets.md` (+ `.toml` twins) (Modify)

* **Type / Scope:** Slash-command docs.
* **Proposed Changes:** mirror the skill changes; keep `.md`/`.toml` twins consistent.

#### 6. `skills/allrounder-setup/scripts/init-project.sh`/`init-project.py` (Modify)

* **Type / Scope:** Project initializer.
* **Proposed Changes:** `.ignore` template no longer hides lockfiles; generated `AGENTS.md` uses the real harness skills path; `CONTEXT_LEDGER.md` template states the orchestrator owns it.

#### 7. `skills/allrounder-workflow/templates/AGENTS.template.md` and `CONTEXT_LEDGER.template.md` (Modify) + `workflows/allrounder/templates/` mirrors

* **Type / Scope:** Templates.
* **Proposed Changes:** ledger ownership line; artifact directory convention; keep both mirror dirs byte-identical.

#### 8. `workflows/allrounder/tests/test_allrounder.py`, `test_init_project.py`, `test_update_system.py` (Modify)

* **Type / Scope:** Unit tests.
* **Proposed Changes:** regression tests for every gate change: doctor FAIL exit, ignore assertion, stub scan, strict-ledger template fail + legacy warn, artifact validator accept/reject, receipt exclusion, stale path list, check-diff unborn baseline, capability probe, lockfile-visible `.ignore`.

#### 9. `docs/README.md` + `docs/07-workflow-hardening.md` (Modify/Create)

* **Type / Scope:** Project documentation.
* **Proposed Changes:** record the contracts and the decisions; register the new doc in the index.

#### 10. `skills/release-manifest.json` (Modify)

* **Type / Scope:** Distribution manifest.
* **Proposed Changes:** rebuilt after all edits (`install-allrounder.py --build-manifest`).

### Verification Plan

* **Compilation/Build:** `python3 -m py_compile` on every changed Python file; `bash -n` on changed shell files.
* **Unit Tests:** `python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py'` (all green, new regressions included).
* **Static Analysis & Linting:** `python3 scripts/stub-audit.py --all --check-links` (repo tool, not shipped); zero stubs/TODO in changed files.
* **Workspace Gate:** `bash scripts/check-workspace.sh` → ALL CHECKS PASSED.
* **Contract Verification:** (a) `doctor` on a deliberately broken project exits 1; (b) `--strict-ledger` on template ledger fails and `--legacy-ledger` warns; (c) `check-artifact` accepts the nine real artifacts from the Recall run and rejects a malformed one; (d) writing a `workflow-run/` artifact does not invalidate a fresh receipt; (e) `--check-diff` on an unborn HEAD errors with a baseline hint; (f) capability probe on this machine lists the real tools.
* **E2E/Integration:** clear the test project, install from the rebuilt pack, init, and run the Lane-0/P1–P3 smoke plus `check-gate --lane 2 --strict-ledger` with a real ledger delta.
* **Reproducible Fixtures (BL-8):** Check in sanitized golden fixtures under `workflows/allrounder/tests/fixtures/` containing the nine real phase artifacts from the Recall run (`P1-substrate.md` through `P9-release.md`) plus one malformed artifact for negative testing. Tests load these fixtures via `pkgutil.get_data` (or `importlib.resources`) to avoid path coupling; CI regenerates fixtures with `make update-fixtures` when the artifact schema evolves.

--------------------------------------------------------------------------------

*Drafted with EGM*

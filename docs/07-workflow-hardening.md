# Workflow Hardening Contracts (T1-T9)

*Hardening design extracted from `.egm/workflow-issue-fixes/design_draft.md` — the Allrounder 9-phase workflow completed a full Lane-2 run (Recall app: P1→P9, 103 tests, release-ready) but produced **74 recorded friction items**. This document defines the four cross-cutting contracts that make every gate falsifiable and every phase agent non-blocking.*

---

## Overview

The Allrounder workflow's 9-phase structure is sound. The defects are structural: the phase contract leaves state ownership, evidence format, severity policy, receipt lifecycle, and tool availability undefined. This hardening pass defines those contracts once in the workflow's own skills and CLI so every phase behaves identically and every gate can actually fail.

**What was hardened (74 friction items from Recall P1→P9):**

| Cluster | Count | Root Cause |
|---------|-------|------------|
| Ledger never updated / template state | 9 | No owner, no apply point |
| Receipt stale after artifact write | 5 | Excludes not shared, no schema v2 |
| Phase artifact format inconsistent | 5 | No schema, no validator |
| Gate passes on bad input | 5 | `doctor`=0, ignore=exist, stub=none |
| Tool mandated but not shipped | 3 | No capability probe |
| Interactive prompt in subagent | 2 | No non-interactive contract |
| Worktree gate no single-writer | 2 | No explicit path |
| Host limits unmodeled in P6 | 2 | No oracle column, no probe |
| A–H naming, `scripts`/`script` mismatch | 3 | Stale docs |
| Lockfiles hidden by `.ignore` | 2 | Scaffold template wrong |
| No severity/risk vocabulary | 2 | No shared enum |

**Goals (G1–G7):**
- **G1:** Exactly one ledger owner, enforced by a check that fails on template state
- **G2:** Every gate is falsifiable — bad input produces non-zero exit with specific error
- **G3:** Phase agents use only tools that exist in the run, never block waiting for input
- **G4:** One artifact schema with severity and round state, validated by CLI
- **G5:** Receipts stay valid across phase-artifact writes and name what made them stale
- **G6:** Real-target AC cannot be marked PASS from a fallback oracle; host limits recorded
- **G7:** Profiles, examples and ids consistent across all skills

---

## Four Cross-Cutting Contracts

All contracts are owned by `skills/allrounder-workflow/SKILL.md` (single source of truth) and implemented in `skills/allrounder-workflow/bin/allrounder.py`.

### 1. Ledger Contract (T1)

**Owner:** Orchestrator (not phase agents).

**Rules:**
- Phase agents emit a `Ledger delta` block in their artifact (`workflow-run/P<N>-*.md`) — modified files, active modules, errors, pending tasks — and **never edit `CONTEXT_LEDGER.md` directly**.
- Orchestrator applies the delta and writes `CONTEXT_LEDGER.md` **after** the phase artifact is written and **before** the next phase starts.
- `check-gate --strict-ledger` validates: (a) no unfilled `<...>` placeholders in required sections, (b) `Modified Files` not empty unless phase legitimately has no changes (explicit `None` marker allowed), (c) each completed phase artifact referenced in ledger (structured table: `phase | artifact_path | status`).
- `verify-ledger --from-artifacts` reconstructs expected ledger from all `workflow-run/P<N>-*.md` artifacts and diffs against `CONTEXT_LEDGER.md` (crash recovery).
- Idempotent deltas: same delta applied twice = no-op (explicit `phase` field in delta).
- `--strict-ledger` fails on template state; `--legacy-ledger` downgrades to warning for one release.

**CLI:**
```bash
allrounder.py check-gate --strict-ledger --lane 2
allrounder.py verify-ledger --from-artifacts
```

### 2. Artifact Schema & Severity/Risk Policy (T3)

**Canonical template:** `skills/allrounder-workflow/templates/PHASE-ARTIFACT.template.md`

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

**Cross-field rules (CM-12):**
- `PASS` requires: all criteria `Result` ∈ {`PASS`, `N/A`} AND no open `blocker`/`major` findings AND no `PARTIAL` criteria unless an `Accepted risks` entry exists with `Approver`, `Rationale`, `Expiry` (CM-9, CM-11).
- `BLOCKED` requires: a blocked criterion OR a `DECISIONS NEEDED` section (T6).
- `fixed` finding → must name a `File:line` that exists.

**Accepted-risk policy (CM-11):**
- Entries require `Approver` (name/id), `Rationale` (string), `Expiry` (ISO date or `never`).
- Vocabulary: `blocker` > `major` > `minor` > `info`.
- Reuses 5-round fix-loop cap (`Round` field).

**PARTIAL gate policy (CM-9):**
- Any criterion with `Oracle != real` → `Result` MUST be `PARTIAL` (never `PASS`).
- `PARTIAL` blocks release unless covered by an `Accepted risks` entry.

**Brief convention:** `workflow-run/briefs/P<N>-brief.md`

**Tickets output (P4):** `workflow-run/P4-tickets.json` entries `{id, title, acs, depends_on, write_globs}` (AC traceability + serialized DAG)

**Shape decision (P4):** Explicit `Shape decision` section: chosen shape, why, and ADR path (`docs/adr/ADR-NNN-*.md`)

**CLI:**
```bash
allrounder.py check-gate --artifact --root . [--phase P<N>] [--lane N]
# Fails with ARTIFACT_INVALID / ARTIFACT_MISSING on invalid/missing Lane≥2 artifact
```

### 3. Capability Probe (T5)

Replaces unshipped tool mandates with a capability registry.

**Registry in `allrounder.py`:** list of `{id, type, check, fallback}` where `type ∈ {command, skill, mcp}`.
- `command`: `shutil.which(id)` on PATH
- `skill`: `WORKFLOW_ROOT.parent / "skills" / id / "SKILL.md"` exists
- `mcp`: `os.environ.get("MCP_SERVERS", "").split(",")` or config file presence

**Registry entries (all shipped):**

| Tool | Type | ID | Fallback |
|------|------|-----|----------|
| `check-freeze` | command | `check_freeze` | `skills/allrounder-setup/scripts/hooks/check_freeze.py` |
| `egm-*` | skill | `egm-*` | optional external skills |
| `staged-secret-scan` | command | `check-gate` | built-in secret scan (`allrounder.py:739`) |
| `skill_scanner` | command | `check-gate` | built-in SKILL.md frontmatter check (`allrounder.py:753-773`) |
| `floor-guard` | command | `check-gate` | built-in |
| `qmd` | command | `qmd` | optional (skip when P2 found zero hits) |
| `prove-run` | command | `allrounder.py` | built-in |
| `verify-ledger` | command | `allrounder.py` | built-in |
| `check-gate` | command | `allrounder.py` | built-in |

**P1 behavior:** Runs `allrounder.py doctor --json`, writes `workflow-run/P1-capabilities.md` with `available`, `absent`, `optional` lists.

**Phase rule:** "If available, use X; otherwise use shipped fallback Y or record N/A with reason." No phase may mandate a tool that is not shipped.

**CLI:**
```bash
allrounder.py doctor --json  # emits capabilities matrix
allrounder.py prove-oracle --profile <id> --json  # per-AC oracle probe
```

### 4. Non-Interactive Contract (T6)

**Machine-readable `DECISIONS NEEDED` block** emitted to stdout and written to `workflow-run/P<N>-state.json` when a phase stops for input in non-interactive mode:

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

**Rules:**
- Phase skills check `sys.stdin.isatty()` and `os.environ.get("CI")` — if non-interactive, emit block, write state, exit 3.
- Orchestrator or next invocation reads `P<N>-state.json`, applies answers (via CLI args or env), continues from `last_good_state`.
- `/clear` reworded: "reset context if the harness has a reset mechanism; fresh-subagent execution already satisfies this".
- P3 records delegated approval: `Approved by: delegated (orchestrator)` when user has delegated; delegation recorded in ledger before P3 may use it.
- P7 `interrogate` gets non-interactive path (emits `DECISIONS NEEDED` for redline items instead of prompting).

### 5. Receipt Lifecycle (T2)

**Shared fingerprint function:** `_compute_workspace_fingerprint(root, excludes)` — single function for both `prove-run` and `check-gate` (git and `os.walk` paths).

**Defaults:** `prove-run` excludes `workflow-run/**` (repeatable `--exclude <glob>`, `--no-default-excludes` to opt out). `--exclude` restricted to artifact root (must be subpath of repo root).

**Receipt schema v2:** Persists exclude set used (`excludes: ["workflow-run/**", ...]`) under `schema_version: "2.0.0"`. v1 receipts without excludes read with implicit empty set.

**Stale reporting:** `RECEIPT_STALE` prints changed paths that invalidated it (requires receipt schema v2 with bounded changed-path manifest; v1 degrades to generic message).

**Artifact hashes bound separately:** Receipt includes `artifact_hashes: { "workflow-run/P3-spec.md": "sha256:..." }` — artifact tampering detectable independent of workspace fingerprint.

**P6 receipt path:** Oracle commands recorded with `prove-run` after browser checks; artifact written after receipt.

**Cross-worktree aggregation:** If phase uses worktree, `prove-run` runs in each with its own excludes; receipts merged by orchestrator before next phase.

**`--check-diff` baseline:** Keeps unborn-HEAD fallback (`--cached` + worktree diff); adds optional `--baseline` (ref/patch/dir) as explicit override; fail-fast not default.

---

## T1–T9 Task Summary Table

| Task | Title | Status | Breaking? | Escape Flag |
|------|-------|--------|-----------|-------------|
| T1 | Ledger ownership (9 phases) | Design complete | Yes | `--legacy-ledger` (1 release) |
| T2 | Receipt lifecycle (5 phases) | Design complete | Yes (v2) | `--legacy-receipt` (1 release) |
| T3 | Artifact schema, severity, round state (5 phases) | Design complete | No (additive) | N/A |
| T4 | Falsifiable gates | Design complete | Yes (doctor exit) | `--legacy-doctor` (1 release) |
| T5 | Capability probe | Design complete | No (additive) | N/A |
| T6 | Non-interactive contract | Design complete | No (additive) | N/A |
| T7 | Host-limited browser oracle (P6) | Design complete | No (additive) | N/A |
| T8 | Naming and examples | Design complete | Yes (docs/examples) | Mapping table in SKILL.md |
| T9 | Scaffolded `.ignore` and lockfile | Design complete | Yes (new scaffolds) | Re-run `init-project.py` |

---

## Critical User Journeys (CUJs)

### CUJ 1: Lane-2 run with subagent phases
- **Given:** target project initialized with plugin, task classified Lane 2
- **When:** orchestrator runs P1→P9, one phase agent at a time
- **Then:** each phase writes schema-valid `workflow-run/P<N>-*.md` with findings and ledger delta; orchestrator applies delta; `check-gate --lane 2 --strict-ledger` passes only with real ledger state; receipt stays valid after artifacts written

### CUJ 2: Non-interactive phase
- **Given:** phase agent running as subagent with no TTY
- **When:** it hits a decision point (grilling, approval, review round)
- **Then:** it never calls an interactive prompt; emits `DECISIONS NEEDED` with options and stops; orchestrator answers in next invocation

### CUJ 3: Host-limited browser verification
- **Given:** browser oracle where real input, viewport control, or screenshots unavailable
- **When:** P6 verifies UI ACs
- **Then:** records capability probe result, uses dispatched DOM events only as documented fallback, marks affected ACs `PARTIAL`, never reports `PASS` from fallback

---

## Traceability: Contracts → Friction Items

| Contract | Friction Cluster | Count | Items Resolved |
|----------|------------------|-------|----------------|
| Ledger (T1) | Ledger never updated / template state | 9 | All 9 phases now emit deltas; orchestrator applies; strict-ledger fails on template |
| Receipt (T2) | Receipt stale after artifact write | 5 | Shared fingerprint, excludes in v2, stale paths named, P6 path defined |
| Artifact Schema (T3) | Phase artifact format inconsistent | 5 | Single template, validator, severity/risk enums, accepted-risk policy |
| | No severity/risk vocabulary | 2 | `blocker/major/minor/info` + `accepted-risk` with approver/expiry |
| Falsifiable Gates (T4) | Gate passes on bad input | 5 | `doctor` non-zero, ignore boundary asserts, stub scan, strict-ledger, check-diff baseline |
| Capability Probe (T5) | Tool mandated but not shipped | 3 | Registry with fallbacks; P1 capability matrix; phases use shipped tools only |
| Non-Interactive (T6) | Interactive prompt in subagent | 2 | `DECISIONS NEEDED` block, exit 3, state file, orchestrator resumes |
| Host-Limited Oracle (T7) | Host limits unmodeled in P6 | 2 | Capability probe, PARTIAL rule, per-AC oracle recorded |
| Naming (T8) | A–H naming, scripts/script mismatch | 3 | Real profile ids, `--targets` in examples, `script` normalization |
| Ignore/Lockfile (T9) | Lockfiles hidden by `.ignore` | 2 | Three ignore files fixed; lockfiles visible; unit test for pattern matching |

---

## Verification: How to Verify Each Contract Works

| Contract | Verification Command | Expected Result |
|----------|---------------------|-----------------|
| **Ledger** | `allrounder.py check-gate --strict-ledger --lane 2` on template ledger | Exit 1 (fail); with `--legacy-ledger` → exit 0 + warning |
| | `allrounder.py verify-ledger --from-artifacts` | Reconstructs ledger from artifacts, diffs clean |
| **Artifact Schema** | `allrounder.py check-gate --artifact --root . --lane 2` | Accepts 9 real Recall artifacts; rejects malformed fixture |
| **Falsifiable Gates** | `allrounder.py doctor` on broken project | Exit 1 (FAIL/MISSING); `--json` parseable |
| | `rg --files --ignore-file .ignore` in scaffolded project | Lockfiles present; dep/build dirs absent |
| | `allrounder.py check-gate --check-diff` on unborn HEAD | Errors with baseline hint; `--legacy-check-diff` allows |
| | New stub added vs baseline | `check-gate` fails on new `STUB_REGEX` matches |
| **Capability Probe** | `allrounder.py doctor --json` | Emits `capabilities: [{id, type, available, path?, fallback?}]` |
| | `allrounder.py prove-oracle --profile web --json` | Emits `{"oracle": "real\|dom-fallback\|static\|n/a", "details": "..."}` |
| **Receipt Lifecycle** | `allrounder.py prove-run --exclude workflow-run/**` → write artifact → `prove-run` again | Receipt valid (excludes artifact dir); `RECEIPT_STALE` names changed paths |
| | `prove-run` in worktree + main repo | Receipts merged by orchestrator |
| **Non-Interactive** | Run phase skill with `CI=1` and no TTY at decision point | Emits `DECISIONS NEEDED` JSON to stdout + `workflow-run/P<N>-state.json`; exits 3 |
| **Host-Limited Oracle** | P6 on host without real browser input | Capability probe records fallback; ACs marked `PARTIAL`; no `PASS` from fallback |

---

## Contract Delivery to Subagents (CM-10)

- **CLI is normative:** `allrounder.py` commands (`doctor`, `check-gate`, `prove-run`, `verify-ledger`, `prove-oracle`) are the authoritative contract. Phase skills reference them via `run_command` tool calls.
- **Required-reading ref:** Each phase skill's SKILL.md has a `## Contracts` section linking to canonical definitions in `skills/allrounder-workflow/SKILL.md` (one paragraph per contract).
- **Duplicated essentials:** Orchestrator brief (`SUBAGENT_BRIEF.md` passed to subagent) includes critical enums, artifact path, ledger delta format, and exit codes — subagents don't need to parse SKILL.md.
- **Doc/validator sync test:** `test_contract_sync.py` asserts enums in `PHASE-ARTIFACT.template.md` match validator's expected values (run in CI).

---

## References

- **Workflow skill (contracts source):** [`skills/allrounder-workflow/SKILL.md`](../skills/allrounder-workflow/SKILL.md)
- **Core lifecycle & gates:** [`workflows/allrounder/02-core-lifecycle-and-gates.md`](../workflows/allrounder/02-core-lifecycle-and-gates.md)
- **CLI implementation:** [`skills/allrounder-workflow/bin/allrounder.py`](../skills/allrounder-workflow/bin/allrounder.py)
- **Artifact template:** [`skills/allrounder-workflow/templates/PHASE-ARTIFACT.template.md`](../skills/allrounder-workflow/templates/PHASE-ARTIFACT.template.md)
- **Recall run artifacts (source of 74 friction items):** `P9-release.md` sections 6.1–6.4
- **Previous fix rounds:** `ALLROUNDER_FIX_REPORT.md`

---

## Breaking Changes Summary (CM-14)

| Change | Breaking? | Escape Flag / Migration |
|--------|-----------|------------------------|
| `--strict-ledger` fail on template | Yes | `--legacy-ledger` (one release) |
| `doctor` exit 1 on FAIL/MISSING | Yes | `--legacy-doctor` keeps 0 (one release) |
| Receipt schema v2 (excludes, artifact hashes) | Yes | `--legacy-receipt` reads v1 with implicit empty excludes |
| `--check-diff` requires baseline | Yes | `--legacy-check-diff` allows unborn HEAD without baseline |
| Artifact validator (`check-gate --artifact`) | No (new mode) | N/A — additive |
| Capability probe / `P1-capabilities.md` | No (new output) | N/A — additive |
| Non-interactive `DECISIONS NEEDED` | No (new behavior) | N/A — only activates in non-TTY |
| Profile id A–H → real names | Yes (docs/examples) | Mapping table in SKILL.md; `--targets` uses real ids |
| `.ignore` no longer hides lockfiles | Yes (new scaffolds) | Re-run `init-project.py` on existing projects |

---

*Generated from `.egm/workflow-issue-fixes/design_draft.md` — hardening design for CM-2 implementation.*
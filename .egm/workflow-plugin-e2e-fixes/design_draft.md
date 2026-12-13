# Fix the Allrounder workflow plugin blocker and majors

* **Author:** Vijay Chaudhari
* **Status:** Approved (2026-12-13)
* **Date:** 2026-12-13

## Overview

The end-to-end test of the Allrounder workflow plugin found one blocker and four majors that break the installed plugin. This design fixes exactly those five defects in the plugin source, each with a regression test, and leaves the other 19 findings as GitHub issues.

Tickets: [#1](https://github.com/vijaychaudhari88/agentic-coding-workflow/issues/1) (blocker), [#3](https://github.com/vijaychaudhari88/agentic-coding-workflow/issues/3), [#7](https://github.com/vijaychaudhari88/agentic-coding-workflow/issues/7), [#12](https://github.com/vijaychaudhari88/agentic-coding-workflow/issues/12), [#15](https://github.com/vijaychaudhari88/agentic-coding-workflow/issues/15) (majors). Full evidence: `E2E-EVALUATION.md` in the E2E test workspace (also summarized in each linked issue).

## Background

Allrounder is a workflow plugin distributed as a pack of modular skills and commands, installed into an agent harness (OpenCode, Claude Code, Codex, …) under that harness's skills directory, for example `.opencode/skills/`. Its CLI, `allrounder.py`, drives a nine-phase workflow (`P1`–`P9`): each phase runs a checklist and writes one artifact to `workflow-run/P<N>-<slug>.md`, validated by `check-gate`. A **lane** (0–3) is the workflow's rigor level: Lane 0 is a direct fix, Lane 2 is spec-anchored multi-component work, and higher lanes activate more phases.

An **oracle** is the source of a verification result: `real` means the actual target runtime, while `static` (typecheck/build) and `dom-fallback` (DOM assertions without a real browser) are substitutes that do not exercise the target runtime. Today each exit-criterion row has a **Result** (`PASS`, `FAIL`, `N/A`) and the artifact has a **Status** (`PASS`, `CONDITIONAL`, `FAIL`, `BLOCKED`); this design adds `PARTIAL` to Result. A **proof receipt** is a JSON file written by `prove-run` storing the workspace fingerprint (HEAD, tree, and a digest of changed paths) plus recorded command exit codes; `check-gate` rejects it as `RECEIPT_STALE` when the fingerprint no longer matches.

`CONTEXT_LEDGER.md` is the orchestrator-owned state anchor (modified files, invariants, pending tasks, phase registry). `SPEC.md` is the approved scope contract. The **orchestrator** is the main agent that edits both between phases and dispatches phase agents.

## The Problem

1. **#1 blocker:** `allrounder.py` imports `vendor_upstream` from `parents[3]/scripts/`, a path that exists only in the source checkout. Installed under `.opencode/skills/...`, every command crashes with `ModuleNotFoundError`.
2. **#3 major:** `AGENTS.template.md` hardcodes `skills/allrounder-workflow/...` in four contract lines, so scaffolded projects document paths that do not exist in harness installs (`.opencode/skills/...`, `.claude/skills/...`). Both renderers of that template (`run_scaffold` and `init-project.py`) are affected.
3. **#7 major:** `check-gate --artifact` matches `workflow-run/P<N>-*.md`, so auxiliary artifacts such as `P1-capabilities.md` are judged against the phase-artifact schema. `prove-oracle` shares the same ambiguous glob and can update the wrong file.
4. **#12 major:** the gate policy says a non-`real` oracle must record `Result=PARTIAL`, but the parser and enum accept only PASS/FAIL/N/A, and `all_pass_or_na` treats PARTIAL as failure. A fallback-oracle run with no FAIL rows can never be recorded as PASS. The row-recognition guard is a second copy of the enum, so extending the literal alone silently ignores typo rows.
5. **#15 major:** the proof receipt fingerprints `CONTEXT_LEDGER.md` and `SPEC.md`. The orchestrator legitimately edits both between phases, so the receipt goes stale with zero app changes (observed at P7, P8, P9). Excluding paths from the changed-path hash is not enough: raw `git status --porcelain` entries are hashed into `tree_digest` before exclusions apply.

## Goals

* The installed CLI runs from any harness layout where the pack sits under the harness skills directory, with no source checkout present.
* Scaffolded docs reference the real skills location for the active install, without baking a machine-local absolute path into a committed file.
* The artifact gate validates only the canonical phase artifact, in both consumers (`check-gate --artifact` and `prove-oracle`), and the docs that tell agents what to write agree with it.
* A run with no FAIL rows and PARTIAL fallback criteria is recordable as PASS when at least one Accepted risks entry exists (a row in the artifact's `## Accepted risks` table with ID, Rationale, Approver, and Expiry).
* Uncommitted orchestrator edits to `CONTEXT_LEDGER.md` and `SPEC*.md` do not invalidate a proof receipt; a committed docs change still requires a fresh one, and app edits always do.
* Each fix has a regression test in `test_update_system.py`, `test_allrounder.py`, or `test_init_project.py`; all existing tests stay green.

## Non-Goals

* The other 19 tickets (#2, #4–#6, #8–#11, #13–#14, #16–#24): minors, docs, environment limits.
* Re-running the full E2E or exporting/pushing the plugin repo.
* Changing the lane model, the phase count, or the receipt's HEAD binding.

## Risks & Mitigations

* **#15 attestation hole:** excluded files are no longer attested by the receipt. Impact: a ledger/spec edit cannot mask an app change because app paths are still hashed. Mitigation: keep the exclusion list constant and documented; the `dirty` field is documented as "dirty outside the excludes".
* **#15 one-time staleness after upgrade:** old receipts were computed with the raw entry set. Impact: one `RECEIPT_STALE` after upgrading even with no app change. Accepted limit: re-run `prove-run` once; `SKILL.md` gains the full exclude list.
* **#3 env-var trust:** ${ALLROUNDER_SKILLS:?...} is expanded by the user's shell; whatever sets it redirects the documented commands. Accepted risk: it is the user's own environment, and the common project-scope case uses a plain relative path. Non-POSIX consumers are unsupported for the fallback branch (exercised by CUJ 4; noted on #3).
* **#7 producer drift:** docs that name artifacts can disagree with the slug table. Mitigation: a test asserts every documented `workflow-run/P<N>-*` name is canonical or explicitly auxiliary.
* **#12 row detection:** position-based detection could misread a malformed table. Mitigation: a misread column yields an invalid enum value and fails loudly; the non-`real`-never-PASS rule stays on the same row.
* **#1 parity drift:** the inlined helper could diverge from `vendor_upstream._owner_repo_dirname`. Mitigation: a guarded parity test compares both implementations.

## Critical User Journeys (CUJs)

### CUJ 1: Fresh install in a harness project

* **Given:** a project directory with no Allrounder files and the pack installed under `.opencode/skills/`.
* **When:** the user runs `allrounder.py scaffold --dest <project> --target web --lane 2`, then any other command.
* **Then:** the commands run (no import error), and the scaffolded `AGENTS.md` points at `.opencode/skills/...`.

### CUJ 2: Phase verification on a fallback oracle

* **Given:** a web phase artifact with no FAIL rows, every criterion PARTIAL (static/dom-fallback), Status PASS, and one Accepted risks entry.
* **When:** `check-gate --artifact --phase P6` runs.
* **Then:** no error is raised for the enum or the cross-field check.

### CUJ 3: Orchestrator updates state between phases

* **Given:** a valid proof receipt and an edited `CONTEXT_LEDGER.md`/`SPEC.md` (uncommitted).
* **When:** `check-gate --lane 2` runs after an uncommitted ledger/spec edit, then again after an app file edit.
* **Then:** the first run accepts the receipt; the second yields `RECEIPT_STALE`.

### CUJ 4: Pack outside the project (user-scope install)

* **Given:** the pack installed outside the scaffold destination.
* **When:** the project is scaffolded and a documented command is run through a POSIX shell with `ALLROUNDER_SKILLS` set.
* **Then:** `AGENTS.md` contains the `${ALLROUNDER_SKILLS:?...}` text (no absolute path), and the command resolves the CLI; with the variable unset, the shell fails with the documented message.

## Technical Plan (Architecture)

```
allrounder.py
├── local helper: _owner_repo_dirname(repo)      # replaces vendor_upstream import (#1)
├── PHASES[*]["slug"] + _artifact_name(phase)    # one source for canonical names (#7)
├── scaffold + init-project: _skills_root_for() # layout-aware template values (#3)
├── exit-criteria parser: position-based rows   # (#12)
└── RECEIPT_EXCLUDES + filtered porcelain hash   # (#15)
```

Decisions:

* **#1** Inline the one pure helper the runtime needs. `vendor_upstream._owner_repo_dirname` sanitizes characters, so the local copy keeps identical semantics and is parity-tested against the original under a guarded import (test only).
* **#3** A shared helper `_skills_root_for(dest)` uses **resolved** paths and `is_relative_to`: if the pack skills dir is inside `dest`, return its POSIX relative path; `"."` is normalized away (when `dest` equals the skills dir the value is `"."`); otherwise return the literal text `${ALLROUNDER_SKILLS:?set to the installed skills dir}`. The scaffold writes that literal text into `AGENTS.md`; it is expanded by the shell when the documented command runs, and an unset variable makes the shell fail loudly with that message instead of silently using a wrong path. The common project-scope install gets the plain relative path. `run_scaffold` and `init-project.py` both use a `{{SKILLS_ROOT}}` placeholder; `init-project.py` loads `allrounder.py` through importlib for `PROFILES`; extend that loader to expose the module so it imports `_skills_root_for`/`_skills_path` instead of copying them. `_skills_root_for(dest, installed_skills=None)` prefers an explicit `installed_skills` path (init-project's harness target) when it is inside `dest`, then the pack location, then the env-var literal. No absolute path is written into a committed file. Pack-relative references in shipped skill/command docs are documented as relative to the pack root; issue #3 records that this part is narrowed to documentation rather than rewritten paths.
* **#7** Add `slug` to each `PHASES` entry; `_artifact_name(phase)` returns `workflow-run/P<N>-<slug>.md`. `check-gate --artifact` (single and all-phase) and `prove-oracle` consume it. All-phase mode validates existing canonical artifacts only; `ARTIFACT_MISSING` stays single-phase-only. Invalid `--phase` values return `ARTIFACT_INVALID`. Auxiliary artifacts (capabilities, briefs, tickets, state) are explicitly out of schema validation. A doc sweep makes every `workflow-run/P<N>-*` reference match what the consumers actually do: canonical artifacts, an explicit auxiliary allowlist (`P<N>-capabilities.md`, `P<N>-state.json`, `P4-tickets.json`, `briefs/`), or registry-driven reconcile mode.
* **#12** Accepted results per row: `PASS | PARTIAL | FAIL | N/A`. Exit-criteria rows are detected by table position (the table after the `Criterion` header, ending at the next heading or blank line), then the Result column is validated once against the full enum; a row with the wrong column count is an explicit error, not skipped; the row guard is no longer a second enum literal. Keep "non-`real` oracle never PASS". Do not add a "real never PARTIAL" rule. The existing open blocker/major check is unchanged by this design (it currently reads the wrong Findings column; ticket #9 tracks that). The PASS/PARTIAL/FAIL cross-field rules are: (a) `no_fail` is true when no row is `FAIL` (PARTIAL is not FAIL); (b) `has_partial` is true when any row is `PARTIAL`; (c) `Status=PASS` with a `FAIL` row is an error; (d) `Status=PASS` with `PARTIAL` rows requires at least one Accepted risks entry, and the existing `PARTIAL criteria present but no Accepted risks entry (PARTIAL blocks release)` message stays verbatim so `PARTIAL_RELEASE_BLOCKED` still maps. The invalid-Result message is updated to the new enum; the template and `SKILL.md` enum text are updated too.
* **#15** One named constant `RECEIPT_EXCLUDES = ("workflow-run/**", ".git/allrounder/**", "CONTEXT_LEDGER.md", "SPEC.md", "SPEC-*.md")` used by `run_prove_run`, `check_gate`, and the fingerprint default (`SPEC.md` plus `SPEC-*.md` covers the spec, delta, and per-change specs without matching `SPECIAL.md`; `workflow-run/**` is generated phase output and `.git/allrounder/**` holds receipts and locks, so neither is app content). The matcher is defined once (`_receipt_path_excluded`): every path source in git mode (porcelain entries, `git diff --name-only`, `git ls-files`) is normalized relative to `--root` for matching, while file reads keep repo-root-relative paths; the no-git fallback keeps its rg/walk listing but filters every path through the same function. Matching is `fnmatch` after `**` → `*`; note that `*` can cross `/`, so exact-name patterns match only root-level files. Porcelain entries are parsed (status + path; rename/copy pairs check both paths), filtered through the matcher, then hashed; `dirty` is computed from the filtered entries and documented as "dirty outside the excludes". The HEAD binding is untouched: a *committed* docs change still moves HEAD and requires a fresh receipt (deliberate limit).

## Alternatives Considered

* **Patch only the installed copy in the test workspace:** hides the defect and breaks on the next install.
* **Ship `vendor_upstream.py` inside the pack and keep the `parents[3]` path:** still layout-dependent; the root cause is an unnecessary runtime import.
* **Loosen the artifact schema instead of fixing the glob:** weakens the gate.
* **Drop the PARTIAL policy instead of extending the enum:** viable, but loses the real-vs-fallback oracle distinction.
* **Bake an absolute skills path into AGENTS.md:** wrong on teammates' machines, CI, or a reinstall; the env-var placeholder with a relative fast path is portable.
* **Tell users to update the ledger only after the last receipt:** contradicts the ledger contract and loses state on interruption.

## Detailed Implementation Plan

### File boundary

Modify only; no file is created or deleted:

| File | Reason |
|---|---|
| `skills/allrounder-workflow/bin/allrounder.py` | #1, #7, #12, #15 |
| `skills/allrounder-workflow/templates/AGENTS.template.md` | #3 |
| `skills/allrounder-workflow/templates/PHASE-ARTIFACT.template.md` | #7, #12 docs |
| `skills/allrounder-workflow/SKILL.md` | #7, #12, #15 docs |
| `skills/allrounder-setup/scripts/init-project.py` | #3 |
| `workflows/allrounder/tests/test_allrounder.py` | #1, #3, #7, #12, #15 |
| `workflows/allrounder/tests/test_init_project.py` | #3 |
| `workflows/allrounder/tests/test_update_system.py` | #1 parity (reuses its guarded loader) |

`workflows/allrounder/templates/AGENTS.template.md` is a legacy mirror read only when the primary templates dir is missing (stripped layouts); out of scope, and noted as remaining work when #3 closes.

Phasing: five commits in this order, each ending with the full suite green: (1) #1, (2) #7, (3) #12, (4) #15, (5) #3.

### 1. #1: remove the runtime `vendor_upstream` import

* Delete `VENDOR_UPSTREAM_PATH` and `import vendor_upstream` (lines 38–42).
* Add a module-level `_owner_repo_dirname(repo: str) -> str` with the exact semantics of `scripts/vendor_upstream.py:149-152` (`partition("/")`, `f"{owner}__{name or repo}"`, keep a character when `ch.isalnum()` or `ch in "_.-"`, others → `-`).
* Replace `vendor_upstream._owner_repo_dirname(...)` at line 861 (inside `_verify_transpiler_fidelity`) with `_owner_repo_dirname(...)`.
* Tests:
  * `test_allrounder.py`: copy `allrounder.py` + `upstream_watch.py` into `<tmp>/.opencode/skills/allrounder-workflow/bin/`, run `python3 <tmp>/.opencode/skills/allrounder-workflow/bin/allrounder.py --help` with cwd `<tmp>`, assert exit 0.
  * `test_allrounder.py::TestTranspilerFidelityVerification`: one smoke test through the same entry point the class already uses, with the existing minimal vendor-manifest fixture (set its `transpiler_output_hash` first, as `test_gate_pass_when_artifact_matches_manifest` does); assert the output contains no `no matching manifest entry` warning (this reaches line 861).
  * `test_update_system.py`: parity test using its guarded `vendor_upstream_module()`; inputs `"owner/name"`, `"name"`, `"owner/re name!"`, `"é"`, `"owner/naïve"`, `""`; assert the local helper equals `vendor_upstream._owner_repo_dirname` for each.

### 2. #7: canonical artifact names

* `PHASES` entries gain `slug`: `substrate, triage, spec, plan, execute, verify, review, security, release`.
* `_artifact_name(phase: str) -> str`: accepts `"P1".."P9"` case-insensitively and returns `workflow-run/P<N>-<slug>.md`; raises `ValueError` otherwise.
* `_validate_artifact`: single-phase uses `_artifact_name`; invalid phase appends `ARTIFACT_INVALID: unknown phase '<x>' (expected P1..P9)`; missing artifact appends `ARTIFACT_MISSING: expected workflow-run/P1-substrate.md` plus ` (found auxiliary: <comma-separated sorted names>)` only when auxiliary `P<N>-*.md` files exist. All-phase mode iterates the nine canonical names and validates only files that exist.
* `prove-oracle`: resolves via `_artifact_name`; an invalid phase prints `prove-oracle: invalid phase '<x>' (expected P1..P9)` and exits 2.
* Docs: `SKILL.md:94` example `P3-SPEC.md` → `P3-spec.md`; any other non-canonical reference is fixed or marked auxiliary.
* Tests: `P1-capabilities.md` + valid `P1-substrate.md` → no error; only `P1-capabilities.md` → `ARTIFACT_MISSING`; `--phase P10` → `ARTIFACT_INVALID`; all-phase with a subset → no error; a test that extracts every `workflow-run/P\d+-[A-Za-z0-9_.-]+` reference from `SKILL.md` and the templates and asserts each is a canonical slug or in the auxiliary allowlist (`capabilities.md`, `state.json`, `tickets.json`).

### 3. #12: Result enum and cross-field check

* Row detection: after the `Criterion` header, only lines starting with `|` are rows, the `|---|` separator is skipped, and reading stops at a blank line or heading (the enum footnote is not a row); each row must have exactly 5 columns, else append `malformed exit criteria row (expected 5 columns)`.
* Validate each Result once against `PASS | PARTIAL | FAIL | N/A`; keep the non-`real`-no-`PASS` rule. The invalid message becomes `invalid Result '<x>' in exit criteria (must be PASS|PARTIAL|FAIL|N/A)`.
* Rename the local `all_pass_or_na` to `no_fail`: true unless a row is `FAIL`.
* `has_partial`: true exactly when a row is `PARTIAL`; the existing `PARTIAL criteria present but no Accepted risks entry (PARTIAL blocks release)` message stays verbatim.
* Fix the `PARTIAL_RELEASE_BLOCKED` mapping predicate to `"PARTIAL" in err and "release" in err.lower()`: it currently requires uppercase `RELEASE` and never fires (message keeps lowercase `release`).
* Docs: `PHASE-ARTIFACT.template.md` enum line → `(Result ∈ PASS | PARTIAL | FAIL | N/A; Oracle ∈ real | dom-fallback | static | n/a)`; `SKILL.md:70` → `Result ∈ {PASS, PARTIAL, FAIL, N/A}`; `SKILL.md:73` PASS rule → `PASS requires: no criterion Result=FAIL AND no open blocker/major findings AND no PARTIAL criteria unless an Accepted risks entry exists with Approver, Rationale, Expiry.` `SKILL.md:77` is already correct and unchanged.
* Tests: all-PARTIAL + Status PASS + one accepted risk → no error; static + PASS → error; PARTIAL without accepted risk → `PARTIAL_RELEASE_BLOCKED`; invalid `GREEN` → error; a 4-column row → malformed-row error.

### 4. #15: receipt fingerprint

* `RECEIPT_EXCLUDES = ("workflow-run/**", ".git/allrounder/**", ".allrounder-freeze", "CONTEXT_LEDGER.md", "SPEC.md", "SPEC-*.md")` (the existing explicit `.allrounder-freeze` skip is preserved).
* `_receipt_path_excluded(rel_to_root: str) -> bool`: `fnmatch(rel_to_root, pat.replace("**", "*"))` for each pattern.
* Callers normalize: git paths are repo-root-relative, so a path is excluded when **either** its `--root`-relative form **or** its repo-root-relative form matches (a ledger above a subdirectory `--root` still matches). File reads keep repo-root-relative paths.
* Porcelain (`-z`) parsing: entries are `XY path`; for `X in "RC" or Y in "RC"` the next NUL field is the original path. An entry is kept when at least one of its paths is not excluded; its hashed form is `f"{XY} {' '.join(sorted(kept_paths))}"`; `dirty` is true when any entry is kept. `git diff --name-only` and `git ls-files` paths are filtered with the same predicate before hashing/reading.
* No-git fallback: stop passing excludes to rg (`--glob`); take the listing and filter every path through `_receipt_path_excluded`, so no-git and git modes agree.
* `run_prove_run` and `run_check_gate` pass `RECEIPT_EXCLUDES`; `SKILL.md:103` → `Default excludes: workflow-run/**, .git/allrounder/**, .allrounder-freeze, CONTEXT_LEDGER.md, SPEC.md, SPEC-*.md (generated output, receipt storage, lockfile, and orchestrator-owned docs); `dirty` means dirty outside the excludes.`
* Tests (`test_allrounder.py`): ledger+spec edit after prove-run → no `RECEIPT_STALE`; app edit → `RECEIPT_STALE`; staged excluded edit; deletion of an excluded file; rename `CONTEXT_LEDGER.md` → `app.py` keeps the entry (stale) and `app.py` → `CONTEXT_LEDGER.md` keeps it too; `SPECIAL.md` and `docs/SPEC.md` are not excluded; a filename with spaces round-trips; toggling `.allrounder-freeze` does not stale the receipt; `--root sub/` with the ledger at the repo root stays fresh.

### 5. #3: layout-aware scaffold paths

* `AGENTS.template.md` lines 22–25: `skills/allrounder-workflow` → `{{SKILLS_ROOT}}/allrounder-workflow`.
* `_skills_root_for(dest, installed_skills=None) -> str` in `allrounder.py`. Containment uses a new module constant `INVOKED_SKILLS_DIR = Path(__file__).absolute().parent.parent` (no symlink resolution) so a project-scope symlink install still counts as inside `dest`; paths are lexically normalized with `is_relative_to`. Tests mock `INVOKED_SKILLS_DIR`, not the already-resolved `WORKFLOW_ROOT`; the symlinked-layout test runs the CLI through the symlink path in a subprocess:
  1. if `installed_skills` is given and `installed_skills.resolve().is_relative_to(dest.resolve())` → its POSIX relative path (or `"."` when equal);
  2. elif the pack skills dir is inside `dest` → its POSIX relative path (or `"."`);
  3. else the literal `${ALLROUNDER_SKILLS:?set to the installed skills dir}`.
* `_skills_path(root: str, *parts: str) -> str` joins without a double slash and without a leading `./` when root is `"."`.
* `run_scaffold` passes `{{SKILLS_ROOT}}`, `{{ALLROUNDER_CLI}} = _skills_path(root, "allrounder-workflow/bin/allrounder.py")`, `{{ALLROUNDER_DOC}} = _skills_path(root, "allrounder-workflow/SKILL.md")`.
* `init-project.py` imports `_skills_root_for`/`_skills_path` (it already loads `allrounder.py`), deletes the `""` fallback, passes `installed_skills=inst.target_paths(...)[0]` when `targets`, and renders both `AGENTS.md` and `CLAUDE.md` with the same values.
* Tests: `test_allrounder.py::test_scaffold_substitutes_agents_template_vars` first half now asserts the env-var literal (pack outside dest); mocked `WORKFLOW_ROOT` inside dest still asserts `.opencode/skills/...`; a new branch asserts `dest == skills dir` renders `allrounder-workflow/bin/allrounder.py` (no leading `./`); a symlinked-layout test creates `<tmp>/.opencode/skills/allrounder-workflow/bin/allrounder.py` as a symlink to the real file and asserts `.opencode/skills/...`. `test_init_project.py`: the existing target test at line 286 must stay green; a new test with no target and an external pack asserts the env-var literal.

### Verification

Run after each commit and at the end:

* `python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py'`
* `bash scripts/check-workspace.sh`
* `python3 scripts/adoption_check.py --root . --strict`

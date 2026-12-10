# Stage 7 · Critic Review Report

- **Target:** `.egm/workflow-issue-fixes/design_draft.md`, lines 1-217 (feature half)
- **Reviewers:** `egm-design`, `egm-structural`, `egm-style` (direct dispatch, two at a time)
- **Standards:** feature-spec-standard for design and structural
- **Date:** 2026-12-10

Deduplicated. Source reviewer in parentheses: D = design, S = structural, Y = style.

## Blockers

| ID | Finding | Fix direction |
|---|---|---|
| CB-1 | **Capability probe cannot see the tools it reports** (D-F1). `run_doctor` probes a hardcoded list (`allrounder.py:424-427`) that contains none of `check-freeze`, `egm-*`, `staged-secret-scan`, `skill_scanner`, `floor-guard`, `qmd`. `P1-capabilities.md` would be wrong and G3 unmet. | Define a capability registry the probe checks (command on PATH, skill installed, MCP connected) covering every tool a phase may mandate, with a fallback per capability. |

## Majors

| ID | Finding | Fix direction |
|---|---|---|
| CM-1 | **No Risks & Mitigations section** (D-S1, S-M1). Failure modes of the changes themselves are unrecorded (strict-ledger false positives, receipt exclusion hiding tampering, doctor non-zero breaking callers, artifact rejection, DECISIONS dead-end, mislabelled oracle). | Add `## Risks & Mitigations` table: risk, impact, likelihood, mitigation, detection, residual. |
| CM-2 | **Alternatives not documented for the open decisions** (D-S2). Q1-Q3 are closed with "the design assumes"; per-contract choices have no rejected alternatives. | Resolve Q1-Q3 with trade-offs, or record each as a decision with alternatives and rejection reasons. |
| CM-3 | **No traceability and unsourced metrics** (S-M5, D-S5, Y-M2). 74 items are never mapped to T-sections; G1-G7 are never referenced by any task; T9 has no goal; "74 / most are structural / 103 tests" are uncited. | Appendix friction→T mapping; `Goal | Tasks | CUJ | Verification` table; cite the run record or drop the metrics. |
| CM-4 | **Stub-scan premise is false** (D-F2, Y-M3, Z-F2). `check-gate` already fails on `STUB_REGEX` in code files (`allrounder.py:85-93, 741`). "Fails on new ones" is narrower than today unless a baseline is defined. | Restate the gap (non-code files, broad `audit:allow`, no baseline); reuse `STUB_REGEX`; define baseline (HEAD or `--baseline`). |
| CM-5 | **Unborn-HEAD premise wrong; `--baseline` undefined** (D-F3, Y-N5, Z-F2). Current code falls back to `--cached` + worktree and a test asserts it; `--baseline` has no semantics. | Keep the fallback; define `--baseline` (ref/patch/dir) and add the unborn-HEAD test matrix, or justify the policy change and update the test. |
| CM-6 | **Ignore-boundary check tests the wrong mechanism** (D-F4, Z-F13). `git check-ignore` does not read `.ignore`/`.agentignore`; lockfile rules live there (`init-project.py:148-153`), and T9 names only `.ignore`. | Assert with `rg --files` (positive: deps/build ignored; negative: lockfiles visible), fix all scaffolded ignore files, add a direct pattern test. |
| CM-7 | **`doctor` status→exit mapping incomplete** (D-F5, Y-M4, Z-M4). MISSING (AGENTS/ledger/ignore files) would still exit 0; diagnostic callers could break. | Full mapping (FAIL/MISSING → 1; WARN → 0 or only under `--strict`); `--json` stays parseable; gate semantics behind a flag if needed. |
| CM-8 | **Ledger checks target the wrong command and lack a data model** (D-F6, Z-F11, IC-M3). `verify-ledger` audits `verify/ledger.tsv`, not `CONTEXT_LEDGER.md`; `--strict-ledger` lives in `check-gate`; the artifact cross-check has no structured source. | Put template detection + cross-check in `check-gate`'s strict branch; define a structured phase-artifact table in the ledger; define the apply point and crash recovery. |
| CM-9 | **Receipt contract is incomplete** (D-R1, Z-BL-1, IC-M2). Exclusion isn't shared with `check-gate`'s fingerprint recomputation (receipts read back stale); excluding artifacts removes tamper evidence; receipts are worktree-isolated; `head_sha` still invalidates committed artifacts. | Pass excludes through the shared fingerprint, persist them in the receipt (schema v2), bind artifact hashes separately, restrict `--exclude` to the artifact root, define cross-worktree aggregation. |
| CM-10 | **PARTIAL has no gate policy** (D-R2, IC-BL-2). Fallback-verified ACs can be PARTIAL while P9 still releases. | PARTIAL blocks release unless an accepted-risk entry (approver, rationale, expiry) exists; record the capability probe per AC. |
| CM-11 | **Contracts may never reach phase subagents; source of truth split** (D-R3, IC-B2). Phase skills are standalone and do not reference the workflow SKILL.md; enforcement is in the CLI while the schema is in templates. | Specify delivery (required-reading reference, duplicated essentials, or orchestrator brief); declare the CLI normative; test that documented enums match the validator. |
| CM-12 | **Accepted-risk policy undefined** (D-R4, IC-M6). Enum values exist but no approver, evidence, expiry, or gate treatment; vocabulary drifts (Nit vs minor). | PASS requires zero open blocker/major; accepted-risk requires approver, rationale, expiry; approver ≠ phase agent; one vocabulary. |
| CM-13 | **`check-artifact` expected set undefined and not wired into a gate** (D-R5, Z-BL-3). "Fails when a Lane>=2 artifact is missing" fails at P1 or is vacuous; a phase can skip validation. | Mediate through `check-gate` for the current and completed phases; define failure codes `ARTIFACT_INVALID`/`ARTIFACT_MISSING`; validate tickets fully. |
| CM-14 | **Artifact directory policy undecided** (D-R6, Q3). New `workflow-run/` has no commit/ignore policy and no scaffold update; committed artifacts change HEAD, ignored ones lose the evidence trail. | Decide committed vs ignored, update scaffold ignores, define retention and receipt interaction. |
| CM-15 | **Non-interactive signalling and delegated approval are not verifiable** (D-R7, IC-M8). `DECISIONS NEEDED` has no machine-readable shape or exit binding; delegated approval can be self-asserted; "subagent = non-interactive" is assumed; no partial state for resume. | Stable block (id, question, options, impact), `Status: BLOCKED` + exit code, delegation recorded before P3, probe interactivity, write resumable state before stopping. |
| CM-16 | **Breaking changes contradict "additive contracts"** (D-R8, Y-M5, Z-F3). Fail-by-default strict ledger, non-zero `doctor`, stub scan, check-diff fail-fast; only `--legacy-ledger` exists. | Enumerate each breaking change with escape flag or migration note; reclassify the rollout if needed. |
| CM-17 | **Artifact schema is ambiguous and can self-contradict** (Y-M6, IC-M7). `Status` vs finding disposition share a column; `Result` enum undefined; casing differs; PASS can coexist with FAIL criteria or an open blocker. | Separate `Disposition`; define `Result`; define case sensitivity; cross-field rules (PASS requires all criteria PASS/N/A and no open blocker/major). |
| CM-18 | **Contract count stated three ways** (Y-M1, S, C-4). "Four contracts", five in the diagram, "three contracts" in Alternative A. | Name the set once (five) and use it everywhere. |
| CM-19 | **Red-evidence minimum undefined** (D-S4). Listed as a defect but not defined in any contract. | Define it (failing command + exit code + output excerpt per AC) or defer with a rationale. |
| CM-20 | **Malformed Markdown tables in the artifact template** (S-M3). Missing header-delimiter rows; every copied artifact would be a non-table. | Add delimiter rows. |
| CM-21 | **NFR section hierarchy violation** (S-M2). Additional Resources and Future Improvements are nested under NFR. | Promote to H2 siblings. |
| CM-22 | **Open Questions contradict body decisions** (S-M4, C-9). Q1-Q3 are presented as open while CUJ 1/T1/T3 already commit to their answers. | Mark resolved with the answer, or remove the commitments until decided. |
| CM-23 | **T7 scope conflict with the web profile oracle** (Z-F16). T7 mixes unrelated items; deleting the permanent `.spec` test contradicts the web profile oracle. | Split T7; capability-gate the suite with a recorded reason instead of deleting it. |
| CM-24 | **Naming pass has no inventory and collides with real dirs** (Z-F15, Y-N1). `scripts`→`script` would hit real `scripts/` directories; A-H appears in omitted files. | Scope the rename to profile ids/labels; one A-H mapping table; acceptance = grep 0 outside the table. |
| CM-25 | **T5 maps to an unshipped tool** (Z-F12). `scripts/stub-audit.py` is workspace dev tooling, not in the release manifest. | Map to `check-gate` (ships secret scan + skill checks) or ship `stub-audit.py`. |
| CM-26 | **Verification plan not reproducible** (Z-F18). "Accepts the nine real artifacts from the Recall run" - they are not in this repo. | Check in sanitized fixtures or generate synthetic artifacts from the template. |
| CM-27 | **P6 receipt presupposes an executable oracle** (IC-M12). Browser MCP checks are not subprocesses; prove-run rejects proxies. | Name the exact P6 commands, add `prove-run --record-evidence`, or accept artifact-only evidence with a documented weaker guarantee. |
| CM-28 | **Stale-path reporting has no data source** (IC-M1, Z-F5). Receipt stores only aggregate digests (4 KB cap). | Receipt schema v2 with a bounded changed-path manifest; v1 degrades to a generic message. |
| CM-29 | **Two mechanisms for one receipt problem** (Y-N13). Exclusion vs P6 write ordering. | State which is authoritative. |

## Nits

Count/labels and wording: "Four contracts" count (also CM-18); `Round: n/max` with undefined max (use the existing 5-round cap); `--exclude` extend-vs-replace semantics and re-include flag; `.spec` either/or left open (pick opt-in); `check-freeze` path should be `skills/allrounder-setup/scripts/hooks/check_freeze.py` (installed layout differs); `--legacy-ledger` audience/removal version; naming drift not enforced by a doc test; network counter can be unavailable (define N/A + PARTIAL); `workflow-run/` not in `SKIP_DIRS` for secret scanning; `P<N>-*.md` glob collides with `P1-capabilities.md` (use fixed names); Q2 (check-artifact subcommand vs check-gate mode) should be resolved toward the gate mode; brief should be rendered from the existing `SUBAGENT_BRIEF.template.md`; diagram nesting of receipt under ledger; ASCII diagram alignment; inconsistent bullet markers; ambiguous `allrounder.py` path (two copies); `p9-release` ellipsis path; Alt C rejection appeals to authority instead of cost; undefined terms at first use (ACs, P6, Layer-3); "Lane-2" vs "Lane 2"; T3 heading count; action items without a mechanism ("interrogate non-interactive path"); "proved" overstates; `P9-release.md` reference has no path; "The idea:" repeated label; T9 migration path for existing projects unstated.

## Coverage

Every severity has findings; no audit vector came back empty. Convergent theme across all three critics: the design names the right contracts but several guarantees are still enforced only by prose (capability probe, artifact validation, receipt exclusion, PARTIAL policy). Those are the items to resolve before approval.

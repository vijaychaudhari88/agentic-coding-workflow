# Stage 6 · Comprehension Report

- **Target:** `.egm/workflow-issue-fixes/design_draft.md`
- **Reviewer:** `egm-comprehension` (direct dispatch)
- **Ranges:** FeatureRange 1-217, DetailedRange 218-283
- **Date:** 2026-12-10

## What this proposes

This design hardens the existing nine-phase Allrounder workflow (P1→P9) after a full run surfaced 74 friction items, without changing the phase structure or what a workflow user builds. Instead of patching each phase skill locally, it defines shared contracts once in the workflow core skill and enforces them in the `allrounder.py` CLI: the orchestrator alone owns `CONTEXT_LEDGER.md` while phases emit ledger deltas; phase outputs follow one artifact schema with severity and round state, validated by a new `check-artifact` subcommand; receipts survive phase-artifact writes and name what made them stale; and gates become falsifiable. It adds a capability probe so phases stop mandating tools the host may not have, a non-interactive rule (`DECISIONS NEEDED` instead of prompts), host-limit handling for P6 browser checks that marks fallback-verified ACs PARTIAL rather than PASS, naming normalization, and a scaffolded `.ignore` that stops hiding lockfiles. The detailed half lists files to create or modify, regression tests, and verification steps.

## How the existing system works, per this document

The Allrounder workflow runs nine phase skills, P1 through P9, against a target project (the Recall app was the test case), with an orchestrator and, in "Lane 2", phase agents that can run as subagents; state lives in `CONTEXT_LEDGER.md`. Its machinery sits under `skills/allrounder-workflow/` (core skill, slash commands, templates, and the `allrounder.py` CLI with gates such as `check-gate`, `doctor`, `verify-ledger` and `prove-run`), plus setup scripts in `skills/allrounder-setup/`, mirrored templates under `workflows/allrounder/`, and a distribution manifest at `skills/release-manifest.json`. As the document describes it, those gates currently cannot fail the way they should: the ledger stays at template state yet passes `--strict-ledger`, receipts go stale as soon as a phase artifact is written, `doctor` always exits 0, ignore checks only test that ignore files exist, `--check-diff` silently does nothing without a committed baseline, and the gate never scans for stubs. Phase skills also mandate tools that may not be shipped (`check-freeze`, `egm-*`, `staged-secret-scan`, `skill_scanner`, `floor-guard`, `qmd`), some phases demand interactive steps that cannot work in a non-interactive harness, the worktree gate cannot pass for a sequential writer, and P6 cannot always get real browser input, viewport control or screenshots on the host.

## Findings

**1. [Major] The nine phases are never introduced**
*Affected scope:* P1-P9 references throughout (lines 11, 19-28, 61, 97-102, 129, 144, 153, 157, 169, 207-209, 240, 279).
The document never says what P1-P9 are, what each phase does, or how "orchestrator", "phase agent" and "subagent" relate beyond hints in CUJ 1-2; only `allrounder-p1-substrate` and `p9-release` are recoverable from file paths. Every phase-specific decision (P4 shape decision, P5 red-evidence, P6 receipt path, P8 capability matrix) is unverifiable for a fresh reader without an external document. Add a one-line phase table or a link to SKILL.md.

**2. [Major] "Lane" is never defined**
*Affected scope:* "Lane-2 run" (line 17), "lane model" (43), CUJ 1 (59-61), `--lane N` and "Lane>=2" (129), "Lane-0/P1-P3 smoke" (279).
A lane appears to be a rigor or autonomy level, but the document never says what lanes exist, what changes between them, or how a task is classified into one; CUJ 1 starts from "a task classified Lane 2" as if the rule were known.

**3. [Major] "Receipt", "prove-run" and "RECEIPT_STALE" are never defined**
*Affected scope:* lines 20, 37, 61, 94, 104-109, 260, 278(d).
T2 is built on the idea that a receipt proves the work and can be invalidated by writes, but the document never says what a receipt contains, how it is generated, or what its fingerprint covers. "Receipt path" for P6 and "the artifact is written after the receipt" are unreadable without that model.

**4. [Major] "Four contracts" but five are listed**
*Affected scope:* line 77; architecture diagram lines 86-90; line 225.
The text says four contracts, the diagram shows five (ledger, artifact, severity & risk, capability probe, non-interactive), and the detailed plan says "four contracts" followed by a parenthetical list of five. A reader cannot tell the real set.

**5. [Major] "Worktree gate" and "single-writer path" are opaque**
*Affected scope:* line 26, T7 line 162, T8 line 169.
"The worktree gate cannot pass for a sequential writer" assumes the reader knows what the gate checks and why a sequential writer differs from a worktree-based one; "gets an explicit single-writer path" names the fix without saying what the path is. "P4 greenfield: 'clean baseline tests' becomes N/A with a reason" likewise assumes what greenfield means in P4 and why baseline tests cannot be clean.

**6. [Major] Profile naming is inconsistent and "profile" is undefined**
*Affected scope:* line 28 ("stale A-H profile naming"), T8 line 166.
A-H is eight labels but nine "real profile ids" are listed (`web, android, macos, desktop, backend, script, ai, game, custom`); it is unclear whether `custom` is new, a replacement, or a ninth profile A-H never covered. "Profile" itself (what it selects, where it is used) is never defined, and `--targets` is introduced only as something to add to a P2 example (lines 28, 167) with no explanation of what a target is or how targets differ from profiles.

**7. [Nit] "Layer-3 mutation" and "the permanent `.spec` test" are unexplained references**
*Affected scope:* T7 lines 160, 162.
A layered mutation scheme is assumed but never introduced, and the test to remove or make opt-in is identified only as ".spec" with no path or name. A reader cannot tell what will change.

**8. [Nit] EGM, Ponytail, Chisle and `egm-*` are undefined**
*Affected scope:* line 24, Non-Goals line 47, T5 line 146, footer line 283.
These ecosystem terms get no inline definition or link; T5 calls `egm-*` "optional external skills" without saying where they come from. For a document fixing tool-availability confusion, the reader ends up more confused about these.

**9. [Nit] Open Questions conflict with decisions already made in the body**
*Affected scope:* Q1 (51) vs T1 (102); Q2 (52) vs T3 (129); Q3 (53) vs T3/CUJ 1 (61, 130).
The body presents each as decided (fail-by-default ledger check, `check-artifact` subcommand, `workflow-run/` directory) while the Open Questions section still asks whether to do it. Mark each question resolved with the chosen answer, or move it to a decisions log.

**10. [Nit] Gate commands are introduced as bare names**
*Affected scope:* lines 23, 101, 106-109, 136-140.
`doctor`, `check-gate`, `verify-ledger`, `prove-run`, `--strict-ledger` and `--check-diff` appear before anything says they are subcommands or flags of `allrounder.py` (only the target-files section reveals that). One orienting sentence up front would let a reader follow the problem statement.

**11. [Nit] "Manifest" is ambiguous and one path is missing**
*Affected scope:* line 201 ("runnable from the current manifest"), line 267 (`skills/release-manifest.json`, "Distribution manifest"), line 270 (`install-allrounder.py --build-manifest`).
It is unclear whether these are the same manifest; `install-allrounder.py` is the only referenced file without a path while every other file is path-qualified.

**12. [Nit] Rollout claim conflicts with behavior-changing gates**
*Affected scope:* line 201 vs T2 line 109, T4 lines 136-138.
"All changes are additive contracts with a `--legacy-*` escape for one release" does not match `doctor` becoming non-zero on FAIL, `--check-diff` erroring on an unborn HEAD, or new stub-scan failures; only `--legacy-ledger` is actually specified, so `--legacy-*` reads as a placeholder. A reader cannot tell which changes have an escape hatch and which intentionally break existing behavior.

**13. [Nit] Unreferenced existing behavior and internal naming drift**
*Affected scope:* line 230 ("size-capped streaming hash stays"), lines 90/144/240/278(f) (`P1-capabilities.md`, "P1-capabilities matrix", "capability matrix"), line 207 (`P9-release.md`, sections 6.1-6.4).
The hash is described nowhere, the capability artifact is named three ways, and `P9-release.md` has no path. The document itself exhibits the "naming drift" it lists as a problem.

*Review basis: document only (lines 1-283), Comprehension persona, read-only. External files (`SKILL.md`, `allrounder.py`, phase skills) were not consulted, so a term flagged here may be defined outside this document; the findings stand for self-containment.*

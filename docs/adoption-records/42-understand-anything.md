# Adoption Record · Egonex-AI/Understand-Anything

**Date:** 2026-12-13
**Source:** https://github.com/Egonex-AI/Understand-Anything
**Pinned commit:** `0d4ee57b5a517e674684ed7a14e027924878b1c2` (HEAD, 2026-12-13)
**Recorded by:** SubQ agent

## S0 Intake
- **Mechanism claim:** an LLM-summarized codebase knowledge graph with a freshness preflight, diff impact analysis, business-domain extraction (Domain → Flow → Step), deterministic context preprocessing, and a conservative incremental-update contract.
- **Surface:** Claude plugin — 9 skills, 12 agent prompts, hooks, TypeScript packages, dashboard/viewer, docs, benchmarks (540 files, ~34 MB at intake).

## S1 Screen
- **License:** MIT (repository `LICENSE`, Yuxiang Lin / Infinite Universe, Inc.) → allowed.
- **Risk scan:** read-only inspection only; no repo script, hook or package was executed. Plugin hooks (`session-start-stale-check.mjs`, `post-tool-use-auto-update.mjs`) run JS inside the host harness; only their headers and `hooks.json` were read. No prompt-injection instructions found in the skills, agents, or docs reviewed. `.npmrc`, CI workflows and `pnpm-workspace.yaml` were not executed.
- **Maintenance:** actively developed (version 2.9.9, multi-language READMEs, benchmarks) → alive.

## S2 Fit
- **Target phases:** P1 (freshness preflight, deterministic preprocessing), P4 (Domain → Flow → Step hierarchy), P6 (conservative incremental-update contract), P7 (diff impact analysis).
- **Overlaps:** `graphify` (AST graph summaries), `jcodemunch` (symbol navigation), `mapping-results/` (repo maps), `domain-modeling` in P4 (mattpocock), receipt fingerprinting in `allrounder.py`.
- **Why not duplicate:** existing tooling builds graphs; this source contributes the *freshness and impact-analysis disciplines around* a graph (git-commit preflight with project-scoped pathspec, changed→1-hop→layers→risk format), the three-level business hierarchy, cheap deterministic context before LLM dispatch, and conservative deletion rules for incremental updates.

## Decision

| Mechanism | Verdict | Reason |
|---|---|---|
| Graph freshness preflight (`understand-diff`, `understand-domain` Phase 1, `session-start-stale-check.mjs`) | `DISTILL` | Deterministic, stack-independent; fills a gap for mapping/graph staleness in P1. |
| Diff impact analysis format (`understand-diff` steps 4–7) | `DISTILL` | Ready structure for P7: changed → affected → layers → risk. |
| Domain → Flow → Step extraction (`understand-domain`, `agents/domain-analyzer.md`) | `DISTILL` | Extends P4 domain modeling with an explicit three-level hierarchy. |
| Deterministic preprocessing before LLM dispatch (`extract-domain-context.py` pattern) | `DISTILL` | Token-economy principle for subagent dispatch in P1. |
| Conservative incremental symbol-loss contract (`docs/incremental/symbol-loss-validation.md`) | `DISTILL` | "Empty extraction never proves deletion"; identity `(path, kind, owner, name)`; unresolved blocks publication. Good discipline for P6. |
| Dashboard/viewer, tree-sitter WASM extractors, TS packages, translated READMEs, hook wiring | `REFERENCE` | Product/stack-specific; no workflow mechanism to ship. |
| Plugin as a whole | `REJECT` | Product-shaped monorepo, duplicates graphify/jcodemunch capability. |

**Reason:** only the five graph-discipline mechanisms are not already covered by our workflow or tooling.

## S4 Distill
- **Files touched:** `skills/allrounder-p1-substrate/SKILL.md` (freshness preflight checklist item 6; preprocessing clause in subagent hygiene), `skills/allrounder-p4-architect/SKILL.md` (Domain → Flow → Step), `skills/allrounder-p6-verify/SKILL.md` (conservative update classification), `skills/allrounder-p7-review/SKILL.md` (diff impact trace).
- **Attribution sections updated:** yes — each `## Sources and References (Vendor Provenance)` gained a line pointing into `vendor/upstream/Egonex-AI__Understand-Anything/`.

## S5 Snapshot
- **Vendor path:** `vendor/upstream/Egonex-AI__Understand-Anything/` (71 files, 529,414 bytes: skills, agent prompts, hooks manifest/prompt, incremental docs).
- **Snapshot SHA:** `0d4ee57b5a517e674684ed7a14e027924878b1c2` (recorded in `vendor-manifest.json`, `baseline_sha` equal).

## S6 Registry
- **Registry id / name / tier:** 42 / `Understand-Anything` / `tier-1-skills`.
- **`local_files` updated:** yes (the four phase skills above), both mirrors byte-identical.

## S7 Evidence
```text
$ python3 scripts/vendor_upstream.py --repo Egonex-AI/Understand-Anything
OK  #42 Egonex-AI/Understand-Anything: MIT, 71 file(s)
total: 71 file(s), 529414 byte(s)

$ python3 scripts/adoption_check.py --root . --strict
NOTE [LICENSE_NOT_ALLOWED] multica-ai/andrej-karpathy-skills: ... (pre-existing recorded override)
adoption-check: 0 error(s), 0 warning(s)

$ bash scripts/check-workspace.sh
GATE PASSED (479 file(s) checked)
ALL CHECKS PASSED.

$ python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py'
Ran 125 tests in 5.717s
OK
```

## S8 Ship and Rollback
- **Manifest rebuilt:** yes (`release-manifest.json`, 158 files, v2.0.0). Not exported to `allrounder-workflow-plugins` (not requested).
- **Rollback:** revert the four phase SKILL.md edits and attribution lines; remove registry entry 42 from both mirrors; `git rm -r vendor/upstream/Egonex-AI__Understand-Anything` and its manifest entry; `install-allrounder.py --build-manifest`.

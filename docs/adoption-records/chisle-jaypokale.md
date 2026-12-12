# Adoption Record · JayPokale/Chisle

**Date:** 2026-12-12
**Source:** https://github.com/JayPokale/Chisle
**Pinned commit:** `904811c85e1a34b466af3daf7dc97e536fbb41b1` (main, 2026-12-11)
**Recorded by:** SubQ agent

## S0 Intake
- **Mechanism claim:** cuts agent token cost on three axes: terse prose rules, YAGNI-first code ladder, and tool-output compression (command-aware filters, size-tiered scrub/elide, MCP proxy).
- **Surface:** skills, commands, hooks (JS), CLI, docs, benchmarks.

## S1 Screen
- **License:** MIT (repository LICENSE; NOTICE attributes caveman + ponytail portions, RTK design credit) → allowed.
- **Risk scan:** read-only inspection only; `install.sh` / `install.ps1` / `npx chisle` were NOT executed. Hooks run JS inside the host harness; no telemetry endpoint observed in the files read. No prompt-injection instructions found in `skills/*/SKILL.md`, `commands/*.toml`, or the hook headers reviewed.
- **Maintenance:** 1.4k stars, 91 forks, pushed 2026-12-11 → alive.

## S2 Fit
- **Target phases:** P5 (execute: context diet, output bounding), P7 (review: audit), token-economy skill.
- **Overlaps:** `DietrichGebert/ponytail` (already adopted; Chisle's ruleset is descended from it), `skills/token-economy` (bounded output, locate-before-reading), `scripts/bounded-exec.sh` (ANSI strip + head/tail + raw log), `rtk` (command output filtering; Chisle's filters follow RTK's design).
- **Why not duplicate:** the compression core adds error-line salvage, duplicate-output dedup, passing-test collapse, command-aware shaping, and a spill-to-disk recovery copy; `bounded-exec.sh` is size-based only.

## Decision

Per-mechanism verdicts:

| Mechanism | Verdict | Reason |
|---|---|---|
| Terse prose ruleset + efficiency ladder (`skills/chisle/SKILL.md`) | `REJECT` | Duplicate: ponytail ladder already in P5; focus mode in token-economy. Ancestry overlap per NOTICE. |
| `chisle-audit` / `chisle-review` commands | `REJECT` | Covered by P7 review + `unslop` / `comment-sicko` pruning. |
| Command-aware output filters (`hooks/chisle-command-filters.js`) | `DISTILL` | Fills a real gap in token-economy: per-command shaping with safety rules (skip piped segments, keep failures). |
| PostToolUse compression core (`hooks/chisle-compress-output.js`: scrub, elide, dedup, spill) | `DISTILL` | Complements `bounded-exec.sh`: error salvage, dedup marker, recovery copy. |
| MCP stdio proxy (`hooks/chisle-mcp-proxy.js`) | `REFERENCE` | Sound design, but the plugin ships no MCP proxy runtime; note only. |
| Benchmark methodology (`docs/benchmarks.md`, raw transcripts, published losses) | `REFERENCE` | Evidence discipline useful for research-study; no shipped payload. |
| `npx chisle tools` (unused tool-schema cost report) | `REFERENCE` | Idea only; depends on host transcript access. |

**Reason:** only the tool-output compression mechanisms are not already covered by ponytail, token-economy, or bounded-exec.

## S4 Distill
- **Files touched:** `skills/token-economy/SKILL.md` (§3 output bounding: command-aware shaping, error salvage, dedup, safety rules, MCP proxy note).
- **Attribution section added:** yes — `## Sources and References (Vendor Provenance)`, line pointing at `vendor/upstream/JayPokale__Chisle/hooks/`.

## S5 Snapshot
- **Vendor path:** `vendor/upstream/JayPokale__Chisle/` (12 files: hooks, docs, NOTICE, LICENSE).
- **Snapshot SHA:** `904811c85e1a34b466af3daf7dc97e536fbb41b1` (recorded in `vendor-manifest.json`).

## S6 Registry
- **Registry id / name / tier:** 41 / `Chisle` / `tier-2-tooling`.
- **`local_files` updated:** yes (`skills/token-economy/SKILL.md`), both mirrors identical.

## S7 Evidence
```text
$ python3 scripts/vendor_upstream.py --repo Chisle --dry-run
OK  #41 JayPokale/Chisle: MIT, 12 file(s) | total: 12 file(s), 151768 byte(s)

$ python3 scripts/adoption_check.py --root .
adoption-check: 0 error(s), 3 warning(s)   # warnings: pre-existing stale snapshots

$ bash scripts/check-workspace.sh
build-skills: wrote 25 component(s) to build/compiled/
build-skills: synced 25 hash(es) to vendor/upstream/vendor-manifest.json
GATE PASSED (475 file(s) checked)
ALL CHECKS PASSED.

$ python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py'
Ran 120 tests in 6.841s
FAILED (failures=1)   # test_prove_run_redaction_lane0_and_receipt_gates: pre-existing RECEIPT_STALE flake, fails identically without this change
```

## S8 Ship and Rollback
- **Manifest rebuilt:** yes (`release-manifest.json`, 157 files, v2.0.0) and exported to `allrounder-workflow-plugins` (`EXPORTED ... 157 manifest files`). Not committed or pushed.
- **Rollback:** revert `skills/token-economy/SKILL.md`; remove registry entry 41 from both mirrors; `git rm -r vendor/upstream/JayPokale__Chisle` and its manifest entry; `install-allrounder.py --build-manifest`; re-export.

# Adoption Record · cloudflare/security-audit-skill

**Date:** 2026-12-13
**Source:** https://github.com/cloudflare/security-audit-skill
**Pinned commit:** `b76cf16b6b6b9d386f37ca15dbc8b4d292c9a7f6` (HEAD, 2026-12-13)
**Recorded by:** SubQ agent

## S0 Intake
- **Mechanism claim:** a source-first defensive security audit methodology — workflow-selection matrix, three-verdict finding contract with schema validation, coverage ledger, primitives/chains, sandbox execution safety rules, threat-model drafting, baseline/incremental audits, and an attack-class taxonomy.
- **Surface:** `skills/security-audit/` (SKILL.md, ~20 method/class documents, deterministic `.cjs` validators, JSON report schema), plus a `bench/` evaluation corpus (~5 MB total).

## S1 Screen
- **License:** MIT (repository `LICENSE`) → allowed.
- **Risk scan:** read-only inspection only; no script, validator, or bench harness was executed. `SKILL.md`, `ATTACK-CLASSES.md`, `VALIDATION-AND-REPORTING.md` and the file inventory were read. No prompt-injection instructions found. The `.cjs` validators are deterministic schema checks; their behavior was not executed.
- **Maintenance:** active Cloudflare project with CI, substantial docs → alive.

## S2 Fit
- **Target phase:** P8 (security).
- **Overlaps:** `skills/allrounder-p8-security/references/appsec-audit-checklist.md` (7-Question Validation Gate), `check-gate`, `check-careful`, `staged-secret-scan`, `skill_scanner`, `floor-guard`.
- **Why not duplicate:** our checklist validates individual candidate findings but has no workflow-selection model, no coverage ledger, no chain/primitive concept, no sandbox execution contract, no threat-model draft mode, and no baseline re-audit discipline.

## Decision

| Mechanism | Verdict | Reason |
|---|---|---|
| Workflow-selection matrix (diff / unit / cross-unit / lifecycle / dependency / entry-point / variant / chain, with finds/misses/cost) | `DISTILL` | Triage before spending agents; P8 has a single audit mode. |
| Three-verdict finding contract + schema validation + independent verifier | `DISTILL` | Extends the 7-Question Gate with a reproducible artifact contract. |
| Coverage ledger | `DISTILL` | Machine-checkable coverage per attack class. |
| Primitives / chain analysis | `DISTILL` | Real weakness needing a second defect; no equivalent locally. |
| Sandbox execution safety rules | `DISTILL` | Directly applicable to any target-code execution. |
| Threat-model draft mode | `DISTILL` | Missing P8 artifact; bounded and non-destructive. |
| Baseline / incremental audits | `DISTILL` | Re-audit only changed units; matches our freshness discipline. |
| Attack-class taxonomy | `DISTILL` | Reference checklist across 12 families. |
| `bench/` evaluation harness and case corpus | `REFERENCE` | Their eval infrastructure; not portable to our workflows. |
| OMP/OpenCode delegation plumbing, prompt-parts | `REFERENCE` | Harness-specific. |
| Unit-review fan-out/merge scripts | `REJECT` | Assume ~50–65 JS subagents and a toolchain we do not ship; P7/P8 already orchestrate review rounds. |

**Reason:** only the audit methodology mechanisms are not already covered by our P8 checklist or tooling.

## S4 Distill
- **Files touched:** `skills/allrounder-p8-security/SKILL.md` (checklist pointer), new `skills/allrounder-p8-security/references/security-audit-workflows.md` (workflow matrix, finding contract, coverage ledger, primitives/chains, sandbox rules, threat-model mode, baseline audits, attack-class table).
- **Attribution section updated:** yes — P8 `## Sources and References (Vendor Provenance)` points at `vendor/upstream/cloudflare__security-audit-skill/skills/security-audit/SKILL.md`.

## S5 Snapshot
- **Vendor path:** `vendor/upstream/cloudflare__security-audit-skill/` (45 files, 586,516 bytes: method/class docs, schema, validators).
- **Snapshot SHA:** `b76cf16b6b6b9d386f37ca15dbc8b4d292c9a7f6` (recorded in `vendor-manifest.json`, `baseline_sha` equal).

## S6 Registry
- **Registry id / name / tier:** 43 / `security-audit-skill` / `tier-1-skills`.
- **`local_files` updated:** yes (the two P8 files above), both mirrors byte-identical.

## S7 Evidence
```text
$ python3 scripts/vendor_upstream.py --repo cloudflare/security-audit-skill
OK  #43 cloudflare/security-audit-skill: MIT, 45 file(s)
total: 45 file(s), 586516 byte(s)

$ bash scripts/check-workspace.sh
adoption-check: 0 error(s), 0 warning(s)
sources: 43 | resolved: vendor=27 clone=4 tarball=0
GATE PASSED (481 file(s) checked)
ALL CHECKS PASSED.

$ python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py'
Ran 125 tests in 8.881s
OK
```

## S8 Ship and Rollback
- **Manifest rebuilt:** yes (`release-manifest.json`, 159 files, v2.0.0). Not exported to `allrounder-workflow-plugins` (not requested).
- **Rollback:** revert the P8 SKILL.md edit and attribution line; delete `references/security-audit-workflows.md`; remove registry entry 43 from both mirrors; `git rm -r vendor/upstream/cloudflare__security-audit-skill` and its manifest entry; `install-allrounder.py --build-manifest`.

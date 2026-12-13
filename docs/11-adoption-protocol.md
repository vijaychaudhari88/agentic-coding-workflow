# Adoption Protocol: Taking a New Repository, Skill, or Tool Into Allrounder

Version `1.0`. Applies to every external mechanism that becomes part of the Allrounder plugin surface. It extends — does not replace — the pipeline in [`08-upstream-source-integration.md`](08-upstream-source-integration.md), which describes the machinery; this document defines the decision and evidence rules around it.

## 1. What Counts as an Adoption

| Input | In scope | Out of scope |
|---|---|---|
| Repository with skills/commands/prompts | Distill mechanisms into `P1`–`P9`; register in `upstream-sources.json` | Whole-repo copies pushed into `skills/` |
| Single skill or command file | Distill + attribution section | Dropping a vendored `SKILL.md` into the plugin unmodified |
| CLI tool or MCP server | Record in `ECOSYSTEM_TOOLS.md`, route to a phase, document failure mode | Auto-install, credential capture, background daemons |
| Background reading / methodology paper | `REFERENCE` verdict, notes under `docs/adoption-records/` | Shipping as executable guidance |

**Hard rules.** A license gate, a pinned commit, and a provenance line are mandatory. Nothing enters `skills/` because it looked good in a README. No repo script is executed during review.

## 2. The Eight Gates

Every adoption moves through S0→S8. Each gate has an artifact and an exit condition; skipping a gate is a `REJECT` verdict, not a shortcut.

| Gate | Question | Artifact | Exit condition |
|---|---|---|---|
| **S0 Intake** | What exact mechanism, from which commit? | Adoption record (S0 block) | Source URL + pinned SHA + one-sentence mechanism claim |
| **S1 Screen** | Is it legal, safe, and alive? | Record: license verdict, risk scan | License on allowlist, no unresolved supply-chain or prompt-injection finding |
| **S2 Fit** | Which phase gap does it fill, and what does it duplicate? | Record: phase map, overlap diff | Names the `P*` phase(s) and the existing sources it overlaps |
| **S3 Decide** | Adopt, vendor-only, reference, or reject? | Record: verdict + reason | One of the four verdicts in §3 |
| **S4 Distill** | What is copied, and how is credit kept? | Phase/skill edits, attribution section | Mechanism rewritten in local voice; `Sources and References (Vendor Provenance)` present |
| **S5 Pin** | Is there an auditable snapshot? | `vendor/upstream/<owner>__<repo>/` + manifest entry | Snapshot SHA-pinned; per-file blob hashes present |
| **S6 Register** | Is provenance recorded? | Both `upstream-sources.json` mirrors | Entries identical; `tier`, `adopted[].mechanism`, `target_phases`, `local_files` filled |
| **S7 Prove** | Do the gates pass? | Command output | `adoption_check.py`, `stub-audit.py`, transpiler fidelity, tests all green |
| **S8 Ship** | Is it installable and reversible? | `release-manifest.json`, export, rollback note | Manifest rebuilt, export verified, rollback steps recorded |

## 3. Decision Rubric

Four verdicts, recorded verbatim in the adoption record:

- **`DISTILL`** — the mechanism fills a named gap in `P1`–`P9` and cannot be expressed in fewer than ~20 local lines. Requires S4–S8.
- **`VENDOR-ONLY`** — the source is useful as an audit snapshot or reference code, but its instructions must not be injected into agents (tools, harness code, prompt corpora that would conflict with the workflow). Requires S5, S6, S8; no S4 edits.
- **`REFERENCE`** — valuable background or methodology, no executable or instructional payload worth shipping. Record only; no registry entry, no snapshot.
- **`REJECT`** — duplicate of an existing adopted mechanism, license-incompatible, abandoned, unsafe, or cost (tokens, runtime dependency) exceeds benefit.

Adopt only when **all** of these hold: a real gap exists; the license permits redistribution; the mechanism survives distillation (it is not just prose style); the token/size cost is small; and the maintenance signal is alive. Any single failure → `REFERENCE` or `REJECT`.

## 4. S1 Screen: License, Security, Supply Chain

**License allowlist (unchanged from the vendor policy):** MIT, Apache-2.0, BSD-2/3-Clause, ISC, CC0-1.0. Anything else is recorded with its reason in `vendor-manifest.json`. **Enforcement is disabled** (`LICENSE_GATE_ENFORCED = False` in `vendor_upstream.py` and `adoption_check.py`, user decision 2026-12-13): licenses are still detected and recorded (`license` field, `NOTICE.md`), but a non-allowlisted license no longer blocks a snapshot and surfaces as a `NOTE` instead of an error.

**Risk scan, read-only.** Inspect, never execute: `postinstall`/lifecycle hooks, `curl … | sh` installers, released binaries, telemetry endpoints, obfuscated or minified code, credential/env reads. In skill and prompt text, look for **prompt injection**: instructions to ignore rules, exfiltrate context, install packages, or contact endpoints. A source that requires running unknown code to evaluate is `REJECT` unless the user explicitly accepts the risk.

**Maintenance signal:** last commit, open-issue posture, release cadence. A dead repo can still be `VENDOR-ONLY` (it is frozen anyway) but is a poor `DISTILL` candidate.

## 5. S2 Fit: Phase Mapping and Overlap

Map the mechanism to the phase it improves: substrate (P1), triage (P2), spec (P3), architecture (P4), execution (P5), verification (P6), review (P7), security (P8), release (P9). Then run the overlap check against all 41 registry entries and the existing `skills/allrounder-p*` text:

```bash
grep -ril "<mechanism keyword>" skills/ docs/ workflows/allrounder/
```

Rules: a second source for an already-covered mechanism is `REJECT` unless it is strictly better (measured: fewer steps, deterministic gate, evidence-grade output). Contradictory guidance must be resolved before S4 — never ship two phases that tell the agent opposite things.

## 6. S4 Distill

- Copy the **mechanism**, not the prose. Keep structure that maps to a phase artifact or gate; drop narrative, personas, and examples that only exist upstream.
- Keep error handling, validation, and safety advice verbatim in meaning.
- Add or update the `## Sources and References (Vendor Provenance)` section in the touched `SKILL.md`, pointing at the vendored path (`vendor/upstream/<owner>__<repo>/...`).
- Update `adopted[].local_files` in both registry mirrors to the files actually touched.

## 7. S5–S6 Pin and Register

```bash
python3 scripts/vendor_upstream.py --repo <owner/repo> --dry-run   # license + file plan
python3 scripts/vendor_upstream.py --repo <owner/repo>             # SHA-pinned snapshot
python3 skills/allrounder-workflow/bin/allrounder.py check-upstream --root . --force --sync-seen
```

Registry entry requirements: `tier`, `last_seen_sha`, `adopted[].mechanism`, `adopted[].target_phases`, `adopted[].upstream_paths`, `adopted[].local_files`. Both copies (`workflows/allrounder/upstream-sources.json`, `skills/allrounder-workflow/upstream-sources.json`) must stay byte-identical in the workspace repo.

## 8. S7 Prove

```bash
python3 scripts/adoption_check.py --root .            # registry ↔ vendor ↔ skills consistency
python3 scripts/stub-audit.py --all --check-links
python3 skills/allrounder-workflow/bin/allrounder.py check-gate --verify-transpiler-fidelity --strict
python3 -m unittest discover -s workflows/allrounder/tests -t .
```

`adoption_check.py` fails on: missing manifest entries, license-policy violations, blob-hash mismatches, missing `local_files`, missing skip reasons, registry mirror drift, missing attribution sections, and incomplete adoption records. Stale snapshots (registry SHA newer than snapshot SHA) are warnings; `--strict` promotes them to failures.

## 9. S8 Ship and Roll Back

```bash
python3 skills/allrounder-setup/scripts/install-allrounder.py --build-manifest
python3 scripts/export_plugin_repo.py --dest <plugin-repo>
```

Rollback is stage-local and must be written into the record before shipping:

| Stage | Rollback |
|---|---|
| S4 | Revert the phase/skill edits and attribution section |
| S5 | `git rm -r vendor/upstream/<owner>__<repo>` and remove the manifest entry |
| S6 | Remove the entry from both registry mirrors |
| S8 | Rebuild the release manifest and re-export |

Never leave a registry entry pointing at a deleted snapshot, or a snapshot with no registry entry.

## 10. Adoption Records

One file per candidate under `docs/adoption-records/<id>-<slug>.md`, created from [`ADOPTION-RECORD.template.md`](../workflows/allrounder/templates/ADOPTION-RECORD.template.md). Records are evidence, not narrative: verdict, license, phase mapping, overlaps, commands run, rollback. Retroactive records for the existing 40 sources are optional; new adoptions are not.

## 11. Anti-Patterns

- Vendoring a whole repo into `skills/` to "make it available".
- Copying upstream prose that conflicts with local phase rules.
- Adding a source without a snapshot, or a snapshot without a registry entry.
- Unpinned branches, per-file GitHub API calls, `git clone` during snapshot.
- Recording `[UNVERIFIED]` license claims as if they were verified.
- Adopting a tool that must run with user credentials before S1 passes.

## 12. File Reference

| Concern | File |
|---|---|
| This protocol | `docs/11-adoption-protocol.md` |
| Record template | `workflows/allrounder/templates/ADOPTION-RECORD.template.md` |
| Records | `docs/adoption-records/` |
| Consistency gate | `scripts/adoption_check.py` |
| Machinery (pipeline, schema, vendor policy) | `docs/08-upstream-source-integration.md` |
| Registry | `workflows/allrounder/upstream-sources.json` (+ mirror) |
| Snapshot | `vendor/upstream/vendor-manifest.json`, `NOTICE.md` |

# Anchored Context Ledger

Canonical state anchor protected across context compaction cycles. Update before running `/compact` or ending a milestone.

## 1. Modified Files
- `.gitignore` — excludes `temp_repos/`, `**/graphify-out/` (including all `graph.json` dumps & caches), secrets, local overrides
- `.ignore` — ripgrep/search exclusion boundary (`temp_repos/`, raw `graph.json`, `_extract/`, lockfiles)
- `.agentignore` — agent context exclusion policy (code dumps, binaries, secrets)
- `.graphifyignore` — scopes root `graphify extract` to workspace scripts/tooling
- `.githooks/pre-commit` (installed at `.git/hooks/pre-commit`) — staged deterministic guardrail hook
- `AGENTS.md` & `CLAUDE.md` (symlink) — static `<200`-line repository constitution
- `CONTEXT_LEDGER.md` — this anchored state ledger
- `scripts/bounded-exec.sh` — ANSI-stripping, head+tail bounded CLI wrapper with raw log fallback
- `scripts/stub-audit.py` — zero-stub, AST/bash syntax, secret, `AGENTS.md` size, `SKILL.md`, and link validator
- `scripts/check-workspace.sh` — single-command workspace verification gate
- `skills/token-economy/SKILL.md` — portable AAIF skill encoding the token-economy workflow
- `skills/allrounder-workflow/SKILL.md` — portable AAIF skill for the universal Allrounder workflow (Web, Android, macOS, PC Desktop, Backend, Scripts, AI/Eval), including modular sub-skills, personas, skill CI, runtime guardrails, and receipts
- `docs/` (`README.md`, `01`–`09`) & `README.md` — holistic project architecture documentation and Allrounder proposal summary
- `workflows/allrounder/` (`README.md`, `01`–`05`, `templates/`, `bin/allrounder.py`, `bin/upstream_watch.py`, `upstream-sources.json`, `tests/`) — 9-phase inclusive workflow across 40 source repos (`#1–#33` cloned + `#34–#40` external), zero-clone upstream watcher, swappable profiles, and tested CLI router/gate
- `scripts/vendor_upstream.py` — license-gated, SHA-pinned snapshot of adopted upstream sources into `vendor/upstream/` (local clones first, pinned tarball for un-cloned repos, never a clone); extended with `source_files[]`, `transpiler_output_hash`, `last_verified_at`, and `--verify-transpiler`
- `docs/11-adoption-protocol.md` — binding S0–S8 protocol for adopting a new repo, skill, or tool (intake, license/security screen, phase fit, verdict rubric, distill, snapshot, register, prove, ship/rollback)
- `workflows/allrounder/templates/ADOPTION-RECORD.template.md` & `docs/adoption-records/` — per-candidate evidence records validated by `scripts/adoption_check.py`
- `scripts/adoption_check.py` — deterministic registry↔vendor-manifest↔derived-skill consistency gate (mirror parity, license policy, blob hashes, skip reasons, local_files, NOTICE, attribution, records); wired into `check-workspace.sh` and `.githooks/pre-commit`
- `scripts/build_skills.py` — compiler-native transpiler: emits self-describing `component.md` artifacts with `semantic_hash`, `source_files[]` (vendor paths + blob SHA-1), `distilled_files[]` (skills/ paths + content SHA-256), `contract_version`; supports `--compile --offline --sync-manifest --migrate-legacy`
- `scripts/verify_transpiler.py` — independent verifier using different extraction strategy (AST/regex/structured parsing) for three-way hash equality
- `.egm/transpiler-contract-v1.json` — JSON Schema (ComponentManifest, VendorManifestEntry, VerificationResult) for cross-plane contract v1
- `.egm/transpiler-fidelity.yaml` — configuration for hash algorithm, staleness, gate policy, allow-list
- `docs/designs/build-time-transpiler-fidelity-verification.md` — EGM-approved design (7 Goldfish reviews across 5 stages)
- `vendor/upstream/` — committed audit snapshot: 24 license-clean repos, 2205 files, `vendor-manifest.json` (per-file blob hashes) + `NOTICE.md`; excluded from search/agents/gates, not installed
- `skills/` (`allrounder-setup`, `allrounder-workflow`, `allrounder-p1`–`p9`, `token-economy`, `release-manifest.json` with 157 files) — cross-harness installers, ecosystem/token-saver scanner (`scan_ecosystem.py`), interactive initializer (`init-project.py`), and `allrounder-*` slash commands (`.md` + `.toml`)
- `research-study/token-economy-optimization/` — verbatim extract, evidence audit, pillar deep dives, and 3 required deliverables
- `skills/superpowers/` — project-local copy of `obra/superpowers` v7.0.2 (15 skills, vendored SHA `22f0b463`) installed via `scripts/install_superpowers_local.py`; slash commands in `.claude/commands/superpowers-*.md`, `.opencode/command/superpowers-*.md`, and canonical `commands/superpowers/`

## 2. Active Modules
- `scripts/stub-audit.py`: `main()`, `audit_code_file()`, `audit_agents_md()`, `audit_ledger_md()`, `audit_skill_md()`, `check_markdown_links()`
- `scripts/bounded-exec.sh`: `strip_ansi()`, `run_bounded()`, `test_summary()`, `diff_stat_first()`
- `scripts/check-workspace.sh`: orchestrates existence, `bash -n`, `stub-audit.py`, `rg --files` boundary check, and study presence
- `workflows/allrounder/bin/allrounder.py`: `PHASES` (`1`–`9`), `detect_repo_profiles()`, `classify_task()`, `run_doctor()`, `run_scaffold()`, `run_check_gate()`, `main()`
- `scripts/adoption_check.py`: `collect()`, `check_registries()`, `check_registry_entries()`, `check_manifest()`, `check_attribution()`, `check_records()`, `main()`

## 3. Active Errors
- None blocking. All `graphify-results/**/graphify-out/` artifacts (including `dify` 394 MB and `agno` 156 MB `graph.json`) and all 33 `temp_repos/` checkouts are git-ignored; the largest file visible to git (`git status -uall`) is `295.8 KB`.
- Root `graphify-out/` contains only `cache/ast/` and `.graphify_build.json` (no root `graph.json`); per-repo graphs live locally under `graphify-results/`.

## 4. Architectural Invariants
- `AGENTS.md` must stay strictly `< 200` lines and remain static within sessions (prefix-cache preservation).
- `SKILL.md` frontmatter `name` must match parent directory name; `allowed-tools` must be a space-separated string.
- New external material follows `docs/11-adoption-protocol.md`; a registry entry, pinned snapshot, and adoption record must stay consistent or `scripts/adoption_check.py` fails the gate. License-gate enforcement is disabled (`LICENSE_GATE_ENFORCED = False`, user decision 2026-12-13); licenses are still detected and recorded in `vendor-manifest.json` and `NOTICE.md`.
- Original PDFs in `~/.antigem/uploads/` are read-only; verbatim extractions go under `research-study/<slug>/_extract/`.
- Termux/Android environment: use `$TMPDIR` (`/data/user/0/ai.antigem/files/usr/tmp`), never `/tmp`.
- Claims in `research-study/` are graded `[A]`/`[B]`/`[C]`/`[X]` and verified offline against local tools (`rtk`, `OmniRoute`, `graphify`, `jcodemunch`) and `temp_repos/`.

## 5. Pending Tasks
- [x] Applied workspace token-economy controls (`.gitignore`, `.ignore`, `.agentignore`, `.graphifyignore`, `AGENTS.md`, `CLAUDE.md`, `CONTEXT_LEDGER.md`, `scripts/`, `.githooks/pre-commit`, `skills/token-economy/SKILL.md`).
- [x] Built `research-study/token-economy-optimization/` (12 files + `_extract/full.txt`) including offline audit and all 3 deliverables.
- [x] Verified `temp_repos/` (33 cloned repos) and `**/graphify-out/` (including large `graph.json` files) are excluded by `.gitignore` and guarded by `scripts/stub-audit.py --staged`.
- [x] Built holistic project docs (`docs/`, `README.md`) and universal Allrounder Workflow suite (`workflows/allrounder/`, `skills/allrounder-workflow/`, tested via `unittest`).
- [x] Added zero-clone two-plane update system (`upstream_watch.py`, `upstream-sources.json`, `release-manifest.json`, `.github/workflows/allrounder-monthly-upstream-check.yml`), ecosystem/token-saver scanner (`scan_ecosystem.py`), and external repo integrations (`#34–#40` + `spec-driven-development` Phase 0/V1–V2 gates).
- [x] Commit and push verified workspace files to `origin` (`.gitignore` protects `temp_repos/` and `**/graphify-out/`).
- [x] Audited + fixed Allrounder plugin rounds 1–2 (A1–A11, B1–B9, C1–C15, D1–D4, E1–E6, F1–F3, R1–R15): report in `ALLROUNDER_FIX_REPORT.md`; 96 unit tests OK, `check-workspace.sh` ALL CHECKS PASSED, manifest rebuilt (157 files, v2.0.0).
- [x] EGM review stages 1–9 complete: 8 Blockers (BL-1..BL-8) + 16 Majors (CM-1..CM-16) resolved in `.egm/workflow-issue-fixes/design_draft.md`.
- [x] Stage 10 (Approval) complete — APPROVED.
- [x] Implementation across 10 target file groups complete:
  - Created `docs/07-workflow-hardening.md` from design draft (17.5K)
  - Fixed profile naming A→web, B→android, C→macos, D→desktop, E→backend, F→script, G→ai, H→game across all workflow docs
  - Created Recall app target project (React 19 + Vite + TS, Vitest + Testing Library, localStorage)
  - Fixed all 106 Recall app tests (AddCardForm Enter key, App initialization, StatsBar zero stats)
  - Verified allrounder workflow against Recall app: doctor, classify, phases, prove-run, check-gate --artifact --legacy-ledger all pass
- [x] Both repositories pushed with updated READMEs and rebuilt manifests:
  - `agentic-coding-workflow` main → `5466144` (README + manifest)
  - `allrounder-workflow-plugins` main → `955eb39` (README + manifest)
  - Both pass `check-gate --artifact --legacy-ledger`
- [x] Upstream source adoption (EGM-approved design `.egm/upstream-source-adoption/design.md`): `scripts/vendor_upstream.py` + `vendor/upstream/` snapshot (24 repos, 2205 files; license-gated: 16 repos skipped for missing/restricted licenses, `plannotator` over budget), `VENDORED_UPDATE` verdict in `upstream_watch.py`, gate/ignore exclusions, 8 new tests in `test_update_system.py`.
- [x] Documented holistic project understanding in `docs/09-holistic-project-understanding.md` and anchored in `docs/README.md` & `CONTEXT_LEDGER.md`.
- [x] Researched alternative upstream integration methods and prototyped a compiler-native build pipeline in `scripts/build_skills.py` (Method A).
- [x] Implemented compiler-native transpilation pipeline in `scripts/build_skills.py`: emits AAIF skill artifacts under `build/compiled/<repo>/<component>/` with semantic hashes and provenance; integrated into `./scripts/check-workspace.sh`.
- [x] Completed Build-Time Transpiler Fidelity Verification (EGM-approved design): contract v1 schema, semantic hash, `check-gate --verify-transpiler-fidelity --strict` gate, manifest sync, independent verifier, metadata propagation to `skills/`; 8 new unit tests pass; `./scripts/check-workspace.sh` ALL CHECKS PASSED.
- [x] Pre-existing flake: `test_prove_run_redaction_lane0_and_receipt_gates` fails with `RECEIPT_STALE` in this environment (fails identically with the unmodified `allrounder.py`); not caused by the vendor work. Fixed: a passing prove-run entry now supersedes prior failing records in `run_prove_run`.
- [x] Added vendor source attribution rule to `AGENTS.md` ("Vendor Source Attribution" section).
- [x] Added "Sources and References (Vendor Provenance)" sections to `skills/allrounder-p1-substrate` through `p9-release`, `skills/allrounder-setup`, and `skills/token-economy` SKILL.md files linking to `vendor/upstream/` originals.
- [x] Rebuilt `skills/release-manifest.json` (157 files, v2.0.0) after SKILL.md edits; `./scripts/check-workspace.sh` ALL CHECKS PASSED.
- [x] Defined the Adoption Protocol (`docs/11-adoption-protocol.md`, S0–S8 gates), record template, and `scripts/adoption_check.py` gate wired into `check-workspace.sh` and `.githooks/pre-commit`; 8 unit tests in `workflows/allrounder/tests/test_adoption_check.py`.
- [x] Adopted `JayPokale/Chisle` (registry #41, MIT, SHA `904811c8`): distilled tool-output compression rules into `skills/token-economy/SKILL.md` §3; 12-file vendor snapshot; manifest rebuilt (157 files, v2.0.0) and exported to `allrounder-workflow-plugins` (not committed/pushed). Record: `docs/adoption-records/chisle-jaypokale.md`.
- [x] Fixed `RECEIPT_STALE`/`RECEIPT_NONZERO_EXIT` flake: a passing prove-run now supersedes prior failing receipt records (`run_prove_run` in `allrounder.py`); full suite 124→125 tests green.
- [x] Vendored `multica-ai/andrej-karpathy-skills` (#34) snapshot with a recorded license override; distilled EXAMPLES-style behavioral examples into `skills/allrounder-p5-execute/references/behavioral-examples.md` (P5/P7 pointers).
- [x] Disabled license-gate enforcement globally (`LICENSE_GATE_ENFORCED = False` in `vendor_upstream.py`/`adoption_check.py`, user decision 2026-12-13); licenses still detected, recorded in manifest/NOTICE, and surfaced as a NOTE.
- [x] Adopted `Egonex-AI/Understand-Anything` (#42, MIT, SHA `0d4ee57b`): freshness preflight + deterministic preprocessing (P1), Domain→Flow→Step (P4), conservative incremental-update contract (P6), diff impact trace (P7); 71-file vendor snapshot; record `docs/adoption-records/42-understand-anything.md`.
- [x] Adopted `cloudflare/security-audit-skill` (#43, MIT, SHA `b76cf16b`): workflow matrix, three-verdict finding contract, coverage ledger, primitives/chains, sandbox safety, threat-model draft, baseline audits, attack-class taxonomy → `skills/allrounder-p8-security/references/security-audit-workflows.md`; 45-file vendor snapshot; record `docs/adoption-records/43-security-audit-skill.md`.
- [x] Pushed `agentic-coding-workflow` main to origin at `ae44035` (adoptions #42/#43, #34 snapshot, license-gate switch, ledger anchor); exported and pushed `allrounder-workflow-plugins` master to `75c3e5a` (159 manifest files, v2.0.0).
- [x] E2E-tested the installed plugin in `allrounder-plugin-test-app` (install → scaffold → P1–P9 via fresh-context subagents, React Pomodoro app). Evaluation: `E2E-EVALUATION.md`; 1 blocker, 4 majors, ~15 minors.
- [x] Filed all 24 E2E findings as GitHub issues #1–#24 (`vijaychaudhari88/agentic-coding-workflow`).
- [x] EGM design `.egm/workflow-plugin-e2e-fixes/design_draft.md` (5 Goldfish stages, 10 reviewer runs) → user approved.
- [x] Implemented the 5 approved fixes as separate commits: #1 `5e2fd0d` (vendor_upstream import), #7 `92cd20a` (canonical artifact names), #12 `724111e` (PARTIAL Result), #15 `3a00e94` (receipt excludes), #3 `c101c61` (layout-aware scaffold paths). Full suite 145 tests OK; `check-workspace.sh` ALL CHECKS PASSED; live reinstall in the E2E app runs `doctor` with no workaround.

## 6. Operational Constraints
- Zero-stub policy on `scripts/` and `.githooks/` (enforced deterministically by `scripts/stub-audit.py`).
- No fabricated metrics, citations, or unverified test claims; cite only observed file paths, symbols, and command output.

## 7. Phase Artifact Registry
| Phase | Artifact Path | Status |
|-------|---------------|--------|
| P1 | workflow-run/P1-substrate.md | PASS |
| P2 | workflow-run/P2-triage.md | PASS |
| P3 | workflow-run/P3-spec.md | PARTIAL |
| P4 | workflow-run/P4-plan.md | PASS |
| P5 | workflow-run/P5-execute.md | PASS |
| P6 | workflow-run/P6-verify.md | PASS |
| P7 | workflow-run/P7-review.md | PASS |
| P8 | workflow-run/P8-security.md | PASS |
| P9 | workflow-run/P9-release.md | PASS |

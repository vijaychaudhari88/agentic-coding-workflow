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
- `docs/` (`README.md`, `01`–`06`) & `README.md` — holistic project architecture documentation and Allrounder proposal summary
- `workflows/allrounder/` (`README.md`, `01`–`05`, `templates/`, `bin/allrounder.py`, `bin/upstream_watch.py`, `upstream-sources.json`, `tests/`) — 9-phase inclusive workflow across 40 source repos (`#1–#33` cloned + `#34–#40` external), zero-clone upstream watcher, swappable profiles, and tested CLI router/gate
- `scripts/vendor_upstream.py` — license-gated, SHA-pinned snapshot of adopted upstream sources into `vendor/upstream/` (local clones first, pinned tarball for un-cloned repos, never a clone)
- `vendor/upstream/` — committed audit snapshot: 24 license-clean repos, 2205 files, `vendor-manifest.json` (per-file blob hashes) + `NOTICE.md`; excluded from search/agents/gates, not installed
- `skills/` (`allrounder-setup`, `allrounder-workflow`, `allrounder-p1`–`p9`, `token-economy`, `release-manifest.json` with 157 files) — cross-harness installers, ecosystem/token-saver scanner (`scan_ecosystem.py`), interactive initializer (`init-project.py`), and `allrounder-*` slash commands (`.md` + `.toml`)
- `research-study/token-economy-optimization/` — verbatim extract, evidence audit, pillar deep dives, and 3 required deliverables

## 2. Active Modules
- `scripts/stub-audit.py`: `main()`, `audit_code_file()`, `audit_agents_md()`, `audit_ledger_md()`, `audit_skill_md()`, `check_markdown_links()`
- `scripts/bounded-exec.sh`: `strip_ansi()`, `run_bounded()`, `test_summary()`, `diff_stat_first()`
- `scripts/check-workspace.sh`: orchestrates existence, `bash -n`, `stub-audit.py`, `rg --files` boundary check, and study presence
- `workflows/allrounder/bin/allrounder.py`: `PHASES` (`1`–`9`), `detect_repo_profiles()`, `classify_task()`, `run_doctor()`, `run_scaffold()`, `run_check_gate()`, `main()`

## 3. Active Errors
- None blocking. All `graphify-results/**/graphify-out/` artifacts (including `dify` 394 MB and `agno` 156 MB `graph.json`) and all 33 `temp_repos/` checkouts are git-ignored; the largest file visible to git (`git status -uall`) is `295.8 KB`.
- Root `graphify-out/` contains only `cache/ast/` and `.graphify_build.json` (no root `graph.json`); per-repo graphs live locally under `graphify-results/`.

## 4. Architectural Invariants
- `AGENTS.md` must stay strictly `< 200` lines and remain static within sessions (prefix-cache preservation).
- `SKILL.md` frontmatter `name` must match parent directory name; `allowed-tools` must be a space-separated string.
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
- [ ] Pre-existing flake: `test_prove_run_redaction_lane0_and_receipt_gates` fails with `RECEIPT_STALE` in this environment (fails identically with the unmodified `allrounder.py`); not caused by the vendor work.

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

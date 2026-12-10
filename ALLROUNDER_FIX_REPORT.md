# Allrounder Workflow Plugin — Audit, Fix & Verification Report

**Date:** 2026-12-10
**Environment:** Android / Termux (AntiGem app), Python 3.14, no sudo, `$TMPDIR=/data/user/0/ai.antigem/files/usr/tmp`
**Plugin source:** `skills/` in this repository (`agentic coding workflow`)
**Test project:** `/data/user/0/ai.antigem/files/home/projects/allrounder-plugin-test-app` (OpenCode target, project scope, copy mode)
**Orchestration:** SubQ Savant as orchestrator; every audit, fix and verification round ran in fresh-context subagents.

---

## 1. Method

1. Cleared the test project, installed the plugin (`install-allrounder.py --target opencode --scope project --mode copy`) and initialized it (`init-project.py --with-spec`).
2. Dispatched three independent fresh-context auditors: install integrity, CLI behavior, runtime code review. A second code review ran independently in parallel.
3. Clustered all findings by **file ownership** and dispatched five fix subagents (A–E) so no two agents edited the same file.
4. Ran coordination follow-ups in the owning sessions (harness `None` guard, template mirror sync, scaffold placeholder substitution).
5. Verified: full unit suite, workspace gate, release-manifest rebuild, fresh reinstall/reinit, and three fresh verification subagents (install/CLI re-audit, regression verification of the highest-risk defects, diff review).

All writes by auditors/fixers were confined to `$TMPDIR` sandboxes or their owned source files. Nothing was committed to git.

---

## 2. Round-1 audit findings and fixes applied

Status legend: **FIXED** = fixed in source and re-verified; **DEFERRED** = see section 4.

### A. Installer / update system — `skills/allrounder-setup/scripts/install-allrounder.py`

| ID | Sev | Issue | Fix applied | Status |
|---|---|---|---|---|
| A1 | major | `--update --prune` deleted manifest-mapped files (observed 126 pruned: 117 skill-internal command files + 9 `.pyc`), no backup | Expected-destination set now built from every destination per manifest entry; prune never removes a mapped path. Regression test. | FIXED |
| A2 | major | Manifest path traversal: `..`/absolute components joined onto the install dir → arbitrary file write outside the project | `_check_manifest_rel` rejects absolute, `..`, backslash, empty paths; resolved destination containment asserted before fetch/write. Test with traversal + symlink-escape keys. | FIXED |
| A3 | major | Path adaptation not idempotent: reinstall double-prefixed 64 files (`.opencode/.opencode/`, `.opencode/.claude/`) | Bounded regex with negative lookbehind; second pass is a no-op; normalization added for update comparison. | FIXED |
| A4 | major | Only `skills/allrounder-workflow/` was adapted; `skills/allrounder-setup/...` refs stayed dead | All pack prefixes adapted (`allrounder-*`, `token-economy`). Test covers setup/workflow/p8/token-economy. | FIXED |
| A5 | major | Symlink mode (default) never adapted documented paths | Docs/commands are materialized as adapted copies; code stays symlinked. Verified with a real symlink-mode install and a fake-HOME user-scope install. | FIXED |
| A6 | minor | Blind rewrite corrupted non-pack paths (`~/.gemini/skills/`, `${CLAUDE_PLUGIN_ROOT:-~/.claude}/skills/`) | Lookbehind leaves foreign prefixes byte-identical; test asserts equality. | FIXED |
| A7 | minor | User-scope install baked absolute paths into docs | `_skills_rel_for_docs` emits project-relative or `~/...` paths. | FIXED |
| A8 | minor | `detect_harness` silently defaulted to `antigravity` | Returns `None`; CLI exits 2 with `ERROR: no agent harness detected; pass --target explicitly`. | FIXED |
| A9 | minor | `--check` always exited 0 even when updates pending | Exits 1 when updates/prunes are pending, 0 when clean; `--json` payload unchanged. | FIXED |
| A10 | minor | Nonexistent local `--manifest-url` raised `ValueError: unknown url type` | `file://`, `http(s)://` and local paths separated; clear `FileNotFoundError` message. | FIXED |
| A11 | minor | `__pycache__`/`.pyc` installed into skill dirs | `copytree` ignores them; symlink traversal skips them. | FIXED |

### B. Project initializer — `skills/allrounder-setup/scripts/init-project.py`

| ID | Sev | Issue | Fix applied | Status |
|---|---|---|---|---|
| B1 | major | `--with-hooks` silently overwrote an unparsable `settings.json` (JSONDecodeError → `{}` → write); non-dict JSON crashed | Invalid/non-dict settings are left untouched with a warning; valid files are backed up to `settings.json.bak` before rewrite. | FIXED |
| B2 | major | `install_item` called without `skills_rel` → copied docs kept `.opencode/skills` refs under another harness | `skills_rel` passed for skills and commands. | FIXED |
| B3 | major | Generated `AGENTS.md` hardcoded `.agent/skills` when the pack was outside the project, regardless of `--target` | Derived from `target_paths()`; `.agent` fallback deleted. Verified `--target opencode` emits `.opencode/skills/...`. | FIXED |
| B4 | minor | Managed-block upsert duplicated on a single marker; `ValueError` on inverted markers | Deterministic handling of start-only, end-only and inverted markers; idempotent. | FIXED |
| B5 | minor | `--with-spec` filled only 1 of 3 SPEC template slots | `build_gate` and `oracle` filled from the canonical `PROFILES` table. | FIXED |
| B6 | minor | Profile id mismatch `scripts` (init) vs `script` (classify); `game` missing | Canonical `script`, `scripts` accepted as alias, `game` added. | FIXED |
| B7 | minor | `--target all` omitted `devin`, `hermes`, `kimi` | Single `HARNESS_TARGETS` list (11 harnesses) drives argparse and `all`. | FIXED |
| B8 | minor | `--with-hooks` wired `.claude`/`.gemini` even when targeting OpenCode | Only hook-capable harnesses are wired; OpenCode emits an explicit warning. | FIXED |
| B9 | major (test) | `test_init_project.py:104` non-hermetic: failed under ambient `OPENCODE=1` | Test isolates harness env vars. 21/21 tests pass with and without `OPENCODE=1`. | FIXED |

### C. Workflow CLI — `skills/allrounder-workflow/bin/allrounder.py`

| ID | Sev | Issue | Fix applied | Status |
|---|---|---|---|---|
| C1 | major | `check-gate --root <missing>` → `GATE PASSED (0 files)`, exit 0 | `ROOT_INVALID` / `GATE FAILED`, exit 1. | FIXED |
| C2 | major | `--check-diff` ignored staged changes and whole-file deletions | `git diff HEAD --unified=0`, `--- a/<path>` tracking so `/dev/null` deletions are inspected, failed diff reported. | FIXED |
| C3 | major | Receipt went stale-undetected when `--root` was a git subdirectory (OSError swallowed) | Joins use `git rev-parse --show-toplevel`; unreadable git-reported paths fail the gate. | FIXED |
| C4 | major | Receipt accepted after the proven work was reverted | `clean_tree_match` also requires the receipt fingerprint to have been clean; changed-file hashes otherwise compared. | FIXED |
| C5 | major | Lane 0 always overflowed in a non-git workspace (whole tree counted) | Skips with `LANE0_OVERFLOW check skipped` warning when no git baseline; git behavior unchanged. | FIXED |
| C6 | major | Skill-pack integrity checks inert in the installed layout (hardcoded `root/skills`) | Skills root derived from `WORKFLOW_ROOT.parent`; source-only registry entries skipped in installed layout. | FIXED |
| C7 | minor | `doctor` crashed with `FileNotFoundError` when git was missing | `shutil.which("git")` guards; non-git branch used. | FIXED |
| C8 | minor | `prove-run` user errors surfaced as tracebacks | `ValueError`/`FileNotFoundError`/`PermissionError` → message, exit 2. | FIXED |
| C9 | minor | Receipt stored the raw command line unredacted | `cmd_str` passed through `_redact_text`. | FIXED |
| C10 | minor | Non-object receipt JSON → `AttributeError` | Shape validated → `RECEIPT_STALE`. | FIXED |
| C11 | minor | Corrupt `release-manifest.json` / `upstream-sources.json` → uncaught `JSONDecodeError` | Reported as gate errors. | FIXED |
| C12 | minor | `verify-ledger --sync` dropped preamble/comments, rewrote rows, no root containment | Comments/preamble/malformed rows preserved, header found anywhere, `relative_to(root)` enforced. | FIXED |
| C13 | minor | Git-mode fingerprint had no file-size cap | Shared 2 MiB cap. | FIXED |
| C14 | minor | Proxy-only heuristic rejected legitimate receipts | Tightened to bare `echo`, real `allrounder.py check-gate`, inline `-c/-e`. | FIXED |
| C15 | minor | `import fcntl` unconditional (Unix-only) | Guarded import; locking conditional. | FIXED |

### D. Hooks and helpers

| ID | Sev | File | Issue | Fix applied | Status |
|---|---|---|---|---|---|
| D1 | major | `hooks/check_careful.py` | Guard both bypassable and overzealous: allowed `rm -fr /`, `rm -rf "$HOME"`, `rm -rf /*`, `git clean -xdf`; blocked `git push --force-with-lease` | `shlex` tokenization, flag-cluster parsing, quote stripping, root/home/glob targets blocked, `git clean` force+dirs/ignored blocked, force-with-lease allowed, `sh -c` payloads recursed. 11 tests. | FIXED |
| D2 | minor | `hooks/session_start_map.py` | Ignored the root argument passed by hook wiring | `argv = sys.argv[1:] if argv is None else argv`. | FIXED |
| D3 | minor | `scripts/md_section.py` | Heading regex matched `# comment` inside fenced code → truncated sections | Fenced blocks tracked (backtick/tilde, closing fence ≥ opener). | FIXED |
| D4 | minor | `bin/upstream_watch.py` | Missing root / missing registry → tracebacks | Validated with clean stderr messages and non-zero exit. | FIXED |

### E. Ecosystem scan, docs and templates

| ID | Sev | File | Issue | Fix applied | Status |
|---|---|---|---|---|---|
| E1 | minor | `scan_ecosystem.py` | `mcp.servers` wrapper reported as a server literally named `servers` | Descends into a dict `servers` block. | FIXED |
| E2 | minor | `scan_ecosystem.py` | Substring keyword matching (`fast-edit` matched `ast`) | Word-start regex matching. | FIXED |
| E3 | minor | `commands/allrounder-p1.md` / `.toml` / `allrounder-p1-substrate/SKILL.md` | Documented `scaffold --profile` (rejected by CLI); wrong generated-file list | Corrected to `--target` with valid values and the real output set. | FIXED |
| E4 | minor | `allrounder-p1.md` | Cited a nonexistent `${CLAUDE_PLUGIN_ROOT}/.opencode/skills/...` path | Corrected to the real installed layout. | FIXED |
| E5 | minor | `allrounder-prove-it.md`, `allrounder-show-me-your-work.md` | Broken `../references/verification-gate.md` links | Point at `../../allrounder-workflow/references/verification-gate.md`. | FIXED |
| E6 | minor | Generated `ECOSYSTEM_TOOLS.md` | Listed nonexistent MCP entries `agy-fast_fast` and `servers` | Root cause fixed in E1; scan now emits the real six servers. | FIXED |

### Cross-cutting follow-ups

| ID | Issue | Fix applied | Status |
|---|---|---|---|
| F1 | `detect_harness` can now return `None`; `init-project.py` call sites unguarded | All call sites None-safe: warn + skip harness linking; interactive prompt hides bogus auto options; 2 new tests. | FIXED |
| F2 | Template mirror drift (`workflows/allrounder/templates` hardcoded paths vs placeholder version) | Mirror synced; `diff -rq` clean between both template dirs. | FIXED |
| F3 | `run_scaffold` left `{{ALLROUNDER_CLI}}`/`{{ALLROUNDER_DOC}}` unreplaced; gate only warned on `<command>` | Scaffold substitutes the same vars as init; `check-gate` also warns on unreplaced `{{...}}`. | FIXED |

---

## 3. Verification after the fix round

| Check | Result |
|---|---|
| Full unit suite (`workflows/allrounder/tests`) | **81 tests, OK** (30 allrounder + 21 init + 15 update + 11 hooks + 4 scan) |
| Workspace gate `bash scripts/check-workspace.sh` | **ALL CHECKS PASSED** (229 files audited) |
| Release manifest rebuild | **BUILT** (156 files, v2.0.0) |
| Fresh reinstall + reinit in test project | `doctor` PASS (AGENTS.md 28 lines, ledger 6 sections, ignore files), `check-gate` `GATE PASSED (226 files)` |
| Install/CLI re-audit (fresh subagent) | Manifest 156/156; installed tree complete; all 12 init files; CLI smoke PASS; 3 LOW observations only |
| Regression verification (fresh subagent) | **11/11 highest-risk defects FIXED** (prune, traversal, double-prefix, settings.json, missing root, staged diff, subdir receipt, reverted receipt, non-git Lane 0, guard cases, valid settings merge) |
| Diff review (fresh subagent) | 15 new findings in the fix round itself → section 4 |

Remaining LOW observations from the install re-audit:
- A runtime-generated `.pyc` appeared in the installed tree (installer itself excludes them).
- Normalization asymmetry made 2 command docs appear perpetually stale to `--update --check` (see R3).
- The base `AGENTS.md` template intentionally contains `<command>` placeholders, which the gate warns about on a fresh project.

---

## 3.1 Final verification after the round-2 fixes

| Check | Result |
|---|---|
| Full unit suite | **96 tests, OK** (35 allrounder + 22 init + 19 update + 14 hooks + 6 scan) |
| Independent final verification | **10/10 cases PASS** — R1–R15 reproduced as fixed by a fresh-context verifier; its one minor finding (raw traceback on a symlink-escape update) was fixed afterwards |
| Workspace gate | **ALL CHECKS PASSED** |
| Release manifest rebuild | **BUILT** (156 files, v2.0.0) |
| Fresh reinstall + reinit | `doctor` PASS, `check-gate` `GATE PASSED (226 files)` |

---

## 4. Round-2 findings from the diff review (all fixed)

| ID | Sev | Location | Issue |
|---|---|---|---|
| R1 | **blocker** | `install-allrounder.py:507-514` | `--prune` follows a symlinked skill dir via `rglob` and unlinks real files in the link target. Repro: 2 outside files deleted. Fix: skip symlinked skill dirs and assert containment before unlink. |
| R2 | major | `allrounder.py:583-596` (layout selection :545-553) | Integrity audit hashes adapted installed docs against raw manifest hashes → 44 false stale-SHA errors once the manifest is present in the installed tree. |
| R3 | major | `install-allrounder.py:94-99` (used :477-482) | `_normalize_doc_bytes` is not the inverse of `_adapt_doc_bytes`; docs already containing `<skills_rel>` never converge, so `--check`/`--update` re-download them every run. |
| R4 | major | `allrounder.py:900-903`, `:995-1001` | Untracked files under a subdirectory are joined to the repo root instead of the current dir → never hashed/counted (`git ls-files --others` paths are cwd-relative). Fix: `--full-name`. |
| R5 | major | `allrounder.py:518-521`, `:981`, `:770-771` | Unborn HEAD: `git diff HEAD` errors in a valid fresh repo; Lane 0 silently disabled without a warning. |
| R6 | major | `init-project.py:112-117` | Malformed managed-block markers silently discard user content after the marker (unclosed start = delete to EOF; inverted markers drop text). |
| R7 | major | `check_careful.py:109-112` | Nested-shell recursion only on exact `-c`; `bash -lc 'rm -rf /'` and `sh -ec 'rm -rf ~'` are allowed. |
| R8 | minor | `allrounder.py:1078-1084` | `prove-run` still crashes on a non-object receipt (`[]` → `AttributeError`). |
| R9 | minor | `allrounder.py:607-616`, `:594-596` | Valid JSON but wrong-shape pack files still crash the gate (e.g. `{"sources":[1]}`). |
| R10 | minor | `scan_ecosystem.py:330-333` | Empty MCP config (`mcpServers: {}`) still reports every schema-cache dir as configured. |
| R11 | minor | `install-allrounder.py:469-473`, `:502` | Self-update writes only the first destination; the skills-tree command copy stays stale. |
| R12 | minor | `allrounder-p1.md:15`, `allrounder-p1.toml:9` | Project-relative `.opencode/skills` cited where user-scope `~/.config/opencode/skills` is meant. |
| R13 | minor | `check_careful.py:29-34`, `:71-77` | `rm -rf /.` / `rm -rf /./` allowed; `git push origin +main:main` allowed. |
| R14 | minor | `allrounder.py:1008` | Dead duplicate return after `:1006`. |
| R15 | minor | `allrounder.py:850-856` | Files >2 MiB hashed by size only; the new test locks in this blind spot. Fix: stream content into the hasher. |

### Round-2 fixes applied

| File | Fixes |
|---|---|
| `install-allrounder.py` | **R1** prune skips symlinked skill dirs and requires `_is_within` containment before unlink (mixed-layout regression test: outside files survive, real orphans still pruned). **R3** byte-inference normalization removed; update compares local copies against `_adapt_doc_bytes(payload)`, so adapted docs converge as `unchanged`. **R11** adapted payload written to every stale command copy, `updated` deduplicated per entry. |
| `allrounder.py` | **R2** manifest SHA equality enforced only in source layout (parity/existence checks stay active). **R4** `--full-name` on both `git ls-files --others` calls. **R5** unborn HEAD falls back to `git diff --cached` + `git diff`; Lane 0 uses `--cached --numstat` and warns. **R8** receipt shape validated after load. **R9** pack JSON type-checked. **R14** dead return removed. **R15** `_hash_file` streams in 1 MiB chunks; size cap removed; test now asserts content edits change the digest. |
| `init-project.py` | **R6** unclosed-start / inverted managed-block markers are skipped with a warning; user content is preserved byte-for-byte (orphan end markers normalized in place). |
| `check_careful.py` | **R7** any short-flag cluster containing `c` is inspected (`-lc`, `-ec`, `-ic`, stopping at `--`). **R13** `rm` targets normalized with `os.path.normpath` (`/.`, `/./`, `/..` blocked); `+`-prefixed push refspecs treated as force. |
| `scan_ecosystem.py` | **R10** schema-dir fallback only when the MCP config is absent/unparsable; an empty `mcpServers` is respected. |
| `allrounder-p1.md` / `.toml` | **R12** user-scope path corrected to `~/.config/opencode/skills/allrounder-workflow/bin/allrounder.py`. |

---

## 5. Change inventory

- **Source files modified:** `install-allrounder.py`, `init-project.py`, `scan_ecosystem.py`, `check_careful.py`, `session_start_map.py`, `allrounder.py`, `upstream_watch.py`, `md_section.py`, 4 command docs, 1 SKILL.md line, 1 template, `release-manifest.json`.
- **New tests:** `workflows/allrounder/tests/test_hooks.py` (14), `test_scan_ecosystem.py` (6).
- **Extended tests:** `test_allrounder.py` (35), `test_init_project.py` (22), `test_update_system.py` (19) — 96 total.
- **No commits made.** The test project was reinstalled fresh from the fixed source.

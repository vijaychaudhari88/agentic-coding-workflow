# Goldfish Review Report — Stage 9 (Implementation Readiness)

**Target:** `.egm/provenance-drift-and-fingerprint/design_draft.md`, lines 170–246 (Detailed Implementation Plan)
**Source stages:** Stage 9a (egm-implementation-readiness), Stage 9b (egm-codebase-details)
**Style:** reviewed in the same consolidated pass; no separate style findings raised against the Detailed Range.

## Classification

Every finding below is classified `PROPOSE FIX`. No finding is `CONTEST` — each describes either a genuine code-vs-doc discrepancy (Blocker) or an actionability gap / missing contract (Major/Moderate/Nit) that blocks unambiguous implementation.

## Findings

| ID | Severity | Classification | Affected Scope | Summary |
|---|----------|----------------|----------------|---------|
| F1 | Blocker | PROPOSE FIX | `scripts/vendor_upstream.py`, `scripts/adoption_check.py`, `vendor/upstream/vendor-manifest.json` | `baseline_sha` field does not exist anywhere; the four-state rule and manifest baseline recording depend on it. |
| F2 | Blocker | PROPOSE FIX | `scripts/vendor_upstream.py` `plan_source()` (line 220) | Un-cloned path uses `probe_remote_head()` + `_github_license()` (live API), not `last_seen_sha` + pinned-tree license. |
| F3 | Blocker | PROPOSE FIX | `scripts/adoption_check.py` `check_manifest()` (line 173) | Only direction-blind `SNAPSHOT_STALE` WARN; no four-state rule, no `baseline_sha`, no `--strict` failure states. |
| F4 | Blocker | PROPOSE FIX | `scripts/build_skills.py` `transpile_component()` (line 327) | Records `last_seen_sha` as `origin_sha`; no manifest-`sha` mismatch detection/flagging. |
| F5 | Major | PROPOSE FIX | `skills/allrounder-workflow/bin/allrounder.py` lines 1159–1266 | Fingerprint branches diverge on skip sets (`SKIP_DIRS` only in fallback), sort order (`rg` unsorted), unreadable handling (swallowed vs recorded). |
| R1 | Major | PROPOSE FIX | Item 2, `adoption_check.py` | Four states never named; conditions and warning/error mappings not stated in Detailed Range. |
| R2 | Major | PROPOSE FIX | Item 7, test files | No test function names, mocks, or concrete assertions specified. |
| R3 | Major | PROPOSE FIX | Item 1, `vendor_upstream.py` | `find_license_file`/`detect_license` contract (signature, error behavior) not stated — helpers exist at `vendor_upstream.py:98`/`132`. |
| R4 | Major | PROPOSE FIX | Item 5, registry mirrors | No exact `last_checked` date value/format (format is `YYYY-MM-DD`; use `2026-12-13`). |
| R5 | Major | PROPOSE FIX | Item 3, `build_skills.py` | Mismatch-flag mechanism unspecified (field, log line, exit code, abort?). |
| R6 | Moderate | PROPOSE FIX | Item 6, manifest | Hash algorithm, path format, atomic rewrite not stated (manifest uses git-blob SHA-1 via `git_blob_sha1`). |
| R7 | Moderate | PROPOSE FIX | Item 4, `allrounder.py` | "fail closed" undefined; redundant `sorted()` re-sort. |
| R8 | Moderate | PROPOSE FIX | Item 1, `vendor_upstream.py` | Skip exit code / continue-or-abort behavior unspecified. |
| R9 | Nit | PROPOSE FIX | Item 2, `--strict` | Exit code not stated. |
| R10 | Nit | PROPOSE FIX | Verification Plan | Linter command and re-export command not named (no ruff/flake8/pylint installed; re-export via `scripts/export_plugin_repo.py`). |

## Resolution Requirement

Apply fixes to `design_draft.md` lines 170–246 covering:
1. Name the four states with exact conditions and emissions (Item 2).
2. Add concrete test cases per test file with function names, mocks, and assertions (Item 7).
3. State the `find_license_file`/`detect_license` contract (Item 1).
4. Pin `last_checked` to `2026-12-13` for both mirrored entries (Item 5).
5. Specify the mismatch-flag mechanism and build behavior (Item 3).
6. State hash algorithm (git-blob SHA-1), path format, atomic rewrite (Item 6).
7. Define "fail closed" (raise `RuntimeError` listing unreadable paths) and remove/clarify redundant re-sort (Item 4).
8. Specify skip exit code / continue behavior (Item 1).
9. State `--strict` exit code (`exit 1`) (Item 2).
10. Name the linter behavior and `scripts/export_plugin_repo.py` re-export (Verification Plan).

## Verified non-findings (claims that match current code)

- Registry mirrors `workflows/allrounder/upstream-sources.json` and `skills/allrounder-workflow/upstream-sources.json` are byte-identical (Item 5).
- `test_allrounder.py:133` already asserts `fp["vcs"] == "none"` for non-git roots.
- Manifest #37 `sha` = `658a9d0ff51e…`, #39 `sha` = `d4a12c91b4b9…` match the draft's "snapshot SHA" values; registry `last_seen_sha` for both is older.
- Manifest #36: registry `last_seen_sha` = `db57003588b2…` (baseline) vs manifest `sha` = `37253f202487…` — re-pin is a genuine pending change.
- Registry-immutability assertion: `vendor_upstream.py:502-504` exits 3 if the registry is touched.

## Next Step

Apply the resolution edits to `design_draft.md`, then re-run Stage 9 (max 1 re-audit). If zero Blockers remain, conclude review and finalize the document for user approval → implementation.
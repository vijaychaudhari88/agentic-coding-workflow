# Provenance Baseline Integrity and Deterministic Workspace Fingerprint

* **Author:** Vijay Chaudhari
* **Status:** Draft
* **Date:** 2026-12-12

--------------------------------------------------------------------------------

## Overview

The Allrounder plugin tracks 40 adopted upstream sources in a registry (`upstream-sources.json`, mirrored twice) and keeps an auditable, SHA-pinned copy of each in `vendor/upstream/` with per-file blob hashes in `vendor-manifest.json`. Two defects undermine that model. First, the vendor snapshotter pins network-only repositories at whatever upstream HEAD happens to be when it runs, so the registry baseline and the snapshot silently diverge and `adoption_check.py` warns `SNAPSHOT_STALE` for three sources. Second, the workspace fingerprint used to validate proof receipts enumerates files in ripgrep's nondeterministic output order, so a non-git workspace can fingerprint differently on every run and a valid receipt is reported as `RECEIPT_STALE`.

Both are fixed by making the canonical state actually canonical: the registry baseline becomes the single authority for what a snapshot may contain, and the file list is sorted before hashing.

## The Problem

1. **Provenance drift.** `scripts/vendor_upstream.py` reads a local clone's HEAD and refuses it unless it equals `last_seen_sha`, but for repositories with no local clone it probes remote HEAD and snapshots that, never consulting the baseline. The registry is also immutable during a snapshot run by design. Result: after any snapshot refresh, the registry says one commit and the manifest says another. `scripts/adoption_check.py` reports the mismatch as a generic warning, `docs/11-adoption-protocol.md` describes only one direction of it, and nothing prevents it from recurring.
2. **Nondeterministic fingerprint.** In a non-git workspace, `_compute_workspace_fingerprint()` hashes files in the order returned by `rg --files`. Ripgrep walks directories in parallel, so the order varies run to run; measured 8 runs over an unchanged tree produced 8 distinct digests. The git branch already sorts, and the `os.walk` fallback already sorts. `test_prove_run_redaction_lane0_and_receipt_gates` exercises the non-git path (its `git add`/`git commit` calls run without `git init` and fail silently) and fails intermittently with `RECEIPT_STALE`.

## Goals

* `python3 scripts/adoption_check.py --root . --strict` exits 0 with zero warnings in the current workspace.
* Both registry mirrors remain byte-identical, and each vendored entry's `last_seen_sha` is consistent with its snapshot under a stated, direction-aware rule.
* A snapshot run can never advance the registry baseline or vendor a commit other than the baseline.
* `_compute_workspace_fingerprint()` returns the same `tree_digest` for the same workspace bytes regardless of enumeration order.
* `test_prove_run_redaction_lane0_and_receipt_gates` passes deterministically, and a direct non-git determinism test guards the behavior.
* Full unit suite and `check-workspace.sh` pass; `release-manifest.json` is rebuilt for every shipped file changed.

## Non-Goals

* Re-pinning snapshots back to the registry baseline as the primary repair (the snapshot is the audited artifact; see Alternatives).
* Making `vendor_upstream.py` write the registry - it stays a single-writer separation.
* A new reconciliation script or a new registry schema version.
* Full unification of the rg and `os.walk` enumerators, and a receipt-format migration (recorded as accepted limits unless the author expands scope).
* The `SNAPSHOT_STALE`-class drift for skipped entries (`unslop`, `plannotator`) and the monthly workflow's failure to open an issue for `VENDORED_UPDATE` (separate decisions).

## Open Questions

* None blocking. The skipped-entry drift policy and whether `adoption_check --strict` should become part of the always-on gate are deliberately deferred (see Non-Goals and Rollout).

## Technical Plan (Architecture)

### Invariant

For every vendored source, define `R` = registry `last_seen_sha` (watch baseline), `S` = vendor-manifest `sha` (snapshot identity), `B` = vendor-manifest `baseline_sha` (the baseline the snapshot was taken from):

* The snapshotter vendors **only at `R`**, never at remote HEAD. At write time `S == B == R` by construction.
* After a watcher sync, `R` moves and `S`/`B` stay: the snapshot legitimately lags the baseline.
* `S` ahead of `R` is never legitimate: it means the snapshot contains unreviewed content.

Because SHAs cannot be ordered offline, the manifest records `B`, which makes the direction attributable without network:

| State | Meaning | Severity |
|---|---|---|
| `R == S` | consistent | none |
| `S == B`, `R != B` | baseline advanced by the watcher; snapshot awaits refresh | warning `SNAPSHOT_BEHIND_BASELINE` |
| `R == B`, `S != B` | snapshot was written at something other than the baseline (old data or tampering) | error `SNAPSHOT_AHEAD_OF_BASELINE` |
| `R != S`, `R != B`, `S != B` | inconsistent record | error `SNAPSHOT_MISMATCH` |

### Data flow

```text
upstream-sources.json (R)  --vendor at R-->  vendor/upstream/<repo>/ + vendor-manifest.json (S = B = R)
        |                                              |
        |  check-upstream (watch)                      |  build_skills
        v                                              v
UPSTREAM_DIGEST.md --> human review --> --sync-seen  build/compiled/<component>.md
        |                                              |
        |  R := HEAD (snapshot now lags)               v
        +----------------> adoption_check <---- stamped local_files --> release-manifest.json
                                |
                     warn lag / error ahead
```

### Component changes

1. `scripts/vendor_upstream.py` (Modify)
   * Un-cloned path: use `R` for the tarball SHA. If `R` is empty, skip with `baseline not anchored`; if the fetch fails, skip with the reason and keep the existing snapshot. Never fall back to `probe_remote_head()`.
   * Read the license from the pinned tree after extraction (`find_license_file` + `detect_license`) instead of querying the live repository.
   * Record `baseline_sha: R` in each vendored manifest entry.
   * Keep the assertion that the registry is unchanged (exit 3).
2. `scripts/adoption_check.py` (Modify)
   * Replace the direction-blind `SNAPSHOT_STALE` warning with the four-state rule from the Invariant table, keyed on `baseline_sha`:
     `SNAPSHOT_MATCHES_BASELINE` (`R == S == B`, nothing), `SNAPSHOT_BEHIND_BASELINE` (`S == B`, `R != B`, WARN), `SNAPSHOT_AHEAD_OF_BASELINE` (`R == B`, `S != B`, ERROR), `SNAPSHOT_MISMATCH` (all differ, ERROR).
   * Keep `skipped` entries exempt (manifest SHA is not an audit copy for them).
   * `--strict` exits `1` on any ERROR state; WARN states are reported but allowed.
3. `scripts/build_skills.py` (Modify)
   * Use the manifest `sha` (bytes actually read from `vendor/upstream/`) for the component's origin/source SHA instead of `last_seen_sha`.
   * Flag a mismatch between manifest `sha` and registry `last_seen_sha` by adding `"sha_mismatch": true` to the component build record and emitting a stderr warning; the build does not abort.
4. `skills/allrounder-workflow/bin/allrounder.py` (Modify)
   * `_get_filtered_files()`: pass `SKIP_DIRS` globs to `rg` so both branches skip the same directories; return filesystem order as-is (rg branch) or sorted (fallback). Do not sort inside `_get_filtered_files()` itself.
   * Hash at the consumer with `sorted(_get_filtered_files())` so both branches share one canonical order.
   * Record unreadable files in the fingerprint output and hash each as `UNREADABLE:<errno>` like the git branch, instead of silently swallowing `OSError`.
5. `workflows/allrounder/upstream-sources.json` + `skills/allrounder-workflow/upstream-sources.json` (Modify)
   * Advance `last_seen_sha` to the snapshot SHA (`658a9d0f`, `d4a12c91b4b9`) and set `last_checked` to `2026-12-13` for `ayghri/i-have-adhd` (#37) and `elementalsouls/Claude-BugHunter` (#39). `etag` stays empty. One mirror is edited, copied over the other to stay byte-identical.
6. `vendor/upstream/` (Modify)
   * Re-pin `DeadInternetStudios/100x-engineer-skill` to its baseline `db57003588b2` using the fixed snapshotter, so the watcher reports its 39-file adopted delta as a normal `UPDATE_WORTHWHILE`.
   * Refresh the manifest entry: `sha` = baseline SHA, `baseline_sha` = baseline SHA, `vendored_at` = current date, `file list` = relative paths under `vendor/upstream/<repo>/`, `blob_sha1` = git-blob SHA-1 (`git_blob_sha1`, `vendor_upstream.py:91`), rewritten atomically into `vendor-manifest.json`.
7. `workflows/allrounder/tests/test_update_system.py`, `test_adoption_check.py`, `test_allrounder.py` (Modify)
   * Snapshotter uses the baseline and never probes HEAD; failed baseline fetch skips without touching the snapshot; license read from the pinned tree.
   * Four-state adoption findings, including `baseline_sha` attribution.
   * Non-git determinism: two fingerprints over the same tree are equal; the existing receipt test asserts `vcs == "none"` and its false git comments are corrected.
8. `docs/08-upstream-source-integration.md`, `docs/11-adoption-protocol.md`, `CONTEXT_LEDGER.md` (Modify)
   * Document the derived-copy rule, the four states, and the review-then-sync-then-refresh order.

### Critical User Journeys

**CUJ 1 - Refresh a source after review:** Given a synced baseline `R'` and a snapshot at `R`, when the maintainer re-runs the snapshotter, then it vendors at `R'`, the manifest records `B = R'`, and `adoption_check` returns to zero warnings.

**CUJ 2 - Non-git proof receipt:** Given a non-git workspace, when `prove-run` records a receipt and `check-gate` runs immediately after, then the fingerprint digest is identical and no `RECEIPT_STALE` is reported.

**CUJ 3 - Reconcile the current data:** Given the three divergent entries, when the hybrid reconciliation runs, then the two clean baselines advance, 100x is re-pinned at its baseline, and `adoption_check --strict` exits 0.

### Rollout and Rollback

* One-time effect: every existing non-git receipt becomes stale once and must be re-run; git workspaces are unaffected.
* Re-pinning 100x changes its component hashes; rebuild with `install-allrounder.py --build-manifest` and re-export.
* Rollback: revert the registry mirror edit, restore the previous 100x snapshot and manifest entry from git, rebuild the release manifest.
* Network is needed once for the 100x re-pin; if the baseline tarball is unavailable, stop and report instead of falling back to HEAD.

## Alternatives Considered

### Alternative A: Re-pin all three snapshots to their registry baselines (S := R)

* **Pros**: Uniform rule across all entries; no review burden; snapshot cannot assert newer content; direction check trivially passes.
* **Cons**: Discards newer, hash-verifiable audited snapshot content that `NOTICE.md`, attribution sections, and `build_skills.py` content hashes point at; requires re-downloading three tarballs; 100x's 12 `.mjs` changes (not vendored today) lose their audit anchor because `.mjs` is outside `INCLUDE_EXTS`.
* **Reason for Rejection**: The snapshot is the audited artifact; downgrading it to an older baseline discards evidence without a review of what is lost. Selected hybrid (advance 2 baselines, re-pin 100x only) instead.

### Alternative B: `check-upstream --sync-seen` to current HEAD, then re-vendor (R := HEAD, S := HEAD)

* **Pros**: Single mechanical command; registry and manifest agree at HEAD.
* **Cons**: HEAD is already past the snapshot for 2 of the 3 repos, so it absorbs unreviewed changes silently; recreates `S > R` drift in the opposite direction; `--sync-seen` resets `last_full_audit` even for filtered runs, delaying re-detection by up to 30 days; 100x's delta is buried without a review record.
* **Reason for Rejection**: Violates the invariant that a snapshot run must never advance the baseline; the watcher baseline must be reviewed before it moves to HEAD.

### Alternative C: Direction-aware warning split (BASELINE_BEHIND_SNAPSHOT vs SNAPSHOT_BEHIND_BASELINE)

* **Pros**: One warning no longer means two opposite situations; maintainer knows which way to act.
* **Cons**: More states to maintain; still warning-only unless `--strict` is wired into `check-workspace.sh`.
* **Reason for Rejection**: Not rejected — adopted as the `adoption_check.py` four-state rule, scoped as an optional improvement alongside the baseline invariants.

### Alternative D: Per-file digest accumulation instead of sorting

* **Pros**: Structurally order-independent regardless of enumerator divergence.
* **Cons**: More code for the same measured failure; sorting fixes the failing test.
* **Reason for Rejection**: Deferred as an accepted limit unless a later failure requires structural order-independence.

### Alternative E: Add `git init` to `test_prove_run_redaction_lane0_and_receipt_gates`

* **Pros**: Makes the test's `git add`/`git commit` calls actually exercise git behavior.
* **Cons**: Hides the real product defect (nondeterministic non-git enumeration order); the comment claims git behavior the test never exercises.
* **Reason for Rejection**: Keep the test non-git; fix the comments and add a direct determinism test instead.

## Non-Functional Requirements

* **Determinism**: `_compute_workspace_fingerprint()` must return identical `tree_digest` for identical workspace bytes across runs and enumeration-order permutations.
* **Offline operability**: The snapshotter must not probe network for `last_seen_sha`; an unavailable baseline tarball skips with a recorded reason rather than falling back to HEAD.
* **Safety**: `adoption_check --strict` must fail (nonzero exit) on `SNAPSHOT_AHEAD_OF_BASELINE` / `SNAPSHOT_MISMATCH`, never silently accept unreviewed snapshot content.
* **Rollback**: A single `git revert` of the registry mirror edit restores prior state; rebuild the release manifest.

## Additional Resources

* `docs/08-upstream-source-integration.md` — `last_seen_sha` semantics (§3.1), vendored check (§11), SHA difference FAQ (§16)
* `docs/11-adoption-protocol.md` — adoption gates S0–S8, staleness description (§8)
* `.egm/provenance-drift-and-fingerprint/concepts_brief.md` — merged Goldfish brainstorm findings
* `vendor/upstream/vendor-manifest.json` — current snapshot identity for all 40 sources
* `workflows/allrounder/upstream-sources.json` and `skills/allrounder-workflow/upstream-sources.json` — registry mirrors (byte-identical)

## Future Improvements

* **Skipped-entry drift policy**: extend the SHA comparison outside the `status == "vendored"` branch so `unslop` and `plannotator` report direction-aware findings too.
* **`--strict` in the always-on gate**: run `adoption_check.py --strict` in `check-workspace.sh` and the pre-commit hook so the warning cannot recur silently.
* **Enumerator unification**: align `SKIP_DIRS` and hidden-file handling between the `rg` and `os.walk` branches; record unreadable files consistently.
* **Receipt-format migration**: add per-file digest accumulation if a future non-git failure survives sorting.

## Detailed Implementation Plan

### Target Files to Create/Modify

#### 1. `scripts/vendor_upstream.py` (Modify)

* **Type / Scope**: Python script — snapshotter for upstream source vendoring.
* **Proposed Changes**:
  - Un-cloned path (`plan_source()`): resolve the tarball SHA from `last_seen_sha` (R), not `probe_remote_head()`. If `last_seen_sha` is empty, set `entry["skip_reason"] = "baseline not anchored"`, mark `status: "skipped"`, and continue to other entries (exit 0). If `_fetch_tarball(source, R, tmp_dir)` fails, record the reason in `entry["skip_reason"]`, keep the existing snapshot untouched, continue (exit 0). Never fall back to remote HEAD.
  - After extraction, read the license from the pinned tree via `find_license_file(tree_path)` (returns `Path | None`, `vendor_upstream.py:132`) then `detect_license(text)` (returns `str`, `vendor_upstream.py:98`); when no license file exists, record `license: "Unknown"` and continue rather than calling the live GitHub API (`_github_license`).
  - Record `baseline_sha: R` in each vendored manifest entry so `adoption_check` can attribute direction offline.
  - Preserve the registry-immutability assertion (exit 3 if the registry is touched).

#### 2. `scripts/adoption_check.py` (Modify)

* **Type / Scope**: Python script — adoption registry consistency gate.
* **Proposed Changes**:
  - Read each vendored manifest entry's `baseline_sha` (the baseline the snapshot was taken from) and compare it against registry `last_seen_sha` (R) and manifest `sha` (S):
    * `SNAPSHOT_MATCHES_BASELINE`: `R == S == B` — consistent, nothing emitted.
    * `SNAPSHOT_BEHIND_BASELINE`: `S == B`, `R != B` — watcher advanced the baseline since the snapshot was taken; snapshot awaits refresh. Emit `WARN`, state `SNAPSHOT_BEHIND_BASELINE`.
    * `SNAPSHOT_AHEAD_OF_BASELINE`: `R == B`, `S != B` — snapshot was written at a commit newer than the reviewed baseline (unreviewed content). Emit `ERROR`, state `SNAPSHOT_AHEAD_OF_BASELINE`.
    * `SNAPSHOT_MISMATCH`: `R != S`, `R != B`, `S != B` — inconsistent record. Emit `ERROR`, state `SNAPSHOT_MISMATCH`.
  - Keep `skipped` entries exempt (manifest SHA is not an audit copy for them).
  - `--strict` exits `1` on any `ERROR` state; `WARN` states are allowed but reported.

#### 3. `scripts/build_skills.py` (Modify)

* **Type / Scope**: Python script — compiles adopted mechanisms into `build/compiled/`.
* **Proposed Changes**:
  - Use the manifest `sha` (the `sha` field of the matching `vendor-manifest.json` entry, i.e. the bytes actually read from `vendor/upstream/`) for the component's origin/source SHA in the build record (`origin_sha` field) instead of `last_seen_sha`.
  - Flag a mismatch between manifest `sha` and registry `last_seen_sha` by adding `"sha_mismatch": true` to the component build record and emitting a stderr warning; the build does not abort on mismatch.

#### 4. `skills/allrounder-workflow/bin/allrounder.py` (Modify)

* **Type / Scope**: Python module — workspace fingerprint for proof receipts.
* **Proposed Changes**:
  - `_get_filtered_files()`: pass `SKIP_DIRS` globs to `rg` (`--glob "!<dir>"` per entry) so both branches skip the same directories; return filesystem order as-is (rg branch) or sorted (fallback). Do not sort inside `_get_filtered_files()` itself.
  - Consumer: hash with `sorted(_get_filtered_files())` so both branches share one canonical order.
  - Record unreadable files in the fingerprint output and hash each as `UNREADABLE:<errno>` like the git branch, instead of silently swallowing `OSError` with `pass`.

#### 5. `workflows/allrounder/upstream-sources.json` + `skills/allrounder-workflow/upstream-sources.json` (Modify)

* **Type / Scope**: JSON — registry mirrors, must stay byte-identical.
* **Proposed Changes**:
  - `ayghri/i-have-adhd` (#37) and `elementalsouls/Claude-BugHunter` (#39): advance `last_seen_sha` to the snapshot SHA (`658a9d0f`, `d4a12c91b4b9`) and set `last_checked` to `2026-12-13` (date format `YYYY-MM-DD`, matching existing entries); `etag` stays empty.
  - `DeadInternetStudios/100x-engineer-skill` (#36): do not advance its baseline here (it is re-pinned instead, item 6).
  - Edit one mirror, copy over the other to keep them byte-identical.

#### 6. `vendor/upstream/` (Modify)

* **Type / Scope**: Vendored snapshots + `vendor-manifest.json`.
* **Proposed Changes**:
  - Re-pin `DeadInternetStudios/100x-engineer-skill` to its baseline `db57003588b2` using the fixed snapshotter, so the watcher reports its 39-file adopted delta as a normal `UPDATE_WORTHWHILE`.
  - Refresh the manifest entry: `sha` = baseline SHA, `baseline_sha` = baseline SHA, `vendored_at` = current date, `file list` = relative paths under `vendor/upstream/<repo>/`, `blob_sha1` = git-blob SHA-1 (`git_blob_sha1`, `vendor_upstream.py:91`), rewritten atomically into `vendor-manifest.json`.

#### 7. `workflows/allrounder/tests/test_update_system.py`, `test_adoption_check.py`, `test_allrounder.py` (Modify)

* **Type / Scope**: Python unit tests.
* **Proposed Changes**:
  - `test_update_system.py` (snapshotter): add `test_vendor_at_baseline_not_head` — given a source whose remote HEAD differs from `last_seen_sha`, call `plan_source()` with network enabled and assert `entry["sha"] == source["last_seen_sha"]` and `entry["baseline_sha"] == source["last_seen_sha"]` and `entry["status"] == "vendored`; add `test_vendor_empty_baseline_skips` — given `last_seen_sha == ""`, assert `entry["status"] == "skipped"` and `"baseline not anchored"` in `entry["skip_reason"]`; add `test_vendor_failed_fetch_keeps_snapshot` — mock `_fetch_tarball` to return False, assert the existing manifest entry is unchanged and `entry["skip_reason"]` records the fetch failure.
  - `test_adoption_check.py` (gate): add `test_state_ahead_of_baseline` — manifest `sha` != `baseline_sha`, `last_seen_sha == baseline_sha`, assert a `SNAPSHOT_AHEAD_OF_BASELINE` ERROR finding; add `test_state_behind_baseline` — manifest `sha == baseline_sha`, `last_seen_sha != baseline_sha`, assert a `SNAPSHOT_BEHIND_BASELINE` WARN finding; add `test_state_mismatch` — all three SHAs differ, assert `SNAPSHOT_MISMATCH` ERROR finding; add `test_state_matches` — all three equal, assert no finding; add `test_strict_exits_one_on_error` — run `adoption_check --strict` with one ERROR state, assert exit code 1.
  - `test_allrounder.py` (fingerprint): add `test_non_git_fingerprint_deterministic` — given a non-git temp tree, call `_compute_workspace_fingerprint()` twice over identical bytes, assert both `tree_digest` values equal; add `test_non_git_records_unreadable` — add an unreadable file to the non-git tree, assert `unreadable` contains it (fail closed, not silently skipped).

#### 8. `docs/08-upstream-source-integration.md`, `docs/11-adoption-protocol.md`, `CONTEXT_LEDGER.md` (Modify)

* **Type / Scope**: Markdown docs.
* **Proposed Changes**:
  - Document the derived-copy rule, the four states, and the review-then-sync-then-refresh order.

### Verification Plan

* **Unit Tests**: `python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py' -v` full unit suite (including the three test files above).
* **Gate**: `python3 scripts/adoption_check.py --root . --strict` exits 0 with zero warnings.
* **Workspace Check**: `./scripts/check-workspace.sh` green.
* **Determinism**: 8 fingerprint runs over an unchanged non-git tree produce one digest; the failing receipt test passes deterministically.
* **Release Manifest**: rebuilt after registry/vendor changes; re-exported via `scripts/export_plugin_repo.py`.
* **Static Analysis**: `python3 -m py_compile` on each modified Python file (no project linter is configured).

-------------------------------------------------------------------------------

*Drafted with EGM*


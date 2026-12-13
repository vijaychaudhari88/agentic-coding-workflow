# Provenance Reconciliation and Deterministic Workspace Fingerprint

* **Author:** Vijay Chaudhari
* **Date:** 2026-12-12

## Overview

Two defects share one theme: state that should be canonical is not. The adoption registry says one commit, the vendored snapshot says another, and the proof-receipt fingerprint depends on the order in which the file walker happens to list files. The first is provenance bookkeeping; the second is a real nondeterminism that makes a passing workflow look stale.

Merged from seven Goldfish brainstorm lenses (`egm-design`, `egm-zoom-out`, `egm-codebase-details`, `egm-implementation-readiness`, `egm-comprehension`, `egm-structural`, `egm-inventive-catalyst`).

## Analysis

### Problem 1: registry baseline vs vendored snapshot

- **Confirmed facts.** `adoption_check.py` warns `SNAPSHOT_STALE` for 3 repos (100x-engineer-skill, i-have-adhd, Claude-BugHunter): registry `last_seen_sha` from 2026-12-08, snapshot SHAs from 2026-12-11. All three are fast-forwards from the baseline. Both registry mirrors are currently byte-identical.
- **The snapshot is the only audited artifact.** The registry values came from a mechanical `BASELINE_ANCHORED` sync, not a review. The snapshot is what `NOTICE.md`, the attribution sections, and `build_skills.py` content hashes point at. The docs themselves call `last_seen_sha` a watch baseline, not a snapshot identity.
- **The documented field meaning conflicts with advancing it.** `docs/08` defines `last_seen_sha` as "the commit the watcher last reviewed". Hand-pinning it to the snapshot SHA redefines the field. The sanctioned writer, `check-upstream --sync-seen`, writes remote HEAD, not the snapshot SHA, and HEAD has already moved past the snapshot for 2 of the 3 repos - so syncing now would recreate the mismatch in the opposite direction.
- **The drift has a generator.** For network-only repos, `vendor_upstream.py plan_source()` snapshots `probe_remote_head()`, never `last_seen_sha`, while the local-clone path refuses exactly that mismatch. Re-vendoring recreates the warning.
- **The 100x signal is real.** Using the project's own pattern matcher, 39 changed files fall under 100x's adopted paths; 27 of them are actually in the snapshot (the 12 changed `lib/*.mjs` are not vendored - `.mjs` is outside the extension allowlist). The other two repos changed nothing adopted. Advancing 100x's baseline without a recorded review permanently hides that delta.
- **Mechanics.** `check-gate` compares mirrors byte-for-byte; `adoption_check` compares parsed JSON. A partial edit that changes `last_seen_sha` but not `last_checked` (or leaves a stale `etag`) can mislead the watcher's 304 path. The release manifest must be rebuilt because the mirror is a shipped file. `--strict` is never run by the workspace gate today, so "warning disappears" is not a done condition by itself.

### Problem 2: nondeterministic non-git fingerprint

- **Confirmed root cause.** `_get_filtered_files()` returns raw `rg --files` order; `rg` traverses in parallel, so the digest changes across runs over an unchanged tree (independently reproduced: 8 runs, 8 distinct digests). The git branch already sorts, and the `os.walk` fallback already sorts.
- **Minimal fix.** Sort at the consumer (`for rel in sorted(_get_filtered_files())`), which covers both branches with one line, or sort inside the rg branch. No new abstraction.
- **The existing test is the regression test, but it is misleading.** It calls `git add`/`git commit` without `git init`, so those calls fail silently and its comments claim git behavior the test never exercises. Adding `git init` would hide the real product nondeterminism; keep it non-git and fix the comments.
- **One-time cost.** Every existing non-git receipt becomes stale once and must be re-run. Git workspaces are unaffected.
- **Known limits not fixed by sorting.** The rg branch ignores `SKIP_DIRS` and skips hidden files; the fallback honors `SKIP_DIRS` and includes hidden files. Unreadable files are silently skipped in the non-git path while the git path records them. `RECEIPT_STALE` does not say which digest changed.

## Goals vs. Non-Goals

* **In-Scope Goals:**
  - `adoption_check.py --strict` exits 0 with zero warnings.
  - Registry mirrors byte-identical and each of the 3 entries equal to its snapshot SHA.
  - A recorded per-repo review disposition, including the 100x adopted-path delta.
  - `test_prove_run_redaction_lane0_and_receipt_gates` green deterministically, plus a direct non-git determinism test.
  - Full unit suite and `check-workspace.sh` green; release manifest rebuilt.
* **Out-of-Scope Non-Goals:**
  - A new reconciliation script, or making `vendor_upstream.py` write the registry.
  - Re-pinning snapshots back to the baseline.
  - Full enumerator unification or receipt-format migration (scoped as accepted limits unless requested).
  - The skipped-entry drift for `unslop` and `plannotator` (same warning is hidden by the skipped-status check; separate decision).

## Alternatives Weighed

- **Re-pin snapshots to the registry baseline:** rejected. The network path ignores the baseline and there is no `--sha` flag; it would discard the newer audited content.
- **`--sync-seen` to current HEAD, then re-vendor:** rejected. HEAD is already past the snapshot for 2 repos; this absorbs unreviewed changes and recreates the mismatch.
- **Direction-aware warning split (`BASELINE_BEHIND_SNAPSHOT` vs `SNAPSHOT_BEHIND_BASELINE`):** kept as an optional improvement so one warning stops meaning two opposite situations.
- **Per-file digest accumulation instead of a plain sort:** deferred. Structurally order-independent, but more code; sort is enough for the measured failure.
- **Adding `git init` to the failing test:** rejected. It would hide a real product defect.

## Key Decisions & Staging for Next Steps

1. **Field invariant (decided): Option B.** `last_seen_sha` remains the authoritative watch baseline; the vendor snapshot is a derived audit copy that must be taken at the baseline. A snapshot may lag the baseline; a snapshot ahead of the baseline is an unreviewed state, not an identity. Consequences to design:
   - `vendor_upstream.py` pins un-cloned tarballs to `last_seen_sha`; if it is missing or unfetchable, skip with a recorded reason - never fall back to HEAD.
   - License detection reads the pinned tree, not the live repository.
   - `adoption_check.py` becomes direction-aware: snapshot behind baseline = warning; snapshot ahead = error.
   - `build_skills.py` asserts baseline == snapshot (or uses the manifest SHA for `origin.sha`).
   - Registry stays the single writer's input: `vendor_upstream.py` still never edits it.
   - `docs/08`, `docs/11`, and `.egm/upstream-source-adoption/design.md` are updated to state the derived-copy semantics.
2. **Current three repos:** either re-pin their snapshots to the baseline, or review 100x's adopted delta and then advance the baselines. i-have-adhd and BugHunter changed no adopted paths; 100x has 39 adopted-path files, 12 of which the snapshot cannot contain.
3. **Fingerprint scope:** sort at the consumer; decide whether to also record the known rg/fallback divergence as an accepted limit or fix the enumerator.
4. **Edit mechanics:** registry edits are made in one mirror, copied over the other, with `last_seen_sha` and `last_checked` set together; release manifest rebuilt.
5. Then: `/egm-draft` → Goldfish design review → approval → implement.

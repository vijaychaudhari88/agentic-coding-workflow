# Upstream Source Adoption (One-Time Snapshot)

* **Author:** Vijay Chaudhari
* **Date:** 2026-12-10

## Overview

Copy specific upstream source files from all 40 tracked repositories in `upstream-sources.json` into the `allrounder-workflow-plugins` repository as a one-time snapshot. Update the update mechanism (`upstream_watch.py` and `install-allrounder.py`) to support fetching changed files via GitHub API without full repository clones. Rebuild manifests after adoption.

## Analysis

### Current State
- 40 upstream repositories tracked in `upstream-sources.json` with `adopted[*].mechanism`, `upstream_paths`, and `local_files`
- Only metadata/attribution stored — no actual upstream source code copied
- `upstream_watch.py` monitors upstream via `git ls-remote` + GitHub compare API
- `install-allrounder.py --update` delta-updates installed plugins from `release-manifest.json`

### Target State (One-Time Snapshot)
- Copy adopted source files from each of the 40 repos into plugin repo under `skills/upstream/<repo-name>/`
- Preserve upstream directory structure for traceability
- Update `upstream-sources.json` to mark adopted files as "vendored" with local paths
- Modify `upstream_watch.py` to detect upstream changes to vendored files and report them (but not auto-sync)
- Modify `install-allrounder.py` to include vendored files in `release-manifest.json`
- One-time operation — no periodic auto-sync; manual re-run for updates

### Key Decisions
1. **All 40 repos** — not just tier-1
2. **One-time snapshot** — no automated periodic sync
3. **File selection** — use `adopted[*].upstream_paths` patterns to determine what to copy
4. **Storage layout** — `skills/upstream/<repo-name>/` mirroring upstream structure
5. **License handling** — copy LICENSE files, preserve headers, document in NOTICE

## Goals vs. Non-Goals

### In-Scope Goals
- Copy adopted source files from all 40 upstream repos into plugin repo
- Preserve upstream directory structure under `skills/upstream/`
- Update `upstream_watch.py` to track vendored files
- Update `install-allrounder.py --build-manifest` to include vendored files
- Update `release-manifest.json` with SHA-256 of vendored files
- Add NOTICE file with license attributions

### Out-of-Scope Non-Goals
- Automated periodic sync/updates from upstream
- Full repository clones at install time
- Dependency management (no package.json, Cargo.toml, etc.)
- Runtime fetching of upstream source
- Conflict resolution for overlapping upstream files

## Alternatives Weighed

- **Option B (Periodic sync)**: Rejected — adds complexity, scheduling, conflict resolution
- **Option C (Hybrid)**: Rejected — user explicitly chose Option A
- **Tier-1 only**: Rejected — user wants all 40 repos

## Key Decisions & Staging for Next Steps

1. Create `skills/upstream/` directory structure
2. For each of 40 repos: fetch files matching `adopted[*].upstream_paths` via GitHub API
3. Write files to `skills/upstream/<repo-name>/` preserving paths
4. Copy LICENSE files from each repo
5. Generate NOTICE file aggregating all licenses
6. Update `upstream-sources.json` with `vendored: true` and `local_vendor_path`
7. Modify `upstream_watch.py` to report on vendored file changes
8. Modify `install-allrounder.py build_release_manifest` to include upstream/ files
9. Rebuild `release-manifest.json`
10. Test install flow with vendored files
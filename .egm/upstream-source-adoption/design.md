# Upstream Source Adoption Design

* **Author:** Vijay Chaudhari
* **Date:** 2026-12-10
* **Status:** Draft 2 (after Goldfish review round 1)
* **Review record:** `.egm/upstream-source-adoption/review_report_round1.md`

## Problem Statement

The plugin's provenance model tracks 40 upstream repositories in `upstream-sources.json`, but keeps no local copy of the source it adopted. Consequences:

1. `upstream_watch.py` can only say "some file matching your patterns changed upstream" with no local baseline to diff against.
2. Users cannot audit the original mechanism offline; they must trust a metadata reference.
3. If an upstream repo is deleted or rewritten, the provenance record points at nothing.

Goal: a pinned, verifiable, one-time snapshot of the adopted source, plus a watch that reports when the snapshot goes stale. Not a runtime dependency, not a periodic auto-sync.

## Decision Summary

| # | Decision |
|---|----------|
| 1 | Snapshot only repos whose license is on the allowlist; skip the rest with a recorded reason |
| 2 | Store under `vendor/upstream/<owner>__<repo>/` at repo root, outside the skills surface |
| 3 | Copy from the 33 local clones in `temp_repos/`; for the 7 un-cloned repos, fetch one pinned-SHA tarball, never a clone |
| 4 | Select files by extension allowlist + exclusion rules + size cap; record the resolved list in the manifest, not the registry |
| 5 | Snapshot identity lives in `vendor/upstream/vendor-manifest.json` (SHA, per-file map, blob hashes); `upstream-sources.json` is untouched |
| 6 | Extend `upstream_watch.py` with a `VENDORED_UPDATE` verdict that reads the vendor manifest |
| 7 | Re-run is idempotent and SHA-pinned: `scripts/vendor_upstream.py --update <repo>` |
| 8 | `vendor/` is not exported to the plugin repo by default; it is an audit artifact |

## License Policy

Allowlist: MIT, Apache-2.0, BSD-2/3-Clause, ISC, CC0-1.0.

Preliminary scan of the 33 local clones (first LICENSE file, to be confirmed per repo):

- Vendorable: 24 (23 MIT/Apache/BSD + 1 CC0)
- Skip: 9
  - No license (all rights reserved): `babyagi`, `plugins` (cursor)
  - Proprietary / custom terms: `claude-code` (Anthropic), `dify` (modified Apache), `langfuse` (ClickHouse), `Flowise` (custom)
  - Non-commercial / share-alike: `awesome-ai-agents` (CC BY-NC-SA)
  - Non-compete: `gpt-pilot` (FSL)
  - Attribution only: `autogen` (root LICENSE is CC-BY-4.0; confirm whether code is MIT before including)
- Unknown (not cloned): the 7 external repos are checked via the GitHub license API before any fetch; failure to determine a license means skip.

Skipped repos stay in `upstream-sources.json` as references. The skip reason is recorded in the vendor manifest. Copying a repo's LICENSE into a NOTICE does not cure an incompatible license, so no exceptions without an explicit user decision.

## Storage Layout

```
vendor/upstream/
  <owner>__<repo>/            # namespaced, collision-free, case-safe
    LICENSE                    # copied verbatim
    <upstream paths...>
  vendor-manifest.json         # snapshot identity
  NOTICE.md                    # generated attribution
```

Rationale: `.claude-plugin/plugin.json` declares `"skills": "./skills/"`, so anything under `skills/` is loaded as a skill by harnesses. `build_release_manifest` also only ships `allrounder-*`/`token-economy`, so a `skills/upstream/` tree would silently not ship while still polluting the skills surface. `vendor/` avoids both problems.

## Source of Bytes

- 33 cloned repos: read from `temp_repos/<name>` after verifying the checkout's HEAD against `last_seen_sha` (mismatch: report and skip, do not silently copy a different revision).
- 7 un-cloned repos (`multica-ai/andrej-karpathy-skills`, `heydamir/unslop`, `DeadInternetStudios/100x-engineer-skill`, `ayghri/i-have-adhd`, `RinDig/icm-architect`, `elementalsouls/Claude-BugHunter`, `backnotprop/plannotator`): download the tarball for one pinned SHA (`codeload.github.com/<repo>/tar.gz/<sha>`), extract only matching files. One request per repo. `GITHUB_TOKEN` optional but documented; on rate limit, skip with a report and retry on the next run.
- Never: `git clone`, per-file API calls, unpinned branches.

## File Selection

Include (extension allowlist): `.md`, `.txt`, `.py`, `.ts`, `.tsx`, `.js`, `.jsx`, `.json`, `.toml`, `.yaml`, `.yml`, `.sh`, `.sql`, `.css`.

Exclude always: binaries/media (`png`, `jpg`, `gif`, `webp`, `pdf`, `woff*`, `mp4`, `wasm`, `zip`, `gz`), lockfiles (`package-lock.json`, `pnpm-lock.yaml`, `poetry.lock`, `Cargo.lock`, `uv.lock`, `yarn.lock`), `node_modules/`, `dist/`, `build/`, `tests/`, `fixtures/`, `testdata/`, `.git/`, VCS metadata files (`.gitignore`, `.gitattributes`, `.gitmodules`; a nested `.gitignore` would otherwise silently exclude snapshot files from the commit), minified files (`*.min.*`), files > 256 KB, symlinks (mode 120000) and submodule entries (skipped with a recorded note).

Dry-run first: `scripts/vendor_upstream.py --dry-run` reports per repo: license verdict, matched files, total bytes. The run aborts if the total exceeds the snapshot budget (5,000 files / 20 MB). Glob semantics reuse `fnmatch` exactly as `upstream_watch.py:_pattern_matches` does, so selection and watch always agree.

Caveat: `adopted[*].upstream_paths` exists to filter compare diffs, not to enumerate files; patterns like `openhands/runtime/**` over-match whole frameworks. The extension allowlist, directory exclusions, and budget cap bound the damage, and the resolved per-file list recorded in the vendor manifest is the authoritative record of what was actually taken.

## Vendor Manifest Schema

`vendor/upstream/vendor-manifest.json`:

```json
{
  "schema_version": "1.0.0",
  "generated_at": "2026-12-10T00:00:00Z",
  "sources": [
    {
      "id": 1,
      "repo": "addyosmani/agent-skills",
      "sha": "57d90c8b...",
      "vendored_at": "2026-12-10",
      "license": "MIT",
      "status": "vendored",
      "skip_reason": null,
      "files": [
        {"upstream_path": "skills/foo/SKILL.md", "local_path": "vendor/upstream/addyosmani__agent-skills/skills/foo/SKILL.md", "blob_sha1": "abc..."}
      ]
    }
  ]
}
```

`upstream-sources.json` keeps its current schema (no `vendored` field, no migration, no mirror drift between its two copies). Snapshot identity lives only in the vendor manifest.

## Update Mechanism (`upstream_watch.py`)

Extend the existing check, do not write a second watcher:

- Load `vendor-manifest.json` if present.
- After the existing compare-diff step, when changed files match an entry in a repo's vendored `files[].upstream_path`, emit verdict `VENDORED_UPDATE` and list `repo, upstream_path, local_path` in a "Vendored Updates" section of `UPSTREAM_DIGEST.md`.
- Guard the 300-file compare API limit: if the diff is truncated, report `VENDORED_UPDATE (truncated, inspect manually)` instead of silently missing changes.
- `sync_seen` may still advance `last_seen_sha`; the vendored baseline is the manifest `sha`, so a stale snapshot keeps being reported until `scripts/vendor_upstream.py --update <repo>` refreshes it.
- No auto-sync, no writes to `vendor/` from the watch.

## Re-run Path

`scripts/vendor_upstream.py --update <repo|all>`: resolves the current SHA, re-applies license and selection rules, writes files atomically (temp dir, verify, swap), prunes files deleted upstream, updates the manifest entry. Two runs on the same SHA produce identical output.

## Packaging and Export

`scripts/export_plugin_repo.py` does not copy `vendor/` by default. `install-allrounder.py`, `build_release_manifest`, and `_map_manifest_dest` are unchanged: vendored files are never installed. If distribution is ever wanted, it is a separate opt-in export flag with its own review.

NOTICE.md lives at `vendor/upstream/NOTICE.md` and ships only if `vendor/` is ever exported.

## Gate and Audit Integration

`vendor/` is not automatically skipped by the quality gates: `check-gate` walks the pack root with its own `SKIP_DIRS`, and `stub-audit.py` has `SKIP_PREFIXES`/`SKIP_TOP_DIRS` that do not include it. Upstream trees contain stub markers, foreign `SKILL.md` frontmatter, and fake credentials in fixtures, so the gates would fail on day one. Required changes:

- Add `vendor` to `SKIP_DIRS` in `skills/allrounder-workflow/bin/allrounder.py` (`run_check_gate`).
- Add `vendor/` to `SKIP_PREFIXES` and `vendor` to `SKIP_TOP_DIRS` in `scripts/stub-audit.py`.
- Add `vendor/` to `.ignore`, `.agentignore`, `.graphifyignore`.

No plugin version bump is needed: `vendor/` is neither exported nor installed, so the distributed content is unchanged.

## Docs to Update

- `skills/allrounder-workflow/commands/README.md` (currently says "37 upstream repos")
- `skills/allrounder-workflow/commands/allrounder-update.md` (says 40)
- `skills/allrounder-setup/SKILL.md` and `skills/allrounder-workflow/SKILL.md` (upstream tracking sections)

## Tests (`workflows/allrounder/tests/test_update_system.py`)

- Snapshot idempotency: two runs on one SHA produce identical trees and manifest.
- Watch verdict: a vendored path changed in the compare diff yields `VENDORED_UPDATE`; an unrelated path does not.
- License gate: an unlicensed fixture repo is skipped with a reason.
- Selection: binary/lockfile/oversize exclusions applied; `_pattern_matches` parity between vendor script and watch.
- Prune: a file deleted upstream is removed on `--update`.
- Path safety: no writes outside `vendor/upstream/` (traversal rejection).
- Registry untouched: `upstream-sources.json` byte-identical after a vendoring run.

## Risks and Mitigations

| Risk | Mitigation |
|------|------------|
| License misclassification | Per-repo audit before copy; allowlist only; skip on doubt |
| Snapshot bloat | Dry-run counts, extension allowlist, 256 KB file cap, 20 MB total budget |
| Rate limits on 7 external repos | One tarball per repo; skip and retry next run |
| Silent upstream truncation | Compare-API 300-file guard |
| Skills surface pollution | `vendor/` outside `skills/`; installer untouched |
| Registry drift | `upstream-sources.json` not modified at all |

## Accepted Trade-offs

- No automatic updates; the watch reports, a human re-runs `--update`.
- Vendored code is not executable in place (no dependency resolution); it is a reference snapshot, not a working copy.
- 9 local and possibly more external repos are excluded by license, so the snapshot is not "all 40" in fact, only all 40 that can legally be copied.
- `autogen` inclusion depends on confirming its code license.

## Open Questions

1. Should `vendor/` be part of the published plugin repo at all (audit artifact), or stays only in the source repo?
2. Is the 20 MB / 5,000 file budget right?
3. Should CC-BY (attribution-only, not NC) be added to the allowlist for docs-only repos?

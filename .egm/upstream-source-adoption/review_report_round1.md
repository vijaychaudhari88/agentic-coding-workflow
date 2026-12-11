# Consolidated Goldfish Review — Round 1 (concepts_brief.md)

Status: 9 of 9 reviewers reported. Consolidated findings below; all blockers were resolved or contested in `design.md` (Draft 2).

### T0. Vendored tree must not live under skills/ (Intermediate Zoom Out: Blocker; verified)
- `.claude-plugin/plugin.json` declares `"skills": "./skills/"` and `"license": "MIT"`. Anything under `skills/` is loaded as a skill by the harness, so 40 upstream trees with their own SKILL.md would inject foreign instructions into users' agent context.
- `build_release_manifest` (install-allrounder.py:270) only ships directories named `allrounder-*` or `token-economy`, so `skills/upstream/` would silently not be in the manifest anyway.
- Fix: store vendored source outside the skills surface, e.g. `vendor/upstream/<owner>-<repo>/` at repo root, shipped only as an explicit opt-in artifact (or not shipped at all).

## Findings by theme

### T1. Root problem not stated (Zoom Out: Blocker)
The doc never says why vendoring is needed (offline installs? distribution? avoiding clones at install?). State the root problem in one sentence.

### T2. License compliance (Zoom Out: Blocker; Design Critic: Blocker; Inventive Catalyst: Major)
- 40 repos = 40+ licenses; some may be copyleft; NOTICE alone is not enough.
- Evidence gathered: 2 local clones have no LICENSE file at all (babyagi, plugins/cursor); no license means all rights reserved, so those files cannot legally be vendored.
- Need: per-repo license classification before copying; permissive-only policy or an explicit exception list; machine-generated NOTICE/SPDX metadata.

### T3. Fetch mechanism / rate limits (Zoom Out: Major; Design Critic: Blocker; Inventive Catalyst: Major)
- GitHub API: 5000 req/h authenticated; one call per file is not viable.
- 33 of 40 repos are already cloned in `temp_repos/`; only 7 are not: multica-ai/andrej-karpathy-skills, heydamir/unslop, DeadInternetStudios/100x-engineer-skill, ayghri/i-have-adhd, RinDig/icm-architect, elementalsouls/Claude-BugHunter, backnotprop/plannotator.
- Fix: copy from local clones for the 33; use sparse/partial fetch (git archive or tarball of a pinned SHA) for the 7, never a full clone.

### T4. File selection brittleness and unbounded size (Zoom Out: Major; Design Critic: Blocker)
- Glob patterns (`skills/**`) can match thousands of files including tests, binaries, assets.
- Need: a dry-run mode that reports file count and total size per repo before writing; binary/large-file exclusion; explicit selection criteria.

### T5. Path conflicts / namespace (Zoom Out: Blocker; Design Critic: Blocker)
- Layout `skills/upstream/<repo-name>/` namespaces by repo, but `<repo-name>` collides for forks with the same name.
- Use `<org>-<repo>` as the directory name.
- Clarify that no file is ever written outside its repo namespace.

### T6. Mirror drift between the two upstream-sources.json copies (Design Critic: Major)
- `workflows/allrounder/upstream-sources.json` and `skills/allrounder-workflow/upstream-sources.json` are a mirror pair enforced by `allrounder.py check-gate` (mirror_pairs at allrounder.py:698).
- Every schema change must be applied to both files.

### T7. Verification of copied bytes (Design Critic: Major)
- No step compares copied files against the origin. Record blob SHA-1 / git hash per file and verify after copy.

### T8. upstream_watch.py scope (Zoom Out: Major; Design Critic: Major; Inventive Catalyst: Blocker)
- Current tool already has verdicts (UPDATE_WORTHWHILE / SKIP_UNRELATED / BASELINE_ANCHORED / BASELINE_NEEDED) and writes UPSTREAM_DIGEST.md.
- "Detect and report file-level changes" is a separate feature: needs a stored per-file hash, a compare step, and a defined output channel.
- Minimal option: extend the existing digest with a "VENDORED" section that lists vendored files changed upstream; no auto-sync.

### T9. Undefined terms and schema (Comprehension: Blocker/Major)
- Define "allrounder-workflow-plugins" (separate published repo at /data/user/0/ai.antigem/files/home/projects/allrounder-workflow-plugins).
- "tier-1" is defined in upstream-sources.json as `tier` values (e.g. `tier-1-skills`); cite it.
- Show the actual upstream-sources.json schema: top-level `schema_version`, `cadence_days`, `last_full_audit`, `sources[]`; source fields `id`, `name`, `repo`, `url`, `tier`, `last_seen_sha`, `last_checked`, `etag`, `adopted[]`; adopted fields `mechanism`, `target_phases`, `upstream_paths`, `local_files`.
- Define new fields before using them (`vendored`, `local_vendor_path`, `vendor_sha`).

### T10. Private/archived/missing repos (Design Critic: Major)
- The 7 un-cloned repos may be private, archived, or deleted. Need a skip-list with an explicit error and continue-on-failure behavior.

### T11. Submodules (Design Critic: Major)
- Some upstream paths may live in git submodules; handle explicitly (skip with a warning, or resolve the submodule URL).

### T12. release-manifest.json schema change (Comprehension: Major)
- Show current structure and the planned additive change; confirm readers tolerate new entries.

### T13. Rollback / atomicity (Zoom Out: Nit)
- Build the manifest to a temp file, run the install test, then replace atomically.

### T14. Missing standard sections (Structural: Major)
Add: Problem Statement, Success Criteria, Risks & Mitigations, Dependencies, Open Questions.

### T15. Alternatives analysis needs criteria (Structural: Major)
Add a one-line rationale per rejected option.

### T16. Style nits (Style)
Parallel phrasing in Key Decisions; drop redundant "update the update mechanism"; name the third alternative consistently.

## Common denominator

Every reviewer independently flagged the same three blockers: license compliance, fetch-at-scale strategy, and unbounded file selection. The design must answer those three before it can be approved.

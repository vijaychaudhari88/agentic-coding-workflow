# Upstream Source Integration: How Allrounder Takes Material From Other Repositories

**Status:** complete (verified 2026-12-11 against the workspace)
**Scope:** the full path from an external repository to a running Allrounder install, plus the audit snapshot that records what was taken.

---

## 1. The Mental Model: Two Planes, One Registry

Allrounder deals with external repositories on two separate planes, and confusing them is the usual source of doubt.

| Plane | What it is | Where it lives | Who consumes it |
|---|---|---|---|
| **Reference plane** | The original upstream repositories and a snapshot of them | `temp_repos/`, `vendor/upstream/`, `upstream-sources.json` | Maintainers and the drift watcher |
| **Product plane** | Allrounder's own rewritten skills, commands, templates, CLI | `skills/`, `workflows/allrounder/` (source) → `allrounder-workflow-plugins` (distribution) | Every user who installs |

The bridge between the planes is one registry file: [`upstream-sources.json`](../workflows/allrounder/upstream-sources.json). It records, for each external repository, *what mechanism was taken*, *which upstream paths it came from*, and *which local Allrounder files it became*.

Nothing external is executed at install time or at runtime. The plugin is self-contained; the upstream material is evidence, not a dependency.

---

## 2. Measured Inventory

All numbers below were read from the registry and the snapshot manifest on 2026-12-11.

| Metric | Value |
|---|---|
| Tracked upstream repositories | **40** |
| Tier `tier-1-skills` | 14 |
| Tier `tier-2-tooling` | 26 |
| `adopted` entries (one per source) | 40 |
| Upstream path pattern instances | 100 (67 distinct) |
| Local file mappings (`local_files`) | 103 (58 distinct files) |
| Repositories cloned locally in `temp_repos/` | 33 |
| Repositories resolved over the network | 7 |
| Repositories in the vendor snapshot | **24** |
| Files in the vendor snapshot | **2,205** |
| Snapshot content size | 17,456,952 bytes (~17.5 MB; ~28 MB on disk) |
| Registry cadence | 30 days (`last_full_audit`: 2026-12-08) |

---

## 3. The Source Registry

### 3.1 Schema (version `1.0.0`)

```json
{
  "schema_version": "1.0.0",
  "cadence_days": 30,
  "last_full_audit": "2026-12-08",
  "sources": [
    {
      "id": 1,
      "name": "agent-skills",
      "repo": "addyosmani/agent-skills",
      "url": "https://github.com/addyosmani/agent-skills",
      "tier": "tier-1-skills",
      "last_seen_sha": "57d90c8b...",
      "last_checked": "2026-12-08",
      "etag": "",
      "adopted": [
        {
          "mechanism": "DEFINE->SHIP lifecycle, interview-me, floor-guard, specialist auditors",
          "target_phases": ["P1", "P2", "P3", "P5", "P7", "P8"],
          "upstream_paths": ["skills/**", "commands/**", "scripts/**", "evals/**", "SKILL.md"],
          "local_files": ["skills/allrounder-p3-spec/SKILL.md", "..."]
        }
      ]
    }
  ]
}
```

Field semantics:

- `last_seen_sha` — the upstream commit the watcher last reviewed. It is a **watch baseline**, not a snapshot identity.
- `etag` — HTTP cache validator for the GitHub API.
- `adopted[].upstream_paths` — glob-like patterns used to **filter upstream change lists**. They describe where a mechanism lives upstream; they are not a curated file list.
- `adopted[].local_files` — the Allrounder files where the distilled mechanism landed. These are written by Allrounder, not copied from upstream.
- `adopted[].target_phases` — which workflow phases the mechanism feeds.

### 3.2 The Mirror Pair

The registry exists in two copies, byte-identical:

- `workflows/allrounder/upstream-sources.json` (canonical, referenced by docs and tests)
- `skills/allrounder-workflow/upstream-sources.json` (ships inside the installed pack)

`check-gate` enforces that the pair stays identical (`mirror_pairs` in [`allrounder.py`](../skills/allrounder-workflow/bin/allrounder.py)). Any edit must be applied to both, or made only through the watcher's `--sync-seen` path, which rewrites both copies together.

---

## 4. Stage Pipeline Overview

```
 external repos (GitHub)
        │
        │ (1) reference checkout ── temp_repos/ (33) + network (7)
        ▼
 upstream-sources.json  ◄──── registry of adopted mechanisms
        │
        │ (2) corpus analysis ──── mapping-results/ · graphify-results/
        ▼
 distillation ──► skills/ commands/ templates/ references/  (product plane)
        │
        │ (3) vendor snapshot ──── vendor/upstream/ (audit copy, SHA-pinned)
        │
        │ (4) export ───────────── allrounder-workflow-plugins/
        │
        │ (5) install ──────────── user harness (.claude/, .codex/, ...)
        ▼
 (6) drift watch ── upstream_watch.py ──► UPSTREAM_DIGEST.md
```

Each stage is described below.

---

## 5. Stage 0: Reference Checkouts

- 33 of 40 repositories are shallow clones in `temp_repos/` (git-ignored, never published). Each clone's `HEAD` is verified against the registry's `last_seen_sha`; on 2026-12-11 all 33 matched.
- The other 7 are resolved over the network only when needed: `multica-ai/andrej-karpathy-skills`, `heydamir/unslop`, `DeadInternetStudios/100x-engineer-skill`, `ayghri/i-have-adhd`, `RinDig/icm-architect`, `elementalsouls/Claude-BugHunter`, `backnotprop/plannotator`.
- No full clone is ever required for the snapshot: un-cloned repositories are fetched as a single pinned-SHA tarball (`codeload.github.com/<repo>/tar.gz/<sha>`).

Why keep the clones at all: they make analysis and diffing cheap and offline. They are excluded from git and from agent/search context via `.gitignore`, `.ignore`, `.agentignore`, and the audit tooling's skip lists.

---

## 6. Stage 1: Corpus Analysis

Before anything is distilled, the corpus is mapped structurally. This is the "understand it before taking from it" layer.

- `mapping-results/` — per-repository mappings for 28 analyzed repos (7 repos over 350 MB and 2 by user request were excluded), organized in 7 categories with a master [`index/INDEX.md`](../mapping-results/index/INDEX.md).
- `graphify-results/` — AST-level graph summaries produced by Graphify in `--code-only` mode (no LLM inference), indexed in [`index/INDEX.md`](../graphify-results/index/INDEX.md).
- `research-study/` — evidence-graded deep studies (`[A]/[B]/[C]/[X]`) that synthesize the corpus into engineering guidance.

These artifacts are how a maintainer answers "where does this mechanism actually live upstream?" and "what does it do?" without reading whole repositories.

---

## 7. Stage 2: Distillation (The Actual Integration)

Integration is **rewriting**, not copy-paste. For each adopted mechanism:

1. Read the upstream implementation (with the mapping/graph as a guide).
2. Extract the mechanism: rules, gates, ordering, checklists, failure handling.
3. Rewrite it in Allrounder's own format: phase skill, slash command, template, or reference doc.
4. Record the landing file in `adopted[].local_files`.
5. Record which phases consume it in `target_phases`.

Example (`id: 1`, `addyosmani/agent-skills`): the lifecycle and audit mechanisms became `skills/allrounder-p3-spec/SKILL.md`, `skills/allrounder-p7-review/SKILL.md`, the SPEC templates, and four slash commands.

Consequences of this approach:

- The product is **self-contained**: no upstream repository is needed at install or run time.
- The product is **licensable as MIT**: it contains Allrounder-authored text, not third-party source.
- Traceability is **one-directional**: from a local file back to a source entry and its upstream paths.

---

## 8. Stage 3: The Vendor Snapshot (Audit Copy)

Implemented by [`scripts/vendor_upstream.py`](../scripts/vendor_upstream.py); manifest at [`vendor/upstream/vendor-manifest.json`](../vendor/upstream/vendor-manifest.json).

### 8.1 Purpose

Keep a pinned copy of the upstream files that the mechanisms were taken from, so that:

- a derivative can be compared against its origin,
- the watcher can report changes to files we actually took from (not just any change in the repo),
- attribution and license texts travel with the record.

It is reference material. It is **not** installed into user workspaces.

### 8.2 License Gate (First)

Allowed: MIT, Apache-2.0, BSD-2-Clause, BSD-3-Clause, ISC, CC0-1.0.

Enforcement is currently **disabled** by explicit user decision (`LICENSE_GATE_ENFORCED = False`): the license of every source is still detected and recorded in the manifest and `NOTICE.md`, but a non-allowlisted license no longer skips the snapshot. See [`11-adoption-protocol.md`](11-adoption-protocol.md) §4.

Everything else is skipped with a recorded reason, because copying is redistribution:

- no license file → all rights reserved (`cursor/plugins`, `babyagi`)
- proprietary (`claude-code`)
- source-available / non-compete (`gpt-pilot`, FSL)
- non-commercial / share-alike (`awesome-ai-agents`, CC BY-NC-SA)
- attribution-only (`autogen`, `unslop`, CC BY-4.0)
- composite or modified terms (`Flowise`, `langfuse`, `dify`)
- unknown (`andrej-karpathy-skills`)

### 8.3 Selection Rules

- Include only known text/code extensions (`.md .txt .py .ts .tsx .js .jsx .json .toml .yaml .yml .sh .sql .css`).
- Exclude binaries and media, lockfiles, `node_modules/`, `dist/`, `build/`, `tests/`, `fixtures/`, `testdata/`, VCS metadata (`.gitignore`, `.gitattributes`, `.gitmodules`), minified files, symlinks, submodule entries, and files over 256 KB.
- Match with the **same matcher** as the watcher (`_pattern_matches`), so selection and drift detection can never disagree.
- Budget: 5,000 files / 20 MB. Aggregate overflow aborts with nothing written; a single repository that alone exceeds the budget is recorded as skipped.

### 8.4 Identity

Each file is recorded with its upstream path, local path, and **git blob SHA-1** (`sha1("blob <len>\0" + content)`), so a copy can be verified byte-for-byte. Each source records the pinned commit `sha`, the license, the status, and the skip reason. `upstream-sources.json` is never modified by the snapshotter (asserted at the end of every run).

### 8.5 Result Table

| # | Repository | License | Status | Files | Reason |
|---|---|---|---|---|---|
| 1 | `addyosmani/agent-skills` | MIT | vendored | 151 | — |
| 2 | `mattpocock/skills` | MIT | vendored | 42 | — |
| 3 | `obra/superpowers` | MIT | vendored | 75 | — |
| 4 | `google/elephant-goldfish-model` | Apache-2.0 | vendored | 160 | — |
| 5 | `cursor/plugins` | None | skipped | 0 | license not allowed |
| 6 | `DietrichGebert/ponytail` | MIT | vendored | 32 | — |
| 7 | `garrytan/gstack` | MIT | vendored | 390 | — |
| 8 | `anthropics/claude-code` | Proprietary | skipped | 0 | license not allowed |
| 9 | `Donchitos/Claude-Code-Game-Studios` | MIT | vendored | 568 | — |
| 10 | `paul-gauthier/aider` | Apache-2.0 | vendored | 3 | — |
| 11 | `princeton-nlp/SWE-agent` | MIT | vendored | 32 | — |
| 12 | `Pythagora-io/gpt-pilot` | FSL | skipped | 0 | license not allowed |
| 13 | `OpenHands/OpenHands` | MIT | skipped | 0 | no matching files |
| 14 | `tirth8205/code-review-graph` | MIT | vendored | 102 | — |
| 15 | `browser-use/browser-use` | MIT | vendored | 4 | — |
| 16 | `assafelovic/gpt-researcher` | Apache-2.0 | vendored | 48 | — |
| 17 | `langchain-ai/langchain` | MIT | skipped | 0 | no matching files |
| 18 | `microsoft/autogen` | CC-BY-4.0 | skipped | 0 | license not allowed |
| 19 | `geekan/MetaGPT` | MIT | vendored | 32 | — |
| 20 | `agno-agi/agno` | Apache-2.0 | vendored | 7 | — |
| 21 | `OpenBMB/AgentVerse` | Apache-2.0 | vendored | 87 | — |
| 22 | `ruvnet/ruflo` | MIT | skipped | 0 | no matching files |
| 23 | `yoheinakajima/babyagi` | None | skipped | 0 | license not allowed |
| 24 | `guidance-ai/guidance` | MIT | vendored | 73 | — |
| 25 | `cpacker/MemGPT` | Apache-2.0 | vendored | 2 | — |
| 26 | `langgenius/dify` | Apache-2.0-modified | skipped | 0 | license not allowed |
| 27 | `FlowiseAI/Flowise` | Mixed | skipped | 0 | license not allowed |
| 28 | `langfuse/langfuse` | Mixed | skipped | 0 | license not allowed |
| 29 | `AgentOps-AI/agentops` | MIT | vendored | 109 | — |
| 30 | `ashishpatel26/500-AI-Agents-Projects` | MIT | vendored | 24 | — |
| 31 | `Shubhamsaboo/awesome-llm-apps` | Apache-2.0 | skipped | 0 | no matching files |
| 32 | `e2b-dev/awesome-ai-agents` | CC-BY-NC | skipped | 0 | license not allowed |
| 33 | `caramaschiHG/awesome-ai-agents-2026` | CC0-1.0 | vendored | 1 | — |
| 34 | `multica-ai/andrej-karpathy-skills` | Unknown | skipped | 0 | license not allowed |
| 35 | `heydamir/unslop` | CC-BY-4.0 | skipped | 0 | license not allowed |
| 36 | `DeadInternetStudios/100x-engineer-skill` | MIT | vendored | 60 | — |
| 37 | `ayghri/i-have-adhd` | MIT | vendored | 4 | — |
| 38 | `RinDig/icm-architect` | MIT | vendored | 1 | — |
| 39 | `elementalsouls/Claude-BugHunter` | MIT | vendored | 198 | — |
| 40 | `backnotprop/plannotator` | Apache-2.0 | skipped | 0 | exceeds snapshot budget (7266 files) |

Two outcomes deserve a note:

- **`no matching files`** (OpenHands, langchain, ruflo, awesome-llm-apps) means the registry patterns no longer match the upstream layout. The registry is stale for those entries; the fix is to update `upstream_paths`, not to loosen the snapshot rules.
- **`exceeds snapshot budget`** (plannotator) means the patterns match a very large tree. Either narrow the patterns or raise the budget deliberately.

### 8.6 Idempotency and Update Path

- The snapshot is keyed by commit SHA. Two runs on the same SHA produce byte-identical output (the manifest's `generated_at` is preserved when entries are unchanged).
- Re-running is the update: files deleted upstream are pruned, changed files are replaced, and the manifest is rewritten.
- `--dry-run` reports per-repo license verdicts, file counts, and total bytes without writing.
- `--repo <name|id>` updates one source and merges it into the existing manifest.
- `--offline` skips repositories that are not cloned.

---

## 9. Stage 4: Export to the Plugin Repository

[`scripts/export_plugin_repo.py`](../scripts/export_plugin_repo.py) generates the standalone plugin tree:

1. Wipe the destination working tree (except `.git`).
2. Copy `skills/` (all 12 modular skills, 58 commands, templates, references, CLI, evals, `release-manifest.json`).
3. Copy `workflows/allrounder/bin/` and `workflows/allrounder/tests/`.
4. Copy the vendor snapshot: `vendor/upstream/`.
5. Copy harness manifests (`.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `.deepseek-plugin/`, `.opencode/`, `.windsurf/`, `gemini-extension.json`, …).
6. Rewrite repository slugs from the source repo to the plugin repo.
7. Rewrite `upstream-sources.json` `local_files` paths to their plugin-relative equivalents.
8. Rebuild `skills/release-manifest.json` from the exported tree (SHA-256 + size per file, `raw_base_url` of the plugin repo).

The plugin repository is therefore a **build artifact**: never hand-edit it, always change the source workspace and re-export.

---

## 10. Stage 5: Installation into a User Harness

[`install-allrounder.py`](../skills/allrounder-setup/scripts/install-allrounder.py) consumes `release-manifest.json`, not the upstream material.

- Targets: Antigravity, Claude, Codex, Cursor, DeepSeek, Devin, Gemini, Hermes, Kimi, OpenCode, Windsurf, or `auto`/`all`.
- Scopes: user or project.
- Each manifest entry is mapped to a destination:
  - `skills/allrounder-workflow/commands/*` → the harness command directory,
  - other `skills/*` → the harness skills directory,
  - `workflows/allrounder/bin/*` → `allrounder-workflow/bin/`,
  - `workflows/allrounder/templates/*` → `allrounder-workflow/templates/`.
- Downloads are verified against the manifest SHA-256; `--update` is a delta update; `--prune` removes files that left the manifest.

There is no mapping for `vendor/`. The snapshot is not in the manifest, so no installer path can ever copy it into a user workspace. That is deliberate: `plugin.json` declares `"skills": "./skills/"`, and any upstream tree placed under `skills/` would be loaded as an active skill by the harness.

---

## 11. Stage 6: Drift Detection and the Update Loop

[`upstream_watch.py`](../skills/allrounder-workflow/bin/upstream_watch.py) (via `allrounder.py check-upstream`) never clones:

1. Probe the remote HEAD with `git ls-remote` (fallback: GitHub commits API with ETag cache).
2. Skip when within the cadence window (30 days) unless `--force`.
3. Compare `last_seen_sha...HEAD` via the GitHub compare API.
4. Filter changed files through `_pattern_matches` against `adopted[].upstream_paths`.
5. Classify each source (see table), write `UPSTREAM_DIGEST.md`.
6. With `--sync-seen`, advance `last_seen_sha`/`last_checked`/`etag` and rewrite **both** registry copies.

| Verdict | Meaning | Action |
|---|---|---|
| `UPDATE_WORTHWHILE` | changed files overlap an adopted mechanism | review the mechanism and its `local_files` |
| `VENDORED_UPDATE` | changed files overlap the pinned snapshot | re-run `vendor_upstream.py --update` after review |
| `SKIP_UNRELATED` | upstream changed, nothing adopted was touched | none; baseline may advance |
| `SKIP_UNCHANGED` | HEAD equals baseline | none |
| `BASELINE_NEEDED` / `BASELINE_ANCHORED` | no baseline recorded | run once with `--sync-seen` |
| `SKIP_COOLDOWN` | checked recently | wait or `--force` |
| `PROBE_FAILED` / `COMPARE_FAILED` | network or API failure | retry later |

The vendored check is independent of `last_seen_sha`: it diffs the **snapshot SHA** from the vendor manifest against HEAD, so advancing the watch baseline cannot hide pending snapshot drift. GitHub truncates compare file lists at 300 entries; a full-length list is reported as `truncated` and surfaces as "inspect manually" rather than a silent miss.

There is no auto-sync. The watcher reports; a human decides.

---

## 12. Licensing Model

- The plugin itself is MIT (`plugin.json`, root `LICENSE`).
- Upstream material keeps its own license. Only allowlisted permissive licenses are copied into the snapshot; each repository's LICENSE travels with its files, and `vendor/upstream/NOTICE.md` aggregates attribution.
- A NOTICE does not cure an incompatible license, so copyleft, non-commercial, proprietary, composite, and unlicensed repositories are excluded rather than annotated.
- Distilled mechanisms are Allrounder-authored rewrites, which is why the product can remain MIT while drawing on repositories under other licenses.

---

## 13. Integrity and Verification

| Layer | Mechanism |
|---|---|
| Snapshot files | git blob SHA-1 per file in the vendor manifest |
| Snapshot sources | pinned commit SHA + local-clone HEAD verification |
| Distribution files | SHA-256 + size in `release-manifest.json` |
| Install | SHA-256 verification before writing; path-traversal rejection |
| Registry | mirror-pair equality enforced by `check-gate` |
| Quality gates | `check-workspace.sh`, `check-gate --root .`, `stub-audit.py --staged` |
| Tests | [`test_update_system.py`](../workflows/allrounder/tests/test_update_system.py): registry/watch verdicts, delta update, installer defects, snapshot license/selection/idempotency/prune/registry-immutability |
| Evals | `skills/allrounder-workflow/evals/run_evals.py` (139 cases) |

Observed on 2026-12-13: `check-workspace.sh` ALL CHECKS PASSED; `check-gate` GATE PASSED (324 files); evals 139/139; unit tests 124/124 all pass (pre-existing `RECEIPT_STALE` receipt flake fixed — a passing prove-run now supersedes prior failing records).

---

## 14. What Is Deliberately Not Done

- No runtime fetching of upstream code; no network dependency in the product.
- No automatic synchronization of upstream changes; updates are human-reviewed.
- No dependency resolution for vendored code; the snapshot is a reference, not a runnable copy.
- No installation of the snapshot into user workspaces.
- No vendoring of repositories whose license is missing, unknown, copyleft, non-commercial, or composite.
- No per-file GitHub API crawling; one tarball per un-cloned repository at most.
- No hand edits to the plugin repository; it is regenerated by export.

Known gaps:

- Registry patterns for some sources no longer match upstream layouts (`no matching files` entries).
- `plannotator` is excluded by budget.
- The local clone set can drift from `last_seen_sha` if someone fetches a clone manually; the snapshotter refuses to copy in that case rather than guessing.

---

## 15. Playbooks

### 15.1 Add a New Upstream Source

Binding decision and evidence rules: [`11-adoption-protocol.md`](11-adoption-protocol.md) (gates S0–S8, verdict rubric, rollback). The mechanics below assume a `DISTILL` or `VENDOR-ONLY` verdict is already recorded.

1. Add the entry to **both** registry copies (or edit one and mirror it), with `tier`, `adopted[].mechanism`, `upstream_paths`, and `local_files`.
2. `python3 skills/allrounder-workflow/bin/allrounder.py check-upstream --root . --force --sync-seen` to anchor the baseline.
3. Distill the mechanism into Allrounder files and update `local_files`.
4. `python3 scripts/vendor_upstream.py --repo <name>` to snapshot it (license gate applies).
5. Rebuild and re-export: `install-allrounder.py --build-manifest`, then `export_plugin_repo.py --dest <plugin repo>`.

### 15.2 Adopt an Upstream Change

1. `check-upstream --root .` and read `UPSTREAM_DIGEST.md`.
2. For `UPDATE_WORTHWHILE`: inspect the upstream diff, update the corresponding Allrounder file(s), run tests.
3. For `VENDORED_UPDATE`: decide whether to refresh the snapshot (`vendor_upstream.py --repo <name>`) and whether the local derivative needs the same change.
4. `check-upstream --sync-seen` to advance the baseline after review.
5. Rebuild the manifest and re-export if product files changed.

### 15.3 Verify the Snapshot

```bash
python3 scripts/vendor_upstream.py --dry-run --offline   # plan, no writes
python3 -c "import json;m=json.load(open('vendor/upstream/vendor-manifest.json'));print(sum(len(e['files']) for e in m['sources']))"
git -C temp_repos/ponytail rev-parse HEAD                    # compare to manifest sha
```

---

## 16. FAQ

**Is the vendor snapshot wired into the plugin?**
It ships in the plugin repository and the watcher reads it. It is not installed into user workspaces.

**Why not install it?**
It would enter the skills surface (`plugin.json` → `./skills/`) and inject foreign instructions into agents. It is reference material.

**Does the product depend on the 40 repositories?**
No. Installation and operation are fully self-contained.

**Why do some MIT repositories have zero snapshot files?**
Their registry patterns no longer match the upstream layout. Update the patterns.

**Why are some repositories skipped despite a LICENSE file?**
The license is not on the allowlist (proprietary, copyleft, non-commercial, composite, or unknown). Copying is redistribution, not quotation.

**What is the difference between `last_seen_sha` and the snapshot `sha`?**
`last_seen_sha` is the watch baseline and moves when a human syncs it. The snapshot `sha` is the pinned identity of the vendored copy and moves only when the snapshot is refreshed.

---

## 17. File Reference

| Concern | File |
|---|---|
| Source registry (2 mirrored copies) | `workflows/allrounder/upstream-sources.json`, `skills/allrounder-workflow/upstream-sources.json` |
| Drift watcher | `skills/allrounder-workflow/bin/upstream_watch.py` |
| Adoption protocol (decision + evidence) | `docs/11-adoption-protocol.md` |
| Adoption consistency gate | `scripts/adoption_check.py` |
| Snapshot tool | `scripts/vendor_upstream.py` |
| Snapshot data | `vendor/upstream/` (`vendor-manifest.json`, `NOTICE.md`, per-repo trees) |
| Export | `scripts/export_plugin_repo.py` |
| Installer | `skills/allrounder-setup/scripts/install-allrounder.py` |
| Distribution manifest | `skills/release-manifest.json` |
| Tests | `workflows/allrounder/tests/test_update_system.py` |
| Reference checkouts | `temp_repos/` (git-ignored) |
| Corpus maps | `mapping-results/`, `graphify-results/` |

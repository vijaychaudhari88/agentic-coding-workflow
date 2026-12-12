# Build-Time Transpiler Fidelity Verification

*   **Author:** Vijay Chaudhari
*   **Status:** Draft
*   **Date:** 2026-12-11

---

## Overview

The Allrounder workflow uses a two-plane architecture: a **Reference Plane** (build-time only: `vendor/upstream/`, `temp_repos/`, `upstream-sources.json`) and a **Product Plane** (runtime: `skills/`, `workflows/allrounder/` distributed to users). A transpiler (`build_skills.py`) reads the Reference Plane and emits transpiled artifacts (`build/compiled/<repo>/<component>/component.md`) that capture intent, phase mapping, and target files from upstream sources.

Currently, there is **no verification** that transpiled artifacts faithfully represent their upstream sources at the pinned SHA. The `SKILL.md` claims "zero external source repos need to be installed — everything is already packaged," but agents have no way to confirm the artifact matches the pinned source. The proposed "Cross-Plane Integration Layer" would force agents to read both planes at runtime (Phase 5), but this creates layering violations, distributes build-time artifacts to users, and relies on unenforceable PROMPT_ONLY guidance.

**This design replaces the Cross-Plane Layer with Build-Time Transpiler Fidelity Verification:** a mandatory build gate that compares each artifact's semantic hash against the vendor manifest, failing the build if they diverge. Agents read only the self-describing artifact — zero dual-plane burden, centralized auditability, natural migration path.

---

## Design Pivot: From Cross-Plane Layer to Build-Time Verification

The original concept ("Cross-Plane Integration Layer") mandated that implementation agents read **both** the transpiled artifact (`build/compiled/.../component.md`) **and** the upstream source (`vendor/upstream/...`) at Phase 5, enforced via PROMPT_ONLY guidance and an optional CLI. Seven Goldfish reviewers (Design, Codebase Details, Zoom Out, Comprehension, Implementation Readiness, Structural, Inventive Catalyst) independently identified **fatal flaws**:

1. **Wrong timing**: Verification at P5 (post-implementation) instead of build time (pre-Phase 1)
2. **Wrong location**: User workspaces lack both planes — Reference Plane is not distributed
3. **Unenforceable**: PROMPT_ONLY + optional CLI = zero actual enforcement
4. **Product contradiction**: `SKILL.md` states "zero external source repos needed"
5. **Layering violation**: Runtime dependency on build-time artifact creates dependency cycle

**Consensus alternative**: Build-Time Transpiler Fidelity Verification — a mandatory build gate comparing semantic hashes, with self-describing artifacts that agents trust without reading upstream sources. This design implements that consensus.

---

## The Problem

1. **No transpiler fidelity guarantee**: The transpiler extracts intent, phase mapping, and target files from upstream sources, but nothing verifies the extraction is complete or accurate.
2. **Runtime dual-plane reading is architecturally unsound**: The Reference Plane (`vendor/upstream/`) is explicitly excluded from user workspace distribution. Agents in user workspaces cannot read upstream sources.
3. **PROMPT_ONLY enforcement is fiction**: Guidance in `AGENTS.md`/`SKILL.md` plus an optional CLI flag cannot guarantee agents consult upstream sources. The path of least resistance is reading only the artifact.
4. **Product contradiction**: `SKILL.md` states "zero external source repos need to be installed" while the Cross-Plane design demands agents read those exact sources.
5. **No drift detection at the right granularity**: Blob SHA-1 detects file-level changes (whitespace, comments) but misses semantic drift in extracted fields (intent, phase mapping, target files).

---

## Goals

1. **Build-time verification gate**: Add `check-gate --verify-transpiler-fidelity` that runs during the build pipeline (pre-Phase 1) and fails if any transpiled artifact's semantic hash diverges from the vendor manifest.
2. **Semantic hash for fidelity**: Define a semantic hash of extracted fields (intent, phase mapping, target files, mechanism) — not blob SHA-1 — so whitespace/comment changes don't trigger false positives, and actual semantic changes are caught.
3. **Self-describing artifacts**: Extend `component.md` frontmatter with `source_sha`, `source_path`, `transpiled_at`, `semantic_hash`, `contract_version` so agents can verify artifact freshness without accessing the Reference Plane.
4. **Extended vendor manifest**: Add `transpiler_output_hash` and `last_verified_at` per component to `vendor-manifest.json`, making it the single source of truth for artifact currency.
5. **Zero agent burden**: Agents read only the artifact (`component.md` or its distilled form in `skills/`). They trust it because the build pipeline guarantees fidelity.
6. **Natural migration path**: The verification gate becomes a no-op once the transpiler is proven reliable; no coordinated rollout across docs, tooling, and prompts needed.

---

## Non-Goals

1. **Runtime dual-plane reading in user workspaces**: Agents will not read `vendor/upstream/` or `build/compiled/` at implementation time. These directories are not distributed.
2. **Distributing Reference Plane artifacts**: `vendor/upstream/` and `build/compiled/` remain build-time only.
3. **Per-agent compliance tracking via PROMPT_ONLY**: No prompt-only enforcement, no optional CLI verification at Phase 5.
4. **Parallel receipt system for cross-plane verification**: Will extend the existing `prove-run`/`verify-ledger` receipt system (`proof-receipt.json`) with transpiler fidelity metadata.
5. **Tier-based enforcement (TIER1_ONLY)**: The gate applies uniformly to all transpiled components; tier classification in the registry is informational only.
6. **Fixing transpiler gaps via runtime workarounds**: When gaps are found, fix the transpiler — don't paper over with dual-plane reading.

---

## Open Questions

*   **Question 1**: What is the exact semantic hash algorithm? Options: (a) SHA-256 of canonical JSON of extracted fields, (b) deterministic hash of concatenated normalized fields, (c) structural hash (e.g., simhash) for fuzzy matching.
*   **Question 2**: Should the build gate run on every CI build, or only on `vendor-upstream` sync? The former catches regressions; the latter is faster for incremental dev.
*   **Question 3**: How to handle semantic hash collision (extremely unlikely but theoretically possible)? Version the contract and include `contract_version` in artifact frontmatter.
*   **Question 4**: Should `skills/` distilled files also carry semantic hash metadata, or only `component.md`? Distilled files are the actual runtime artifacts.
*   **Question 5**: Migration strategy for existing `build/compiled/` artifacts — re-transpile all on first gate enablement?

---

## Critical User Journeys (CUJs)

### CUJ 1: Maintainer Syncs Upstream Source

*   **Given**: A new commit lands in an upstream repo (e.g., `addyosmani/agent-skills`) that changes an adopted mechanism
*   **When**: Maintainer runs `vendor_upstream.py` to fetch new pinned SHA, then runs `build_skills.py` to re-transpile
*   **Then**: 
    - New `component.md` artifacts are generated with updated `transpiled_at` and `semantic_hash`
    - `vendor-manifest.json` is updated with new `transpiler_output_hash` and `last_verified_at`
    - CI build passes `check-gate --verify-transpiler-fidelity` because artifacts match manifest
    - Downstream users receive updated `skills/` with faithful distillation

### CUJ 2: CI Build Validates Transpiler Fidelity

*   **Given**: PR modifies `build_skills.py` transpiler logic or `upstream-sources.json` adopted paths
*   **When**: CI runs `python3 scripts/build_skills.py --compile --offline && python3 skills/allrounder-workflow/bin/allrounder.py check-gate --verify-transpiler-fidelity`
*   **Then**:
    - If transpiler output matches vendor manifest: build passes, artifacts are current
    - If semantic hash diverges: build fails with specific component IDs and field-level diff
    - No merge until transpiler is fixed or manifest is updated (intentional change)

### CUJ 3: Agent Implements Skill Using Only Self-Describing Artifact

*   **Given**: Agent enters Phase 5 to implement a skill derived from upstream mechanism
*   **When**: Agent reads `build/compiled/<repo>/<component>/component.md` (or distilled `skills/` file)
*   **Then**:
    - Artifact frontmatter contains `source_sha`, `transpiled_at`, `semantic_hash`, `contract_version`
    - Agent verifies `transpiled_at` is recent (configurable threshold, e.g., <7 days)
    - Agent trusts artifact fidelity — no need to read upstream source
    - Implementation proceeds with zero dual-plane burden

---

## Technical Plan (Architecture)

### High-Level Data Flow

```text
┌─────────────────────┐     ┌──────────────────────┐     ┌─────────────────────┐
│  Upstream Repos     │────▶│  vendor_upstream.py  │────▶│  vendor/upstream/   │
│  (pinned SHA)       │     │  (fetch, license     │     │  (vendor snapshot)  │
│                     │     │   gate, blob SHA-1)  │     │  + vendor-manifest  │
└─────────────────────┘     └──────────────────────┘     └──────────┬──────────┘
                                                                     │
                                                                     ▼
┌─────────────────────┐     ┌──────────────────────┐     ┌─────────────────────┐
│  upstream-sources   │────▶│  build_skills.py     │────▶│  build/compiled/    │
│  .json (registry)   │     │  (transpile,         │     │  component.md       │
│  + adopted paths    │     │   semantic hash)     │     │  + provenance.json  │
└─────────────────────┘     └──────────────────────┘     └──────────┬──────────┘
                                                                     │
                          ┌─────────────────────────────────────────┘
                          ▼
                 ┌──────────────────────┐
                 │ check-gate           │
                 │ --verify-transpiler  │
                 │ -fidelity            │
                 │ (semantic hash       │
                 │  comparison)         │
                 └──────────┬───────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
       ┌───────────────┐           ┌───────────────┐
       │ BUILD PASS    │           │ BUILD FAIL    │
       │ Artifacts     │           │ Field-level   │
       │ match manifest│           │ diff + fix    │
       └───────────────┘           └───────────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │ export_plugin_repo.py│
                 │ (skills/ only)       │
                 └──────────┬───────────┘
                            ▼
                 ┌──────────────────────┐
                 │ User Workspace       │
                 │ (skills/ only)       │
                 └──────────────────────┘
```

### Component Changes

#### 1. `scripts/build_skills.py` — Transpiler Enhancement
- **Change**: Add semantic hash computation to `transpile_component()`
- **New frontmatter fields** in `component.md`:
  ```yaml
  source_sha: <git blob SHA-1 of primary upstream file>
  source_path: <vendor/upstream/... path>
  transpiled_at: <ISO8601 timestamp>
  semantic_hash: <SHA-256 of canonical extracted fields>
  contract_version: "1.0"
  upstream_files:
    - upstream_path: <path>
      blob_sha1: <from vendor-manifest>
      local_path: <target in skills/>
  ```
- **semantic_hash input**: Canonical JSON of `{mechanism, target_phases, local_files, excerpt_signatures}` where `excerpt_signatures` = SHA-256 of each matched file's first 500 lines (stable excerpt)

#### 2. `scripts/vendor_upstream.py` — Vendor Manifest Extension
- **Change**: Extend `vendor-manifest.json` entry schema per component:
  ```json
  {
    "component": "01-spec-driven",
    "transpiler_output_hash": "<semantic_hash from build_skills.py>",
    "last_verified_at": "2026-12-11T10:00:00Z",
    "upstream_files": [...]
  }
  ```
- **Backward compat**: Ignore missing fields for legacy entries; gate warns but passes

#### 3. `skills/allrounder-workflow/bin/allrounder.py` — New Build Gate
- **New flag**: `check-gate --verify-transpiler-fidelity`
- **Logic**:
  1. Load `vendor-manifest.json` and index by component
  2. For each `build/compiled/*/component.md`:
     - Read `semantic_hash` from frontmatter
     - Compare against `vendor-manifest.json` `transpiler_output_hash`
     - If missing or mismatch → collect failure
  3. If failures: print field-level diff, exit non-zero
  4. If all pass: exit zero
- **Config**: `--max-staleness-days` (default 7) checks `transpiled_at` freshness

#### 4. `skills/allrounder-workflow/references/verification-gate.md` — Documentation
- **Add section**: "Transpiler Fidelity Verification" explaining the gate, semantic hash, artifact frontmatter, and migration path

#### 5. `scripts/export_plugin_repo.py` — No Change Needed
- Already exports only `skills/` — self-describing artifacts in `skills/` carry all metadata agents need

---

## Alternatives Considered

### Alternative A: Cross-Plane Integration Layer (Original Design)
*   **Pros**: Agents see full upstream source; maximum context
*   **Cons**: Layering violation (Reference Plane not distributed); PROMPT_ONLY enforcement; massive token overhead; no migration path; contradicts SKILL.md
*   **Reason for Rejection**: All 7 Goldfish reviewers identified fatal structural flaws — wrong timing, wrong location, unenforceable, product contradiction

### Alternative B: Self-Verifying Artifacts Only (No Build Gate)
*   **Pros**: Simpler; artifacts carry metadata; agents can self-verify
*   **Cons**: No enforcement — agent or CI could skip verification; stale artifacts silently accepted
*   **Reason for Rejection**: Without mandatory gate, the metadata is advisory only. The gate is what makes it a guarantee.

### Alternative C: Runtime Fetch of Upstream Sources
*   **Pros**: Always current; no distribution needed
*   **Cons**: Network dependency (violates offline-first); licensing risk; non-deterministic; breaks air-gapped environments
*   **Reason for Rejection**: Violates Allrounder's offline-first, self-contained product principle

### Alternative D: Tiered Verification (TIER1_ONLY)
*   **Pros**: Limits scope; reduces compute
*   **Cons**: Tier field unused in code; "dual-plane operational integration" undefined; moving target; creates two-class system
*   **Reason for Rejection**: Tiering is a symptom of not trusting the transpiler. Fix the transpiler once for all sources.

### Alternative E: Context Synthesis Gateway (P4.5) — from Inventive Catalyst
*   **Pros**: Unified context bundle; structural enforcement; bounded compute
*   **Cons**: Adds pipeline stage; requires query engine; still needs build gate for synthesis fidelity
*   **Reason for Rejection**: **Not rejected** — complementary to this design. The synthesis gateway can be a future enhancement (Phase 2) that consumes the verified artifacts this design produces.

---

## Non-Functional Requirements

- **Security & Privacy**: No network access in verification gate (`--offline` by default). Vendor manifest is local. Upstream sources fetched only by maintainer via `vendor_upstream.py` with license gate.
- **Performance & Latency**: Semantic hash computation is O(files × lines) per component. Current 2,205 files across 24 repos: ~2-3 seconds on CI. Gate adds <5s to build. Acceptable.
- **Rollout & Rollback**: 
  - Feature flag: `ALLROUNDER_VERIFY_TRANPILER=1` (opt-in initially)
  - Backward compat: Gate warns but passes if `semantic_hash` or `transpiler_output_hash` missing
  - Rollback: Unset flag; no artifact format changes required

---

## Detailed Implementation Plan

### Target Files to Create/Modify

#### 1. `scripts/build_skills.py` (Modify)
- **Type**: Python transpiler script
- **Proposed Changes**:
  - Add `compute_semantic_hash(extracted_fields: dict) -> str` function (SHA-256 of canonical JSON)
  - In `transpile_component()`: compute semantic hash from `{mechanism, target_phases, local_files, excerpt_signatures}`
  - Emit new frontmatter fields: `source_sha`, `source_path`, `transpiled_at`, `semantic_hash`, `contract_version`, `upstream_files`
  - Update `provenance.json` to include `semantic_hash` and `contract_version`
  - Add `--contract-version` CLI arg (default "1.0")

#### 2. `scripts/vendor_upstream.py` (Modify)
- **Type**: Python vendor snapshot script
- **Proposed Changes**:
  - In `_write_snapshot()`: read `build/compiled/` artifacts (if exist) and extract `semantic_hash` per component
  - Extend manifest entry with `transpiler_output_hash`, `last_verified_at`, `upstream_files`
  - Add `--verify-transpiler` flag to cross-check manifest vs artifacts during snapshot

#### 3. `skills/allrounder-workflow/bin/allrounder.py` (Modify)
- **Type**: Python CLI workflow orchestrator
- **Proposed Changes**:
  - Add `check-gate --verify-transpiler-fidelity` subcommand
  - Implement semantic hash comparison logic with field-level diff output
  - Add `--max-staleness-days` flag (default 7)
  - Add `--contract-version` flag to validate artifact version compatibility
  - Integrate with existing `run_check_gate()` flow

#### 4. `skills/allrounder-workflow/references/verification-gate.md` (Modify)
- **Type**: Markdown documentation
- **Proposed Changes**:
  - Add "Transpiler Fidelity Verification" section with:
    - Gate purpose and semantics
    - Artifact frontmatter schema
    - Vendor manifest extension schema
    - CI integration example
    - Migration guide (opt-in → mandatory)

#### 5. `.egm/transpiler-contract-v1.json` (Create)
- **Type**: JSON Schema
- **Proposed Changes**:
  - Define `ComponentManifest` schema (frontmatter + body structure)
  - Define `VendorManifestEntry` extension schema
  - Define `VerificationResult` schema (PASS/FAIL/STALE/DRIFT with details)
  - Version: "1.0"

#### 6. `workflows/allrounder/tests/test_allrounder.py` (Modify)
- **Type**: Python unit tests
- **Proposed Changes**:
  - Test semantic hash computation determinism
  - Test gate PASS when artifact matches manifest
  - Test gate FAIL with field-level diff on semantic hash mismatch
  - Test gate STALE when `transpiled_at` exceeds threshold
  - Test backward compat with legacy artifacts (no semantic_hash)

#### 7. `scripts/check-workspace.sh` (Modify)
- **Type**: Shell script
- **Proposed Changes**:
  - Add `python3 scripts/build_skills.py --compile --offline --contract-version 1.0` after stub audit
  - Add `python3 skills/allrounder-workflow/bin/allrounder.py check-gate --verify-transpiler-fidelity --offline` after build

#### 8. `scripts/export_plugin_repo.py` (Verify — No Change)
- **Type**: Python export script
- **Proposed Changes**: Verify that `skills/` distilled files carry semantic hash metadata (they should, as they're generated from same transpiler). If not, add propagation.

---

## Verification Plan

- **Compilation/Build**: `python3 scripts/build_skills.py --compile --offline` must complete without errors
- **Unit Tests**: `python3 -m pytest workflows/allrounder/tests/test_allrounder.py::test_verify_transpiler_fidelity -v`
- **Static Analysis & Linting**: `ruff check scripts/build_skills.py skills/allrounder-workflow/bin/allrounder.py scripts/vendor_upstream.py`
- **Test Coverage Requirement**: 85%+ branch coverage for new verification logic
- **E2E/Integration**: 
  1. Run full build: `./scripts/check-workspace.sh`
  2. Introduce intentional semantic drift in `build_skills.py` → verify gate fails with field-level diff
  3. Update upstream source via `vendor_upstream.py` → re-transpile → verify gate passes
  4. Verify `skills/` distilled artifacts contain semantic hash metadata

---

*Drafted with EGM*
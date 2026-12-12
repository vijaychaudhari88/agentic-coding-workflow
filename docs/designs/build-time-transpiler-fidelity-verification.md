# Build-Time Transpiler Fidelity Verification

*   **Author:** Vijay Chaudhari
*   **Status:** Approved for Implementation
*   **Date:** 2026-12-12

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
7. **Independent verification**: Eliminate self-certification by requiring pre-declared semantic contracts in `upstream-sources.json` and/or independent verifier.

---

## Non-Goals

1. **Runtime dual-plane reading in user workspaces**: Agents will not read `vendor/upstream/` or `build/compiled/` at implementation time. These directories are not distributed.
2. **Distributing Reference Plane artifacts**: `vendor/upstream/` and `build/compiled/` remain build-time only.
3. **Per-agent compliance tracking via PROMPT_ONLY**: No prompt-only enforcement, no optional CLI verification at Phase 5.
4. **Parallel receipt system for cross-plane verification**: Will extend the existing `prove-run`/`verify-ledger` receipt system (`proof-receipt.json`) with transpiler fidelity metadata.
5. **Tier-based enforcement (TIER1_ONLY)**: The gate applies uniformly to all transpiled components; tier classification in the registry is informational only.
6. **Fixing transpiler gaps via runtime workarounds**: When gaps are found, fix the transpiler — don't paper over with dual-plane reading.

---

## Resolved Design Decisions (Addressing EGM Review Blockers)

### Decision 1: Semantic Hash Algorithm — Fully Specified

**Algorithm**: SHA-256 of canonical JSON with deterministic serialization.

```
semantic_hash = SHA-256(canonical_json(ExtractedFields))
```

**Canonical JSON Serialization Rules**:
- `json.dumps(obj, separators=(",", ":"), sort_keys=True, ensure_ascii=False)`
- All dictionary keys sorted lexicographically (UTF-8 codepoint order)
- No whitespace between separators
- Unicode characters preserved as-is (not escaped)
- Float values: not used in our schema (all fields are strings, arrays, or integers)

**ExtractedFields Structure** (exact field set and order for hashing):

```json
{
  "mechanism": "string",
  "target_phases": ["P1", "P2", ...],
  "local_files": ["path/to/file1", "path/to/file2", ...],
  "excerpt_signatures": {
    "vendor/upstream/owner__repo/path/to/file.py": "sha256:abc123...",
    "vendor/upstream/owner__repo/another/file.md": "sha256:def456..."
  }
}
```

**Excerpt Signature Computation**:
- For each file matched by `upstream_paths` globs (via `_pattern_matches`):
  - Read file content as UTF-8 (replace errors)
  - Apply `excerpt()` function: first `MAX_EXCERPT_LINES` lines (default 0 = no limit), truncated to `MAX_EXCERPT_BYTES` (default 0 = no limit)
  - Compute `SHA-256(excerpt_content)` as hex string
  - Key in `excerpt_signatures` object: the **vendor path** (`vendor/upstream/owner__repo/relative/path`)
  - Value: `sha256:<hex>` prefix for clarity

**Test Vector**:

Given:
```json
{
  "mechanism": "DEFINE->SHIP lifecycle, interview-me",
  "target_phases": ["P1", "P2", "P3"],
  "local_files": ["skills/allrounder-p3-spec/SKILL.md", "workflows/allrounder/templates/SPEC.template.md"],
  "excerpt_signatures": {
    "vendor/upstream/addyosmani__agent-skills/skills/DEFINE_SHIP.md": "sha256:a1b2c3d4...",
    "vendor/upstream/addyosmani__agent-skills/commands/interview_me.toml": "sha256:e5f6g7h8..."
  }
}
```

Canonical JSON (single line, no whitespace):
```
{"excerpt_signatures":{"vendor/upstream/addyosmani__agent-skills/commands/interview_me.toml":"sha256:e5f6g7h8...","vendor/upstream/addyosmani__agent-skills/skills/DEFINE_SHIP.md":"sha256:a1b2c3d4..."},"local_files":["skills/allrounder-p3-spec/SKILL.md","workflows/allrounder/templates/SPEC.template.md"],"mechanism":"DEFINE->SHIP lifecycle, interview-me","target_phases":["P1","P2","P3"]}
```

Expected `semantic_hash`: `sha256:f7e8d9c0b1a2...` (SHA-256 of above canonical JSON)

---

### Decision 2: Contract Schema — Published as `.egm/transpiler-contract-v1.json`

The following JSON Schema defines the cross-plane contract. **Must be published before any implementation.**

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "$id": "https://allrounder.dev/schemas/transpiler-contract-v1.json",
  "title": "Transpiler Contract v1",
  "version": "1.0.0",
  "definitions": {
    "ExcerptSignatures": {
      "type": "object",
      "additionalProperties": {
        "type": "string",
        "pattern": "^sha256:[a-f0-9]{64}$"
      }
    },
    "ExtractedFields": {
      "type": "object",
      "required": ["mechanism", "target_phases", "local_files", "excerpt_signatures"],
      "additionalProperties": false,
      "properties": {
        "mechanism": { "type": "string", "minLength": 1 },
        "target_phases": {
          "type": "array",
          "items": { "type": "string", "pattern": "^P[0-9]+$" },
          "minItems": 1,
          "uniqueItems": true
        },
        "local_files": {
          "type": "array",
          "items": { "type": "string", "minLength": 1 },
          "uniqueItems": true
        },
        "excerpt_signatures": { "$ref": "#/definitions/ExcerptSignatures" }
      }
    },
    "ComponentManifestFrontmatter": {
      "type": "object",
      "required": ["name", "kind", "origin_repo", "origin_sha", "origin_source", "license", "mechanism", "target_phases", "component", "source_sha", "source_path", "transpiled_at", "semantic_hash", "contract_version", "source_files", "distilled_files"],
      "additionalProperties": false,
      "properties": {
        "name": { "type": "string" },
        "kind": { "const": "transpiled-upstream-component" },
        "origin_repo": { "type": "string" },
        "origin_sha": { "type": "string", "pattern": "^[a-f0-9]{40}$" },
        "origin_source": { "enum": ["vendor", "clone", "tarball"] },
        "license": { "type": "string" },
        "mechanism": { "type": "string" },
        "target_phases": {
          "type": "array",
          "items": { "type": "string", "pattern": "^P[0-9]+$" }
        },
        "component": { "type": "string" },
        "source_sha": { "type": "string", "pattern": "^[a-f0-9]{40}$" },
        "source_path": { "type": "string" },
        "transpiled_at": { "type": "string", "format": "date-time" },
        "semantic_hash": { "type": "string", "pattern": "^sha256:[a-f0-9]{64}$" },
        "contract_version": { "type": "string", "pattern": "^1\\.[0-9]+$" },
        "source_files": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["upstream_path", "vendor_path", "blob_sha1"],
            "additionalProperties": false,
            "properties": {
              "upstream_path": { "type": "string" },
              "vendor_path": { "type": "string" },
              "blob_sha1": { "type": "string", "pattern": "^[a-f0-9]{40}$" }
            }
          }
        },
        "distilled_files": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["local_path", "content_sha256"],
            "additionalProperties": false,
            "properties": {
              "local_path": { "type": "string" },
              "content_sha256": { "type": "string", "pattern": "^sha256:[a-f0-9]{64}$" }
            }
          }
        }
      }
    },
    "VendorManifestEntry": {
      "type": "object",
      "required": ["component", "transpiler_output_hash", "last_verified_at", "source_files"],
      "additionalProperties": false,
      "properties": {
        "component": { "type": "string" },
        "transpiler_output_hash": { "type": "string", "pattern": "^sha256:[a-f0-9]{64}$" },
        "last_verified_at": { "type": "string", "format": "date-time" },
        "source_files": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["upstream_path", "vendor_path", "blob_sha1"],
            "additionalProperties": false,
            "properties": {
              "upstream_path": { "type": "string" },
              "vendor_path": { "type": "string" },
              "blob_sha1": { "type": "string", "pattern": "^[a-f0-9]{40}$" }
            }
          }
        }
      }
    },
    "VerificationResult": {
      "type": "object",
      "required": ["status", "component", "semantic_hash_match", "field_diffs", "latency_ms"],
      "additionalProperties": false,
      "properties": {
        "status": { "enum": ["PASS", "FAIL", "STALE", "DRIFT", "MISSING_SOURCE", "CONTRACT_VERSION_MISMATCH"] },
        "component": { "type": "string" },
        "semantic_hash_match": { "type": "boolean" },
        "field_diffs": {
          "type": "array",
          "items": {
            "type": "object",
            "required": ["field", "expected", "actual", "severity"],
            "additionalProperties": false,
            "properties": {
              "field": { "type": "string", "enum": ["mechanism", "target_phases", "local_files", "excerpt_signatures", "source_files", "distilled_files"] },
              "expected": { "type": "string" },
              "actual": { "type": "string" },
              "severity": { "enum": ["ERROR", "WARNING", "INFO"] }
            }
          }
        },
        "latency_ms": { "type": "integer", "minimum": 0 },
        "artifact_transpiled_at": { "type": "string", "format": "date-time" },
        "manifest_generated_at": { "type": "string", "format": "date-time" }
      }
    }
  },
  "oneOf": [
    { "$ref": "#/definitions/ComponentManifestFrontmatter" },
    { "$ref": "#/definitions/VendorManifestEntry" },
    { "$ref": "#/definitions/VerificationResult" }
  ]
}
```

---

### Decision 3: Migration Strategy — Fail-Fast with Dry-Run and Allow-List

**Problem**: Existing `build/compiled/` artifacts lack `semantic_hash`. Gate must not be advisory.

**Solution**: 
1. **`build_skills.py --migrate-legacy`** (dry-run by default):
   - Reads all existing `build/compiled/*/component.md`
   - Computes `semantic_hash` from current extracted fields
   - Shows what would change (frontmatter additions only, no excerpt modifications)
   - With `--apply`: writes updated frontmatter, updates `provenance.json`

2. **Gate behavior**:
   - `--strict` mode (default after migration): **FAIL** if `contract_version` present but `semantic_hash` missing
   - `--allow-list component-id` to skip specific components during transition
   - Feature flag: `ALLROUNDER_VERIFY_TRANPILER=1` (opt-in initially)

3. **Migration sequence**:
   ```bash
   # 1. Dry-run preview
   python3 scripts/build_skills.py --compile --offline --migrate-legacy
   
   # 2. Apply migration
   python3 scripts/build_skills.py --compile --offline --migrate-legacy --apply
   
   # 3. Verify gate passes
   python3 skills/allrounder-workflow/bin/allrounder.py check-gate --verify-transpiler-fidelity --offline --strict
   
   # 4. Enable in CI (check-workspace.sh)
   ```

---

### Decision 4: Independent Verification — Pre-Declared Semantic Contracts

**Problem**: Self-certification tautology (transpiler hashes its own output, manifest written by transpiler).

**Solution**: Pre-declared semantic contracts in `upstream-sources.json`.

**Schema Extension** (added to each `adopted` entry):

```json
{
  "mechanism": "DEFINE->SHIP lifecycle, interview-me...",
  "target_phases": ["P1", "P2", "P3"],
  "upstream_paths": ["skills/**", "commands/**"],
  "local_files": ["skills/allrounder-p3-spec/SKILL.md", "..."],
  "semantic_contract": {
    "version": "1.0",
    "expected_hash": "sha256:f7e8d9c0b1a2...",
    "extraction_rules": {
      "mechanism": "first H1 in SKILL.md or adopted.mechanism verbatim",
      "target_phases": "adopted.target_phases verbatim",
      "local_files": "adopted.local_files verbatim",
      "excerpt_signatures": "SHA-256 of excerpt(content) per matched file"
    }
  }
}
```

**Verification Flow**:
1. Maintainer runs `vendor_upstream.py` → fetches upstream at pinned SHA
2. Maintainer runs **independent reference extractor** (could be `scripts/verify_transpiler.py` with different parsing strategy) → computes `expected_hash`
3. `expected_hash` committed to `upstream-sources.json` as `semantic_contract.expected_hash`
4. `build_skills.py` transpiles → produces `actual_hash`
5. Build gate: **three-way equality** → `expected_hash == actual_hash == verifier_hash` (if verifier runs)

**Fallback**: If `semantic_contract` absent (legacy), gate uses `actual_hash == manifest.transpiler_output_hash` with warning.

---

### Decision 5: Split `upstream_files` → `source_files[]` + `distilled_files[]`

**Problem**: `blob_sha1` certifies vendor snapshot but `local_path` pointed to distilled `skills/` file.

**Solution**: Two separate arrays in `component.md` frontmatter and vendor manifest.

**`source_files[]`** (Reference Plane — from vendor manifest):
```yaml
source_files:
  - upstream_path: "skills/DEFINE_SHIP.md"
    vendor_path: "vendor/upstream/addyosmani__agent-skills/skills/DEFINE_SHIP.md"
    blob_sha1: "a1b2c3d4e5f6..."
  - upstream_path: "commands/interview_me.toml"
    vendor_path: "vendor/upstream/addyosmani__agent-skills/commands/interview_me.toml"
    blob_sha1: "f6e5d4c3b2a1..."
```

**`distilled_files[]`** (Product Plane — the actual runtime artifacts):
```yaml
distilled_files:
  - local_path: "skills/allrounder-p3-spec/SKILL.md"
    content_sha256: "sha256:f7e8d9c0b1a2..."
  - local_path: "workflows/allrounder/templates/SPEC.template.md"
    content_sha256: "sha256:a1b2c3d4e5f6..."
```

**Gate verifies both**:
- `source_files[].blob_sha1` matches vendor manifest
- `distilled_files[].content_sha256` matches actual `skills/` file content

---

### Decision 6: `transpiled_at` Bound to Vendor Manifest `generated_at`

**Problem**: Forgeable timestamp.

**Solution**:
- `build_skills.py` reads `vendor-manifest.json` `generated_at` (ISO8601 with timezone, set by `vendor_upstream.py`)
- Sets `transpiled_at = manifest.generated_at` (or `generated_at + build_duration`)
- Gate verifies: `artifact.transpiled_at` ≈ `manifest.generated_at` (within ±5 minutes tolerance)
- Rejects artifacts where `transpiled_at` > `now + 1 hour` or `transpiled_at` < `manifest.generated_at - 1 hour`

---

### Decision 7: Field-Level Diff Output — Structured and Machine-Readable

**`VerificationResult` schema** (from contract) includes `field_diffs[]`:
```json
{
  "field": "mechanism",
  "expected": "DEFINE->SHIP lifecycle...",
  "actual": "SHIP lifecycle...",
  "severity": "ERROR"
}
```

**Gate output**:
- Human-readable: `Component 01-spec-driven: FAIL — mechanism mismatch (ERROR), target_phases match`
- Machine-readable (`--json`): Full `VerificationResult` object for CI parsing

---

### Decision 8: Contract Versioning — SemVer-Like Policy

- `contract_version: "1.0"` in artifact frontmatter
- **MAJOR** (1.x → 2.0): Breaking changes (field removed, hash algorithm changed) → gate **REJECTS**
- **MINOR** (1.0 → 1.1): Additive fields only → gate **ACCEPTS**, ignores unknown fields
- **PATCH** (1.0 → 1.0.1): Bugfixes, clarifications → transparent

**Gate validates**: `artifact.contract_version` MAJOR == `gate.supported_contract_version` MAJOR

---

### Decision 9: Gate Runs on Every CI Build

**Decision**: Gate runs on **every CI build** (catches transpiler regressions).

**Rationale**: 
- `vendor-manifest.json` is committed to repo
- `build_skills.py` reads committed manifest
- All three (`vendor_upstream.py`, `build_skills.py`, gate) run offline
- ~2-3s overhead acceptable for CI

**`check-workspace.sh` integration**:
```bash
python3 scripts/build_skills.py --compile --offline --contract-version 1.0
python3 skills/allrounder-workflow/bin/allrounder.py check-gate --verify-transpiler-fidelity --offline --strict
```

---

### Decision 10: Configuration File — `.egm/transpiler-fidelity.yaml`

```yaml
contract_version: "1.0"
semantic_hash_algorithm: "sha256-canonical-json-v1"
max_staleness_days: 7
gate_policy: "BLOCK"  # BLOCK | WARN | DEGRADE
allow_list: []
time_tolerance_minutes: 5
verify_skills_metadata: true
```

---

## Critical User Journeys (CUJs) — Updated

### CUJ 1: Maintainer Syncs Upstream Source (Unchanged)

### CUJ 2: CI Build Validates Transpiler Fidelity (Updated)

*   **Given**: PR modifies `build_skills.py` transpiler logic or `upstream-sources.json` adopted paths
*   **When**: CI runs `python3 scripts/build_skills.py --compile --offline && python3 skills/allrounder-workflow/bin/allrounder.py check-gate --verify-transpiler-fidelity --offline --strict`
*   **Then**:
    - If three-way equality holds (`expected_hash == actual_hash == verifier_hash`): build passes
    - If semantic hash diverges: build fails with field-level diff
    - If `contract_version` mismatch: build fails with version error
    - No merge until transpiler fixed or manifest/contract intentionally updated

### CUJ 3: Agent Implements Skill Using Only Self-Describing Artifact (Updated)

*   **Given**: Agent enters Phase 5 to implement a skill derived from upstream mechanism
*   **When**: Agent reads distilled `skills/` file (e.g., `skills/allrounder-p3-spec/SKILL.md`)
*   **Then**:
    - Artifact frontmatter contains `source_sha`, `transpiled_at`, `semantic_hash`, `contract_version`, `distilled_files[]`
    - Agent verifies `transpiled_at` ≈ `vendor_manifest.generated_at` (within tolerance)
    - Agent verifies `distilled_files[].content_sha256` matches file content
    - Agent trusts artifact fidelity — no need to read upstream source
    - Implementation proceeds with zero dual-plane burden

### CUJ 4: Maintainer Migrates Legacy Artifacts

*   **Given**: First time enabling verification gate
*   **When**: Maintainer runs migration sequence
*   **Then**:
    - Dry-run shows exactly what frontmatter will be added
    - Apply writes `semantic_hash`, `contract_version`, `source_files[]`, `distilled_files[]`
    - Gate passes on all migrated components
    - CI enabled with `--strict`

---

## Technical Plan (Architecture) — Updated

### High-Level Data Flow (Updated)

```text
┌─────────────────────┐     ┌──────────────────────┐     ┌─────────────────────┐
│  Upstream Repos     │────▶│  vendor_upstream.py  │────▶│  vendor/upstream/   │
│  (pinned SHA)       │     │  (fetch, license     │     │  (vendor snapshot)  │
│                     │     │   gate, blob SHA-1)  │     │  + vendor-manifest  │
└─────────────────────┘     └──────────────────────┘     └──────────┬──────────┘
                                                                     │
                         ┌───────────────────────────────────────────┘
                         ▼
┌─────────────────────┐     ┌──────────────────────┐     ┌─────────────────────┐
│  upstream-sources   │────▶│  build_skills.py     │────▶│  build/compiled/    │
│  .json (registry)   │     │  (transpile,         │     │  component.md       │
│  + semantic_contract│     │   semantic hash)     │     │  + provenance.json  │
└─────────────────────┘     └──────────────────────┘     └──────────┬──────────┘
                                                                     │
                          ┌──────────────────────────────────────────┘
                          ▼
                 ┌──────────────────────┐
                 │ check-gate           │
                 │ --verify-transpiler  │
                 │ -fidelity            │
                 │ (3-way equality)     │
                 └──────────┬───────────┘
                            │
              ┌─────────────┴─────────────┐
              ▼                           ▼
       ┌───────────────┐           ┌───────────────┐
       │ BUILD PASS    │           │ BUILD FAIL    │
       │ 3-way match   │           │ Field diff    │
       └───────────────┘           └───────────────┘
                            │
                            ▼
                 ┌──────────────────────┐
                 │ export_plugin_repo.py│
                 │ (skills/ + metadata) │
                 └──────────┬───────────┘
                            ▼
                 ┌──────────────────────┐
                 │ User Workspace       │
                 │ (skills/ + metadata) │
                 └──────────────────────┘
```

---

### Component Changes — Updated

#### 1. `scripts/build_skills.py` (Modify)
- **Type**: Python transpiler script
- **Proposed Changes**:
  - Add `compute_semantic_hash(extracted_fields: dict) -> str` — pure function, fully specified algorithm
  - Add `excerpt_signature(content: str) -> str` — SHA-256 of `excerpt(content)`
  - In `transpile_component()`: 
    - Compute `semantic_hash` from exact `ExtractedFields` structure
    - Compute `excerpt_signatures` dict keyed by vendor path
    - Emit new frontmatter: `source_sha`, `source_path`, `transpiled_at` (from manifest), `semantic_hash`, `contract_version`, `source_files[]`, `distilled_files[]`
    - Update `provenance.json` with `semantic_hash`, `contract_version`, `source_files`, `distilled_files`
  - Add `--contract-version` CLI arg (default "1.0")
  - Add `--migrate-legacy` flag (dry-run default, `--apply` to write)
  - Read `vendor-manifest.json` `generated_at` for `transpiled_at`

#### 2. `scripts/vendor_upstream.py` (Modify)
- **Type**: Python vendor snapshot script
- **Proposed Changes**:
  - In `_write_snapshot()`: read `build/compiled/` artifacts, extract `semantic_hash` per component
  - Extend manifest entry with `transpiler_output_hash`, `last_verified_at`, `source_files[]`
  - Add `generated_at` (ISO8601 with timezone) to manifest root
  - Add `--verify-transpiler` flag to cross-check manifest vs artifacts
  - **Freeze `source_file_shas`**: manifest written once by vendor_upstream; transpiler reads only

#### 3. `scripts/verify_transpiler.py` (Create — New Independent Verifier)
- **Type**: Python independent extraction script
- **Purpose**: Different parsing strategy (frontmatter + AST-based for .py/.js, regex for .toml/.md) to compute independent `expected_hash`
- **Interface**: `python3 scripts/verify_transpiler.py --repo <owner/repo> --sha <pinned> --contract <upstream-sources.json> --output <expected_hash.json>`
- **Use**: Maintainer runs to populate `semantic_contract.expected_hash` in `upstream-sources.json`

#### 4. `skills/allrounder-workflow/bin/allrounder.py` (Modify)
- **Type**: Python CLI workflow orchestrator
- **Proposed Changes**:
  - Add `check-gate --verify-transpiler-fidelity` subcommand
  - Implement three-way equality check:
    1. `artifact.semantic_hash` vs `manifest.transpiler_output_hash`
    2. If `semantic_contract` exists: `artifact.semantic_hash` vs `contract.expected_hash`
    3. If verifier ran: `artifact.semantic_hash` vs `verifier_hash`
  - Field-level diff: recompute per-field sub-hashes (mechanism, phases, files, excerpts)
  - Add `--max-staleness-days` (default 7), `--strict`, `--allow-list`, `--contract-version`, `--json`
  - Time tolerance: ±5 min between `transpiled_at` and `manifest.generated_at`
  - Structured JSON logging for observability
  - Integrate with existing `run_check_gate()` flow

#### 5. `.egm/transpiler-contract-v1.json` (Create)
- **Type**: JSON Schema (as defined in Decision 2)
- **Published before implementation**

#### 6. `.egm/transpiler-fidelity.yaml` (Create)
- **Type**: YAML config (as defined in Decision 10)

#### 7. `skills/allrounder-workflow/references/verification-gate.md` (Modify)
- **Add section**: "Transpiler Fidelity Verification" with gate semantics, schemas, migration guide

#### 8. `workflows/allrounder/tests/test_allrounder.py` (Modify)
- Test semantic hash determinism (test vector from Decision 1)
- Test gate PASS (three-way equality)
- Test gate FAIL with field-level diff
- Test gate STALE (transpiled_at outside tolerance)
- Test gate CONTRACT_VERSION_MISMATCH
- Test migration dry-run and apply
- Test backward compat (legacy artifacts without semantic_hash)

#### 9. `scripts/check-workspace.sh` (Modify)
- Add `python3 scripts/build_skills.py --compile --offline --contract-version 1.0`
- Add `python3 skills/allrounder-workflow/bin/allrounder.py check-gate --verify-transpiler-fidelity --offline --strict`

#### 10. `scripts/export_plugin_repo.py` (Modify)
- **Change**: Propagate `semantic_hash`, `source_sha`, `transpiled_at`, `contract_version`, `distilled_files[]` to distilled `skills/` files
- **Method**: Add frontmatter or sidecar `.meta.json` to each `skills/` file

---

## Verification Plan — Updated

- **Contract Publication**: `.egm/transpiler-contract-v1.json` exists and validates against test vectors
- **Compilation/Build**: `python3 scripts/build_skills.py --compile --offline` completes without errors
- **Migration Dry-Run**: `python3 scripts/build_skills.py --compile --offline --migrate-legacy` shows expected changes
- **Migration Apply**: `python3 scripts/build_skills.py --compile --offline --migrate-legacy --apply` updates all artifacts
- **Gate PASS**: `python3 skills/allrounder-workflow/bin/allrounder.py check-gate --verify-transpiler-fidelity --offline --strict` exits 0
- **Gate FAIL**: Introduce semantic drift in `build_skills.py` → verify gate fails with field-level diff
- **Gate STALE**: Manually set `transpiled_at` > 7 days → verify STALE verdict
- **Gate CONTRACT_VERSION_MISMATCH**: Set `contract_version: "2.0"` → verify version rejection
- **Unit Tests**: `python3 -m pytest workflows/allrounder/tests/test_allrounder.py -v` (85%+ coverage)
- **Static Analysis**: `ruff check scripts/build_skills.py skills/allrounder-workflow/bin/allrounder.py scripts/vendor_upstream.py scripts/verify_transpiler.py`
- **E2E/Integration**: 
  1. Full build: `./scripts/check-workspace.sh`
  2. Upstream sync via `vendor_upstream.py` → re-transpile → gate passes
  3. Verify `skills/` distilled artifacts contain semantic hash metadata
  4. Run `scripts/verify_transpiler.py` → populate `semantic_contract` → gate validates three-way equality

---

*Drafted with EGM — Approved for Implementation*
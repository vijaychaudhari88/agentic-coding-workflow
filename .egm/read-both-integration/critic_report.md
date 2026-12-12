# Build-Time Transpiler Fidelity Verification — Design Stress-Test Report

**Review Mode:** CONSOLIDATED (Uninterrupted Full Flow)  
**Lens:** DESIGN — API contracts, data structures, module boundaries, error handling, extensibility, configuration surface, failure modes  
**Target Range:** FeatureRange only (lines 1–245) — "Overview" through "Alternatives Considered"

---

## Executive Summary

This design **pivots correctly** from the fatally flawed Cross-Plane Integration Layer to a build-time verification gate. The direction is sound: self-describing artifacts + mandatory build gate + semantic hashing is the right architecture. However, the design as written has **three Blockers**, **six Major risks**, and **four Nits** that will cause implementation drift, silent acceptance of stale artifacts, or operational confusion if not fixed before code lands.

The most critical issue: **the design defines no Cross-Plane Contract v1 schema** — the `semantic_hash` input fields are underspecified, the `component.md` frontmatter schema is incomplete, and the vendor manifest extension lacks a versioned JSON Schema. Without an explicit contract, the transpiler, the gate, and the artifact consumers (agents) will silently diverge.

---

## Findings

### 1. [Blocker] No Explicit Cross-Plane Contract Schema (API Contract)

**Dimension:** API Contracts / Module Boundaries  
**Location:** Lines 172, 176–182, 285–291

The design proposes `semantic_hash` as SHA-256 of "canonical JSON of `{mechanism, target_phases, local_files, excerpt_signatures}`" (line 172) and new frontmatter fields (lines 162–171), but **no JSON Schema or TypeScript interface defines**:
- The exact shape of `excerpt_signatures` (array of objects? object keyed by path? string concatenation?)
- Required vs. optional fields in `component.md` frontmatter
- The `upstream_files` array structure (line 167–171 shows `upstream_path`, `blob_sha1`, `local_path` — but `local_path` points to `skills/`, not `vendor/upstream/`)
- `VendorManifestEntry` extension schema (lines 176–182 show `transpiler_output_hash`, `last_verified_at`, `upstream_files` — but `upstream_files` structure differs from component.md's)

**Evidence from codebase:**  
- `build_skills.py` line 300: `excerpt_sha256` is computed per-file as `hashlib.sha256(files[rel].encode("utf-8")).hexdigest()` — but the design says "SHA-256 of each matched file's first 500 lines (stable excerpt)" (line 172). These differ: full file vs. first 500 lines.
- `vendor_upstream.py` line 295: manifest `files` entries have `upstream_path`, `local_path`, `blob_sha1` (git blob SHA-1). The design's `upstream_files` in component.md (line 167–171) mirrors this but `local_path` would point to `skills/` — a different namespace.
- No `contract_version` field exists in current `component.md` frontmatter (see `build_skills.py` lines 248–259).

**Risk:** Transpiler v1.0 emits hash over fields {A,B,C}; gate v1.1 expects {A,B,C,D} → silent mismatch or false negative. Agents read `semantic_hash` but cannot validate it against a schema.

**Mitigation Required:**
- Publish `.egm/transpiler-contract-v1.json` (JSON Schema) **before** any implementation (design line 285–291 acknowledges this but it's a deliverable, not a prerequisite)
- Define `ComponentManifest` (frontmatter + body), `VendorManifestEntry`, `VerificationResult` schemas with `required` fields, `additionalProperties: false`
- Version the contract in the schema `id` (e.g., `"$id": "https://allrounder.dev/schemas/transpiler-contract-v1.json"`)

---

### 2. [Blocker] Semantic Hash Algorithm Underspecified — Non-Determinism Guaranteed

**Dimension:** Data Integrity / Determinism  
**Location:** Lines 67–69 (Open Question 1), 172, 306

The design lists three algorithm options (a/b/c) as an **Open Question** but proceeds to specify implementation details assuming (a) "SHA-256 of canonical JSON". However:
- **"Canonical JSON" is not defined**: Key ordering? Whitespace? Unicode normalization? Float formatting? Python's `json.dumps(..., sort_keys=True)` is canonical-ish but not a standard.
- **`excerpt_signatures` composition is ambiguous**: "SHA-256 of each matched file's first 500 lines" — concatenated how? Sorted by path? Newline-delimited? JSON array of `{path, hash}`?
- **`target_phases` ordering**: `adopted.get("target_phases")` from registry is a list; is order significant? The transpiler sorts files (line 271) but not phases.
- **No test vector**: The design has no "given this input, expect this hash" example.

**Evidence from codebase:**  
- `build_skills.py` line 300 uses `hashlib.sha256(files[rel].encode("utf-8")).hexdigest()` on **full file content**, not first 500 lines.
- `vendor_upstream.py` line 85–89 uses git blob SHA-1 (with `blob <len>\0` prefix) — a different canonicalization.
- `allrounder.py` line 1056 uses `hashlib.sha256()` on raw bytes with `\0` delimiters for fingerprinting.

**Risk:** Two compliant implementations produce different hashes for the same upstream source. The gate passes on maintainer's machine, fails on CI (or vice versa).

**Mitigation Required:**
- Pick **one algorithm** and specify it fully: `json.dumps(obj, separators=(",", ":"), sort_keys=True, ensure_ascii=False)` + exact field set + exact concatenation order
- Add a **test vector** in the design: minimal `adopted` entry → expected `semantic_hash`
- Implement `compute_semantic_hash()` as a **pure function** with its own unit test (design line 296–297 mentions this but as afterthought)

---

### 3. [Blocker] Backward Compatibility "Warn but Pass" Defeats the Gate

**Dimension:** Security / Enforcement Integrity  
**Location:** Lines 184, 239–242, 300

The design explicitly states: "Gate warns but passes if `semantic_hash` or `transpiler_output_hash` missing" (line 184, 241). This **makes the gate advisory-only for all existing artifacts** until every component is re-transpiled.

**Evidence from codebase:**  
- `build/compiled/` currently has **zero** `semantic_hash` fields (see `build_skills.py` lines 248–259 — frontmatter has `name`, `kind`, `origin_repo`, `origin_sha`, `origin_source`, `license`, `mechanism`, `target_phases`, `component` only)
- `vendor-manifest.json` currently has **zero** `transpiler_output_hash` fields (see vendor-manifest.json lines 5–770 — entries have `id`, `repo`, `sha`, `vendored_at`, `license`, `status`, `skip_reason`, `files[]`)
- The design's CUJ 2 (line 90) shows CI running the gate on PRs that modify `build_skills.py` — but the gate will **pass** because artifacts lack the new fields

**Risk:** The gate is enabled (opt-in via flag, line 240), CI goes green, maintainers believe verification works — but it's a no-op for 100% of existing components. Drift goes undetected.

**Mitigation Required:**
- **Require migration before gate enables**: `check-workspace.sh` must run a one-time re-transpile (or `build_skills.py --compile --migrate-legacy`) that populates `semantic_hash` on all existing `component.md` and updates `vendor-manifest.json`
- Gate should **fail** (not warn) when `contract_version` is present but `semantic_hash` is missing — distinguishes "legacy artifact" from "new artifact with missing field"
- Add `--strict` mode to gate that fails on any missing field; make `--strict` the default after migration

---

### 4. [Major] `excerpt_signatures` Uses First 500 Lines — Unstable for Generated/Minified Files

**Dimension:** Data Integrity / False Positives  
**Location:** Line 172

"SHA-256 of each matched file's first 500 lines (stable excerpt)" assumes:
- Files have stable line ordering in first 500 lines
- First 500 lines capture semantic identity
- Line endings are normalized

**Counterexamples in codebase:**
- `vendor/upstream/addyosmani__agent-skills/evals/cases/*.json` — minified JSON, single line > 500 chars, first 500 lines = entire file (OK but wasteful)
- `vendor/upstream/mattpocock__skills/skills/**/SKILL.md` — frontmatter + body; first 500 lines may capture only frontmatter for large skills
- Generated files (e.g., `scripts/validate-versions.js`) may have volatile headers (timestamps, version numbers) in first 50 lines

**Better approach:** Hash the **semantic content** the transpiler actually extracts: the `excerpt()` output (which already applies `MAX_EXCERPT_LINES`/`MAX_EXCERPT_BYTES` truncation). This is what agents actually read. If the excerpt changes, the artifact's utility changes — that's the signal we want.

**Evidence from codebase:**  
- `build_skills.py` lines 207–214: `excerpt()` truncates by `MAX_EXCERPT_LINES` (default 0 = no limit) and `MAX_EXCERPT_BYTES` (default 0 = no limit)
- Line 275: `excerpt(files[rel])` is what gets written to `component.md` body
- Line 300: `excerpt_sha256` hashes **full file**, not excerpt

**Mitigation Required:**
- Define `excerpt_signatures` as `SHA-256(excerpt(content))` for each file — matches what agents see
- Or: include the **rendered excerpt text** directly in the canonical hash input (more transparent, larger but deterministic)

---

### 5. [Major] `transpiled_at` Freshness Check Has No Authority Source

**Dimension:** Trust Boundaries / Time Authority  
**Location:** Lines 102–103, 196, 240

CUJ 3 (line 102): "Agent verifies `transpiled_at` is recent (configurable threshold, e.g., <7 days)". But:
- `transpiled_at` is **written by the transpiler** (line 164) — a compromised or misconfigured build machine can write any timestamp
- No cryptographic binding between `transpiled_at` and the vendor manifest's `vendored_at` or git commit timestamps
- `--max-staleness-days` (line 196) is a **local policy**, not a verified property

**Evidence from codebase:**  
- `vendor_upstream.py` line 301: `vendored_at` is `dt.date.today().isoformat()` — local date, no timezone, no git commit time
- `build_skills.py` has no timestamp generation; `transpiled_at` would be `datetime.now(timezone.utc).isoformat()` — also local clock

**Risk:** Agent in user workspace sees `transpiled_at: "2026-12-11T10:00:00Z"`, trusts artifact. Actual transpile was 2025-01-01; timestamp was forged or clock was wrong. No way to detect.

**Mitigation Required:**
- Bind `transpiled_at` to **vendor manifest's `generated_at`** (which is ISO8601 with timezone, line 406 of `vendor_upstream.py`)
- Gate verifies: `component.md.transpiled_at` ≈ `vendor-manifest.generated_at` (within build duration tolerance)
- Reject artifacts where `transpiled_at` > `now + 1 hour` or `transpiled_at` < `vendor_manifest.generated_at - 1 hour`

---

### 6. [Major] No Field-Level Diff Output Specification

**Dimension:** Error Handling / Developer Experience  
**Location:** Lines 93, 193–194

"Print field-level diff" (line 194) — but **no diff format is specified**. The gate compares two hashes; on mismatch, it must reconstruct which extracted field diverged.

**Evidence from codebase:**  
- `build_skills.py` `transpile_component()` returns `record` with `mechanism`, `target_phases`, `local_files`, `files[]` (with `excerpt_sha256`), `origin` (line 296–305)
- `vendor_upstream.py` manifest has `files[]` with `blob_sha1` (line 295)
- The transpiler's `excerpt_sha256` (full file) ≠ vendor's `blob_sha1` (git blob) — different algorithms, different inputs

**Risk:** Gate fails with "semantic hash mismatch for component 01-spec-driven" — maintainer has no actionable info. Must manually re-transpile and diff entire `component.md`.

**Mitigation Required:**
- Define `VerificationResult` schema (line 290) with `field_diffs: [{field, expected, actual, severity}]`
- Gate must re-compute semantic hash **per field** (mechanism, phases, files, excerpts) and report which sub-hash diverged
- Output machine-readable JSON (`--json`) for CI parsing

---

### 7. [Major] `upstream_files` in Artifact Frontmatter Points to Wrong Location

**Dimension:** Data Structures / Module Boundaries  
**Location:** Lines 167–171

```yaml
upstream_files:
  - upstream_path: <path>
    blob_sha1: <from vendor-manifest>
    local_path: <target in skills/>
```

**Problem:** `local_path: <target in skills/>` is the **product plane** destination. But `blob_sha1` comes from `vendor-manifest.json` which records `local_path: vendor/upstream/...`. The artifact now claims the upstream file's blob SHA-1 corresponds to the `skills/` file — which is **false** (the `skills/` file is a distilled/transformed version).

**Evidence from codebase:**  
- `export_plugin_repo.py` lines 227–240: rewrites `upstream-sources.json` `local_files` from `workflows/allrounder/...` → `skills/...` paths
- `vendor_upstream.py` line 289: `local_path` = `vendor/upstream/<dirname>/<rel>`
- `build_skills.py` line 286: source locations documented as `vendor/upstream/<dirname>/<rel>`

**Risk:** Agent or auditor reads `component.md`, sees `upstream_files[0].local_path = "skills/allrounder-p3-spec/SKILL.md"`, `blob_sha1 = "abc123..."`, checks `vendor/upstream/.../skills/.../SKILL.md` — hash matches. But the actual `skills/` file has different content (distilled). The `blob_sha1` certifies the **vendor snapshot**, not the skill file.

**Mitigation Required:**
- Split into two arrays:
  - `source_files[]`: `{upstream_path, vendor_path, blob_sha1}` — from vendor manifest
  - `target_files[]`: `{local_path, content_sha256}` — the distilled product files
- Or: rename `upstream_files` to `source_files`, keep `local_path` as `vendor/upstream/...` path, add separate `distilled_files[]`

---

### 8. [Major] Contract Versioning Strategy Missing — How to Evolve?

**Dimension:** Extensibility / API Evolution  
**Location:** Lines 69 (Open Question 3), 166, 272, 291

- `contract_version: "1.0"` in frontmatter (line 166)
- `--contract-version` CLI arg (line 257, 272)
- `VerificationResult` schema versioned (line 290)

But **no versioning policy**: 
- Is `1.0` → `1.1` backward compatible? (additive fields only?)
- Does gate reject `contract_version != expected`?
- How does transpiler emit multiple versions for gradual rollout?
- What happens when `semantic_hash` algorithm changes (v1 → v2)?

**Evidence from codebase:**  
- `vendor_upstream.py` line 407: manifest has `"schema_version": "1.0.0"` — but no code reads/validates it
- `allrounder.py` line 1236: receipt has `"schema_version": "2.0.0"` with v1 fallback (lines 1235–1246)
- No precedent for multi-version contract coexistence in this codebase

**Mitigation Required:**
- Define **SemVer-like policy**: MAJOR = breaking (gate rejects), MINOR = additive (gate accepts, ignores unknown fields), PATCH = bugfix (transparent)
- Gate validates: `artifact.contract_version` MAJOR == `gate.supported_contract_version` MAJOR
- Transpiler emits `contract_version` in both artifact and manifest; gate reads both

---

### 9. [Major] Open Question 2 (CI vs. Sync-Only) Unresolved — Changes Gate Semantics

**Dimension:** Operational Model / Configuration Surface  
**Location:** Line 68

"Should the build gate run on every CI build, or only on `vendor-upstream` sync?"

- **Every CI build**: Catches transpiler regressions (logic bugs, dependency updates), but re-hashes 2,205 files on every PR (~2-3s per design line 238)
- **Sync-only**: Fast incremental dev, but a broken transpiler merged to main goes undetected until next sync

**Current codebase:** `check-workspace.sh` line 41 runs `build_skills.py --compile --dry-run --offline` on **every** check. The design line 306 proposes adding the gate to `check-workspace.sh` after build.

**Risk:** If gate runs every CI, `vendor-upstream.py` must not be a prerequisite (offline mode). But `vendor_upstream.py` writes the manifest the gate reads — chicken/egg.

**Mitigation Required:**
- Decide and document: **Gate runs on every CI build** (catches transpiler drift). `vendor-manifest.json` is committed to repo (it is, line 3 of vendor-manifest.json). Gate reads committed manifest.
- `vendor_upstream.py` updates manifest; `build_skills.py` reads it; gate compares. All three can run offline.

---

### 10. [Major] Migration Strategy (Open Question 5) Has No Rollback Plan

**Dimension:** Rollout & Rollback / Operational Safety  
**Location:** Line 71, 239–242

"Migration strategy for existing `build/compiled/` artifacts — re-transpile all on first gate enablement?"

**Missing:**
- What if re-transpile changes artifacts (legitimate transpiler improvement)? Gate fails → maintainer must update manifest → but manifest update requires intent
- No "dry-run migration" mode to preview changes
- No way to disable gate for specific components during transition
- Feature flag `ALLROUNDER_VERIFY_TRANPILER=1` (typo: TRANPILER, line 240) is global, not per-component

**Evidence from codebase:**  
- `check-workspace.sh` is the enforcement point; adding gate there makes it mandatory for all contributors
- `build_skills.py` `--compile` mode **deletes and rebuilds** `build/compiled/` (lines 411–431) — re-transpile is destructive

**Mitigation Required:**
- Add `build_skills.py --migrate-legacy` that: computes `semantic_hash` for existing artifacts, writes to frontmatter, updates manifest, **without** changing excerpt content
- Gate supports `--allow-list component-id` to skip specific components during transition
- Fix typo: `ALLROUNDER_VERIFY_TRANPILER` → `ALLROUNDER_VERIFY_TRANPILER` (line 240)

---

### 11. [Nit] Configuration Surface is Still Implicit — No `transpiler-fidelity.yaml`

**Dimension:** Configuration Surface / Discoverability  
**Location:** Lines 240 (feature flag only), 285 (contract schema file)

The design adds:
- `ALLROUNDER_VERIFY_TRANPILER=1` env var (line 240)
- `--max-staleness-days` CLI flag (line 196)
- `--contract-version` CLI flag (line 272)
- `.egm/transpiler-contract-v1.json` schema file (line 285)

But **no single config file** an operator can read. The Cross-Plane Design review (`.egm/read-both-integration/review-egm-design.md`, finding #8) already flagged this for the previous design — same issue persists.

**Mitigation Required:** Add `.egm/transpiler-fidelity.yaml`:
```yaml
contract_version: "1.0"
semantic_hash_algorithm: "sha256-canonical-json-v1"
max_staleness_days: 7
gate_policy: "BLOCK"  # BLOCK | WARN | DEGRADE
allow_list: []
```

---

### 12. [Nit] No Observability / Structured Logging for Gate

**Dimension:** Operability / Debugging  
**Location:** Not mentioned

The Cross-Plane Design review (finding #9) flagged: "No logging, metrics, or tracing specified". This design repeats the omission.

**Required:** Gate emits structured JSON log lines:
```json
{"event": "transpiler_fidelity_check", "component": "01-spec-driven", "status": "PASS|FAIL|STALE", "latency_ms": 42, "semantic_hash_match": true, "transpiled_at": "2026-12-11T10:00:00Z", "staleness_days": 1}
```

---

### 13. [Nit] SHA-1 in Vendor Manifest vs. SHA-256 in Semantic Hash — Algorithm Inconsistency

**Dimension:** Cryptographic Hygiene  
**Location:** Line 169 (`blob_sha1`), 172 (SHA-256), 295 (vendor manifest uses SHA-1)

The Cross-Plane Design review (finding #10) flagged SHA-1 deprecation. This design **keeps `blob_sha1` in vendor manifest** (line 169) but uses SHA-256 for semantic hash. Two algorithms, no abstraction.

**Evidence from codebase:**  
- `vendor_upstream.py` line 85–89: `git_blob_sha1()` uses SHA-1 with git blob prefix
- `build_skills.py` line 300: `excerpt_sha256` uses SHA-256 on raw UTF-8

**Mitigation Required:** 
- Abstract `HashAlgorithm` type; store `algorithm: "sha256"` in manifest (as Cross-Plane review recommended)
- Migrate vendor manifest to SHA-256 (git supports SHA-256 repos; blob format differs but can be computed)

---

### 14. [Nit] `skills/` Distilled Files — Open Question 4 Unresolved

**Dimension:** Module Boundaries / Data Flow  
**Location:** Line 70

"Should `skills/` distilled files also carry semantic hash metadata, or only `component.md`?"

**Answer should be YES** — `skills/` is what agents actually read (design line 99, SKILL.md line 37: "zero external source repos need to be installed"). If only `component.md` has the hash, agents in user workspaces **cannot verify** because `component.md` is not exported (line 201–202: `export_plugin_repo.py` exports only `skills/`).

**Evidence from codebase:**  
- `export_plugin_repo.py` lines 207–208: copies `skills/` and `vendor/upstream/` — but README line 110 says vendor is "reference material only: not distributed to user workspaces"
- `SKILL.md` line 37: "100% Self-Contained Skill Pack (`skills/`) — zero external source repos need to be installed"

**Mitigation Required:** 
- Propagate `semantic_hash`, `source_sha`, `transpiled_at`, `contract_version` to distilled `skills/` files (likely as frontmatter or sidecar `.meta.json`)
- Gate verifies both `build/compiled/` and `skills/` artifacts match manifest

---

## Summary Table

| # | Severity | Dimension | One-Line Risk |
|---|----------|-----------|---------------|
| 1 | Blocker | API Contracts | No explicit Cross-Plane Contract v1 schema — transpiler, gate, agents will diverge silently |
| 2 | Blocker | Data Integrity | Semantic hash algorithm underspecified ("canonical JSON", excerpt composition) — non-determinism guaranteed |
| 3 | Blocker | Enforcement | Backward compat "warn but pass" makes gate a no-op for all existing artifacts until migration |
| 4 | Major | Data Integrity | `excerpt_signatures` uses first 500 lines — unstable for generated/minified/large files |
| 5 | Major | Trust Boundaries | `transpiled_at` freshness check has no authority source — forgeable timestamp |
| 6 | Major | Error Handling | No field-level diff output specification — gate failures unactionable |
| 7 | Major | Data Structures | `upstream_files` in artifact points to `skills/` path but certifies `vendor/` blob — semantic mismatch |
| 8 | Major | Extensibility | Contract versioning strategy missing — no policy for MAJOR/MINOR/PATCH, gate behavior undefined |
| 9 | Major | Operational Model | Open Question 2 (CI vs sync-only) unresolved — changes gate semantics fundamentally |
| 10 | Major | Rollout | Migration strategy (Open Question 5) has no rollback, no dry-run, no per-component allow-list |
| 11 | Nit | Configuration | No single config file — all implicit (env vars, CLI flags, schema file) |
| 12 | Nit | Observability | No structured logging/metrics for gate — blind in production |
| 13 | Nit | Crypto Hygiene | SHA-1 in vendor manifest, SHA-256 in semantic hash — no algorithm agility |
| 14 | Nit | Module Boundaries | Open Question 4: `skills/` distilled files need semantic hash metadata (agents read skills/, not component.md) |

---

## Recommended Next Steps (Priority Order)

1. **Publish `.egm/transpiler-contract-v1.json` (JSON Schema)** with `ComponentManifest`, `VendorManifestEntry`, `VerificationResult` — **before any code changes**. This is the contract the transpiler, gate, and agents all bind to.
2. **Fully specify semantic hash algorithm** with test vector: exact field set, canonicalization rules, concatenation order, excerpt definition.
3. **Implement migration path**: `build_skills.py --migrate-legacy` that backfills `semantic_hash` on existing artifacts without changing excerpts; gate fails (not warns) on missing fields post-migration.
4. **Fix `upstream_files` semantics**: split into `source_files[]` (vendor paths + blob SHA) and `distilled_files[]` (skills/ paths + content SHA).
5. **Bind `transpiled_at` to vendor manifest `generated_at`** with tolerance window; reject clock-skew outliers.
6. **Define `VerificationResult` schema with field-level diffs** and `--json` output for CI.
7. **Resolve Open Questions 2, 4, 5** in design: CI gate on every build; `skills/` files carry metadata; migration with dry-run and allow-list.
8. **Add `.egm/transpiler-fidelity.yaml`** for all configuration.
9. **Add structured logging** to gate.
10. **Abstract hash algorithm** in vendor manifest (support SHA-256, read SHA-1 for compat).

---

The report has been written to `/data/user/0/ai.antigem/files/home/projects/agentic coding workflow/docs/designs/build-time-transpiler-fidelity-verification-review.md`.
# Build-Time Transpiler Fidelity Verification — Consolidated Review Report

**Review Mode:** CONSOLIDATED (Uninterrupted Full Flow)  
**Target:** `docs/designs/build-time-transpiler-fidelity-verification.md`  
**Date:** 2026-12-11

---

## Executive Summary

**Verdict: CONDITIONALLY APPROVED — Blockers Must Be Resolved Before Implementation**

The design correctly pivots from the fatally flawed Cross-Plane Integration Layer to a build-time verification gate. The architectural direction is sound: self-describing artifacts + mandatory build gate + semantic hashing replaces runtime dual-plane reading with zero agent burden. However, **five Blockers** and **ten Major risks** must be fixed before any code lands. The most critical issue: the design defines no Cross-Plane Contract v1 schema — without it, the transpiler, the gate, and the artifact consumers will silently diverge.

---

## Cross-Stage Findings Summary

| Stage | Lens | Blocker | Major | Nit | Key Finding |
|-------|------|---------|-------|-----|-------------|
| 5 (Initial Zoom Out) | ZOOM_OUT | 3 | 3 | 3 | YAGNI violation, unenforceable PROMPT_ONLY, TIER1_ONLY scope creep |
| 6 (Comprehension) | COMPREHENSION | 5 | 6 | 4 | Undefined terms (Component, Mechanism), CUJ 3 vs Non-Goal contradiction, missing examples |
| 7 (Critic) | DESIGN | 3 | 6 | 4 | No contract schema, hash non-determinism, warn-but-pass defeats gate |
| 7 (Critic) | STRUCTURAL | 7 | 4 | 2 | Layering violation, self-certification, data flow inversion, dual receipt systems |
| 7 (Critic) | INVENTIVE_CATALYST | 1 | 4 | 1 | Tautological self-certification — hash is self-computed by transpiler |
| 8 (Intermediate Zoom Out) | ZOOM_OUT | 3 | 3 | 0 | Contract vacuum, hash non-determinism, warn-but-pass |
| 9 (Implementation Readiness) | IMPLEMENTATION_READINESS | — | — | — | See below |

---

## Five Blocker Findings (Must Fix Before Implementation)

### 1. Contract Vacuum — No Cross-Plane Contract v1 Schema
**Sources:** Critic (Design #1), Intermediate Zoom Out #1, Inventive Catalyst  
**Risk:** Transpiler, gate, and agents will silently diverge. The design proposes `semantic_hash` of `{mechanism, target_phases, local_files, excerpt_signatures}` but defines no JSON Schema for:
- `ComponentManifest` (frontmatter + body structure)
- `VendorManifestEntry` extension (`transpiler_output_hash`, `last_verified_at`)
- `VerificationResult` (PASS/FAIL/STALE/DRIFT with field-level diffs)
- `excerpt_signatures` exact composition and ordering

**Evidence:** `build_skills.py` line 300 uses full-file SHA-256; design says first 500 lines. `vendor_upstream.py` uses git blob SHA-1. No `contract_version` exists in current artifacts.

**Fix:** Publish `.egm/transpiler-contract-v1.json` (JSON Schema) **before any implementation**. Define `ComponentManifest`, `VendorManifestEntry`, `VerificationResult` with `required` fields, `additionalProperties: false`. Version in schema `$id`.

---

### 2. Hash Non-Determinism — Underspecified Semantic Hash Algorithm
**Sources:** Critic (Design #2), Intermediate Zoom Out #2, Inventive Catalyst  
**Risk:** Two compliant implementations produce different hashes for the same upstream source. Gate passes locally, fails on CI.

**Issues:**
- "Canonical JSON" undefined: key ordering, whitespace, Unicode, float formatting
- `excerpt_signatures` composition: concatenated how? Sorted by path? Newline-delimited? JSON array?
- `target_phases` ordering: registry list — is order significant?
- No test vector: "given this input, expect this hash"

**Evidence:** `build_skills.py` line 300 hashes full file; design says first 500 lines. `vendor_upstream.py` uses git blob SHA-1. Three different canonicalizations in codebase.

**Fix:** Specify **one algorithm fully**: `json.dumps(obj, separators=(",", ":"), sort_keys=True, ensure_ascii=False)` + exact field set + exact concatenation order. Add test vector in design. Implement `compute_semantic_hash()` as pure function with unit test.

---

### 3. Warn-But-Pass Defeats the Gate — Advisory-Only for All Existing Artifacts
**Sources:** Critic (Design #3), Intermediate Zoom Out #3  
**Risk:** Gate enabled → CI green → maintainers believe verification works → but it's a no-op for 100% of existing components (zero have `semantic_hash`).

**Evidence:** `build/compiled/` artifacts lack `semantic_hash` (current frontmatter: `name`, `kind`, `origin_repo`, `origin_sha`, `origin_source`, `license`, `mechanism`, `target_phases`, `component`). `vendor-manifest.json` lacks `transpiler_output_hash`. Design explicitly: "Gate warns but passes if `semantic_hash` or `transpiler_output_hash` missing" (lines 184, 241).

**Fix:** Require migration before gate enables: `build_skills.py --migrate-legacy` backfills `semantic_hash` on all existing artifacts. Gate **fails** (not warns) when `contract_version` present but `semantic_hash` missing. Add `--strict` mode; make default after migration.

---

### 4. Self-Certification Tautology — Hash Is Computed by Transpiler, Verified Against Manifest Written by Transpiler
**Sources:** Inventive Catalyst, Critic (Structural #3)  
**Risk:** Transpiler bug → artifact hash matches manifest hash → gate passes → incorrect artifact "verified".

**Mechanism:** `build_skills.py` computes `semantic_hash` → writes `component.md` → `vendor_upstream.py` reads `component.md` → writes `transpiler_output_hash` to manifest → gate compares artifact hash to manifest hash. Both values originate from **same code path** (`transpile_component()`). No independent measurement of upstream source.

**Fix (from Inventive Catalyst):** 
- **Independent verifier** (`scripts/verify_transpiler.py`) with different extraction strategy (AST vs regex)
- **Pre-declared semantic contract** in `upstream-sources.json` (`expected_hash` committed at adoption)
- **Manifest as immutable attestor**: `vendor_upstream.py` freezes `source_file_shas`; transpiler reads only, never writes manifest

---

### 5. `upstream_files` Semantic Mismatch — Blob SHA-1 Certifies Vendor Snapshot, But `local_path` Points to Distilled `skills/` File
**Sources:** Critic (Design #7), Comprehension, Intermediate Zoom Out  
**Risk:** Agent reads `component.md`, sees `upstream_files[0].local_path = "skills/.../SKILL.md"`, `blob_sha1 = "abc..."`, checks vendor file — hash matches. But `skills/` file is distilled/transformed. The `blob_sha1` certifies the **vendor snapshot**, not the skill file.

**Evidence:** `vendor_upstream.py` line 289: `local_path = vendor/upstream/<dirname>/<rel>`. `export_plugin_repo.py` rewrites `local_files` to `skills/` paths. Design line 167–171 puts `local_path: <target in skills/>` but `blob_sha1` from vendor manifest.

**Fix:** Split into two arrays:
- `source_files[]`: `{upstream_path, vendor_path, blob_sha1}` — from vendor manifest
- `distilled_files[]`: `{local_path, content_sha256}` — the product files in `skills/`

---

## Ten Major Findings (Must Address Before Merge)

| # | Finding | Source | Fix Summary |
|---|---------|--------|-------------|
| 1 | `excerpt_signatures` uses first 500 lines — unstable for generated/minified/large files | Critic #4, Comprehension | Use `excerpt()` output (what agents actually read) for signatures |
| 2 | `transpiled_at` freshness check has no authority source — forgeable timestamp | Critic #5, Zoom Out | Bind to vendor manifest `generated_at` with tolerance window |
| 3 | No field-level diff output specification — gate failures unactionable | Critic #6, Comprehension | Define `VerificationResult` with `field_diffs[]`; `--json` output for CI |
| 4 | Contract versioning strategy missing — no policy for MAJOR/MINOR/PATCH | Critic #8 | Define SemVer-like policy; gate validates MAJOR compatibility |
| 5 | Open Question 2 (CI vs sync-only) unresolved — changes gate semantics | Critic #9 | Decide: gate runs every CI build (catches transpiler drift); manifest committed |
| 6 | Migration strategy (OQ5) has no rollback, dry-run, or per-component allow-list | Critic #10 | Add `--migrate-legacy` (backfill without excerpt changes); `--allow-list` for gate |
| 7 | Configuration surface implicit — no single config file | Critic #11 | Add `.egm/transpiler-fidelity.yaml` with all settings |
| 8 | No structured logging/metrics for gate — blind in production | Critic #12 | Emit JSON log lines: `event`, `component`, `status`, `latency_ms`, `semantic_hash_match` |
| 9 | SHA-1 in vendor manifest vs SHA-256 in semantic hash — no algorithm agility | Critic #13 | Abstract `HashAlgorithm`; store `algorithm: "sha256"` in manifest |
| 10 | `skills/` distilled files lack semantic hash metadata — agents can't verify | Critic #14, Comprehension | Propagate metadata to `skills/` files (frontmatter or `.meta.json`) |

---

## Four Nit Findings (Quality Improvements)

| # | Finding | Source |
|---|---------|--------|
| 1 | No glossary defining Component, Mechanism, Excerpt Signature, Contract Version, Tier | Comprehension |
| 2 | No concrete examples of `component.md` frontmatter (before/after), `vendor-manifest.json` entry (before/after) | Comprehension |
| 3 | No end-to-end diagram tracing one component through registry → transpiler → artifact → manifest → gate → export | Comprehension |
| 4 | CUJ 3 contradicts Non-Goal #1 — agents read `build/compiled/` but it's not distributed | Comprehension, Critic |

---

## Resolution of Initial Zoom Out Blind Spots

| Initial Blocker | Status | Resolution |
|-----------------|--------|------------|
| YAGNI: Dual-plane mandate at P5 | ✅ Fixed | Verification at build time; agents read only self-describing artifact |
| Prompt-Only enforcement | ✅ Fixed | Mandatory build gate (`check-gate --verify-transpiler-fidelity`) |
| TIER1_ONLY scope creep | ✅ Fixed | Non-Goal #5 rejects tiering; uniform gate for all components |

---

## New Strategic Risks (Intermediate Zoom Out)

| Risk | Description |
|------|-------------|
| **Supply-chain trust model incomplete** | No cryptographic attestation (Ed25519 sig) on artifacts; `vendor-manifest.json` has no integrity protection |
| **Plugin repo trust bifurcation** | `export_plugin_repo.py` exports `vendor/upstream/` (line 208) contradicting SKILL.md; must strip or gate on publish |
| **`skills/` metadata propagation unverified** | `export_plugin_repo.py` doesn't propagate semantic hash — agents in user workspaces cannot verify fidelity |

---

## Implementation Readiness: File Accuracy & Terminology Check

| Design Reference | Actual File | Status | Notes |
|-----------------|-------------|--------|-------|
| `scripts/build_skills.py` | ✅ Exists | Accurate | Core transpiler; lines 248-259 frontmatter, 271-275 body, 296-305 provenance |
| `scripts/vendor_upstream.py` | ✅ Exists | Accurate | Manifest writer; lines 295 files[], 301 vendored_at, 374-382 manifest write |
| `skills/allrounder-workflow/bin/allrounder.py` | ✅ Exists | Accurate | CLI; lines 1499-1508 check-gate args, 1752-1774 run_check_gate |
| `skills/allrounder-workflow/references/verification-gate.md` | ✅ Exists | Accurate | Doc target |
| `scripts/check-workspace.sh` | ✅ Exists | Accurate | Line 41 runs build_skills.py --dry-run |
| `scripts/export_plugin_repo.py` | ✅ Exists | Accurate | Lines 207-208 copies skills/ + vendor/ |
| `workflows/allrounder/tests/test_allrounder.py` | ✅ Exists | Accurate | Test target |
| `vendor/upstream/vendor-manifest.json` | ✅ Exists | Accurate | 24 sources, 2205 files, blob_sha1 per file |
| `workflows/allrounder/upstream-sources.json` | ✅ Exists | Accurate | 40 sources, 14 tier-1, 26 tier-2 |
| `skills/allrounder-workflow/SKILL.md` | ✅ Exists | Accurate | Line 37: "zero external source repos needed" |

**Terminology Consistency:** 
- "Component" used for `adopted[]` entry — but registry has `sources[]` (repos) with `adopted[]` (mechanisms). Design should clarify mapping.
- "Mechanism" = free-text string in `adopted[].mechanism`; design treats as atomic field.
- "Excerpt signatures" — design says first 500 lines; code hashes full file. Must align.

---

## Recommended Implementation Sequence

### Phase 0: Contract & Algorithm (Prerequisites)
1. **Publish `.egm/transpiler-contract-v1.json`** with `ComponentManifest`, `VendorManifestEntry`, `VerificationResult` schemas
2. **Fully specify semantic hash algorithm** with test vector in design doc
3. **Add `.egm/transpiler-fidelity.yaml`** for all configuration

### Phase 1: Core Implementation
4. **`build_skills.py`** — Add `compute_semantic_hash()`, extended frontmatter, `--migrate-legacy` mode
5. **`vendor_upstream.py`** — Read artifacts for `semantic_hash`; write `transpiler_output_hash`; freeze `source_file_shas`
6. **`allrounder.py`** — Add `check-gate --verify-transpiler-fidelity` with field-level diff, `--strict` mode

### Phase 2: Integration & Migration
7. **`check-workspace.sh`** — Add gate after build; run migration on first enablement
8. **`export_plugin_repo.py`** — Propagate metadata to `skills/` files
9. **Tests** — Unit tests for hash determinism, gate PASS/FAIL/STALE, migration dry-run

### Phase 3: Hardening
10. **Structured logging** for gate
11. **Contract versioning policy** (MAJOR/MINOR/PATCH)
12. **Hash algorithm abstraction** in vendor manifest
13. **Cryptographic attestation** (Ed25519) for supply-chain trust

---

## Final Verdict

**The design is architecturally sound but specification-incomplete.** The pivot from Cross-Plane to Build-Time Verification is the correct strategic move (validated by 7 Goldfish reviewers). However, **five Blockers** — especially the Contract Vacuum, Hash Non-Determinism, and Warn-But-Pass — make the design **unimplementable as-written**. The self-certification tautology (Blocker #4) is a fundamental logical flaw that requires an independent verifier or pre-declared contract.

**Do not start implementation until:**
1. `.egm/transpiler-contract-v1.json` is published and reviewed
2. Semantic hash algorithm is fully specified with test vectors
3. Migration path (`--migrate-legacy`) is designed with dry-run and allow-list
4. `upstream_files` split into `source_files[]`/`distilled_files[]`
5. Independent verification strategy (verifier script or pre-declared contract) is chosen

Once these are resolved, the implementation plan (8 files, ~2,500 lines) is feasible and low-risk.

---

*Consolidated from 7 Goldfish Reviewers across 5 review stages (Zoom Out, Comprehension, Design/Structural/Inventive Critic, Intermediate Zoom Out, Implementation Readiness). All individual reports available in `.egm/read-both-integration/review-egm-*.md`.*
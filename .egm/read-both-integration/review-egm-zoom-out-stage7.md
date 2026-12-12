# Build-Time Transpiler Fidelity Verification — Intermediate Zoom Out Review

**Review Mode:** CONSOLIDATED (Uninterrupted Full Flow)  
**Lens:** ZOOM_OUT — Strategic alignment, system-level coherence, product vision fit, organizational impact, long-term trajectory, trade-offs with alternative approaches  
**Target Range:** Full file (all lines)  
**Previous Reviews Available:**
- Stage 5 Initial Zoom Out: `.egm/read-both-integration/review-egm-zoom-out.md` (for reference on prior findings)
- Stage 6 Comprehension: `.egm/read-both-integration/comprehension_report.md`
- Stage 7 Critic (Design): `.egm/read-both-integration/critic_report.md`

**Date:** 2026-12-11

---

## Key Findings

### ✅ The Three Initial Blind Spots Are Fixed
1. **YAGNI Dual-Plane Mandate** → Fixed: Verification moved to build time, agents read only self-describing artifacts
2. **Prompt-Only Enforcement** → Fixed: Mandatory build gate with programmatic semantic hash comparison
3. **TIER1_ONLY Scope Creep** → Fixed: Non-Goal #5 rejects tiering; gate applies uniformly to all components

### ❌ Three New Blockers Introduced
| Blocker | Risk |
|---------|------|
| **Contract Vacuum** | No JSON Schema for `ComponentManifest`, `VendorManifestEntry`, `VerificationResult` — transpiler, gate, and agents will silently diverge |
| **Hash Non-Determinism** | "Canonical JSON" undefined, `excerpt_signatures` composition unspecified, no test vector — gate passes locally, fails on CI |
| **Warn-But-Pass** | Gate advisory-only for 100% of existing artifacts (zero have `semantic_hash`); feature flag becomes "ship it anyway" switch |

### ⚠️ Critical System-Level Issues
- **`upstream_files` semantic mismatch**: `blob_sha1` certifies vendor snapshot but `local_path` points to distilled `skills/` file — different content, guaranteed mismatch
- **`transpiled_at` is forgeable**: No cryptographic binding to vendor manifest; agents' freshness check is security theater
- **`skills/` files lack metadata**: `export_plugin_repo.py` doesn't propagate semantic hash — agents in user workspaces *cannot verify* fidelity

### 📋 Recommendation
**Do not implement until:** Contract v1 schema published, hash algorithm fully specified with test vectors, migration tool (`--migrate-legacy`) implemented, `upstream_files` split into `source_files[]`/`distilled_files[]`, and `skills/` metadata propagation verified.
# Cross-Plane Integration Layer — Design Stress-Test Report (BRAINSTORM Mode)

## Executive Summary

This design has **one Blocker**, **five Major** risks, and **three Nits**. The fundamental issue: the design treats a complex dual-plane synchronization problem as a prompt-only convention with a CLI verification sidecar, which creates an unenforceable trust boundary between the Elephant (planner) and Goldfish (implementer) agents. The BLOB_SHA1 drift detection is sound in isolation but the surrounding machinery has no execution-time teeth.

---

## Findings

### 1. [Blocker] No Execution-Time Enforcement — Prompt-Only is a Trust Boundary, Not a Gate

**Dimension**: Architectural Integrity / Security  
**Risk Description**: The design mandates "PROMPT_ONLY" enforcement via AGENTS.md/SKILL.md guidance plus a CLI tool (`check-gate --verify-upstream`). This means:
- An implementation agent (Goldfish) can simply *not read* the upstream source files
- The agent can *claim* it read them while actually hallucinating or working from stale transpiled artifacts
- The CLI verification runs *after* implementation (P5), not *before* or *during*
- There is zero cryptographic binding between "agent read upstream source" and "agent produced implementation"

**Mitigation Requirement**: 
- Either: Add a mandatory pre-implementation gate that *requires* presenting upstream file content hashes (BLOB_SHA1) as part of the P5 task input, verified by the orchestrator before the agent receives the implementation prompt
- Or: Accept that this is advisory-only and rename the feature "Cross-Plane Advisory Layer" — do not call it "Integration" if integration implies enforcement

---

### 2. [Major] Phase 5 (P5) Trigger is Too Late — Drift Detected Post-Implementation

**Dimension**: Workflow Correctness / Feedback Loop Latency  
**Risk Description**: Triggering verification at P5 (Test-First Execution) means:
- The agent has already *written implementation code* against potentially stale transpiled artifacts
- Drift detection becomes a "reject and rework" signal, not a "prevent" signal
- The cost of rework at P5 is 5-10x higher than at P3 (Planning) or P4 (Design)
- No mechanism exists to *block* P5 entry until upstream sync is verified

**Mitigation Requirement**:
- Move the verification gate to **P3/P4 boundary** (pre-implementation planning)
- The transpiled artifact (`build/compiled/<repo>/<component>/component.md`) must carry a `upstream_verified_at` timestamp and `upstream_blob_sha1` that the orchestrator validates before issuing P5 task
- If verification fails at P3/P4, the upstream sync job runs *before* planning, not after implementation

---

### 3. [Major] BLOB_SHA1 Drift Detection Has No Freshness Guarantee

**Dimension**: Data Integrity / Staleness  
**Risk Description**: Git blob SHA-1 detects *content* drift but not *temporal* drift:
- `vendor/upstream/<repo>/...` at pinned SHA is static — that's correct
- But `build/compiled/<repo>/<component>/component.md` could have been generated *months ago* from a different upstream SHA
- The transpiled artifact has no embedded `source_sha1` or `generated_at` field that the verifier can cross-check
- An attacker (or CI misconfiguration) could replace the transpiled artifact with an older version without changing blob SHA-1 of upstream sources

**Mitigation Requirement**:
- Mandate `source_sha1` and `generated_at` fields in every `component.md` transpiled artifact
- The verification CLI must read `component.md`, extract `source_sha1`, compare against `vendor/upstream/<repo>/...` current blob SHA-1
- Fail if `generated_at` > `max_staleness_threshold` (configurable, default 7 days)

---

### 4. [Major] TIER1_ONLY Scope (14 Sources) Creates a Two-Class System

**Dimension**: Extensibility / Operational Consistency  
**Risk Description**: 
- 14 "Tier 1" sources get dual-plane integration; everything else gets nothing
- No documented criteria for *why* these 14 are Tier 1 (skill criticality? workflow frequency? blast radius?)
- Adding a 15th source requires design review — but the design doesn't define the promotion criteria
- Skills and workflows outside Tier 1 silently operate on potentially stale transpiled artifacts with no warning

**Mitigation Requirement**:
- Define explicit Tier 1 criteria in the design (e.g., "used in >3 skills AND >2 workflows AND blast_radius > 5 repos")
- Provide a `tier_classification.json` with rationale per source
- Build a "Tier 2" path: advisory-only drift warnings (log only, no gate) so the system degrades gracefully

---

### 5. [Major] IN_REPO Receipt Storage (`upstream-sources.json`) Leaks Into User Repos

**Dimension**: Supply Chain / Repository Hygiene  
**Risk Description**: 
- `upstream-sources.json` committed to the *working repo* (not the vendor cache) means:
  - Every developer clone pulls adoption records they didn't ask for
  - Merge conflicts on `upstream-sources.json` when multiple branches adopt different upstream versions
  - No clear ownership: is this a build artifact (should be in `.git/`) or a source-of-truth (should be in `vendor/`)?
- EPHEMERAL verification receipts in `.git/` and `$TMPDIR/` are correct — but the split creates confusion

**Mitigation Requirement**:
- Move `upstream-sources.json` to `.egm/upstream-sources.json` (gitignored, regenerated on sync)
- Or: Store in `vendor/manifest/upstream-sources.json` alongside the vendor cache
- Never commit adoption records to the working tree unless they are *user-authored* configuration

---

### 6. [Major] No Cross-Plane API Contract — Implicit Schema Coupling

**Dimension**: API Contracts / Module Boundaries  
**Risk Description**: The design assumes two planes "just work together" but defines no explicit contract:
- `component.md` schema: what fields *must* exist? (`intent`, `phase_mapping`, `target_files`, `source_sha1`, `generated_at`?)
- Upstream source layout: is `vendor/upstream/<repo>/...` a full repo clone? sparse checkout? single file?
- How does the transpiler know *which* upstream files map to *which* component.md?
- No versioning on the transpiled artifact format — breaking changes silently corrupt downstream agents

**Mitigation Requirement**:
- Publish a **Cross-Plane Contract v1** document (JSON Schema or TypeScript interfaces) covering:
  - `ComponentManifest` (the transpiled artifact schema)
  - `UpstreamSourceLocator` (how to find source files from manifest)
  - `DriftReport` (verification CLI output format)
- Version the contract; transpiler and verifier must declare `contract_version` they produce/consume

---

### 7. [Major] Failure Modes Underspecified — What Happens When Verification Fails?

**Dimension**: Error Handling / Operational Runbooks  
**Risk Description**: The design is silent on:
- **Transient failure**: Network flake fetching upstream — retry? skip? block?
- **Permanent drift**: Upstream source genuinely changed — auto-update transpiled artifact? require human?
- **Missing upstream**: `vendor/upstream/<repo>/` doesn't exist — bootstrap? error?
- **Hash collision**: BLOB_SHA1 collision (theoretical but SHA-1 is deprecated) — fallback to SHA-256?
- **Partial verification**: 13/14 Tier 1 sources verify — proceed with degraded mode?

**Mitigation Requirement**:
- Define a `VerificationPolicy` enum: `BLOCK | WARN | DEGRADE | SKIP`
- Map each failure mode to a policy (configurable per source or global)
- Emit structured `DriftReport` with `action_required: "retranspile" | "human_review" | "ignore"`

---

### 8. [Nit] Configuration Surface is Implicit — No `cross-plane.yaml`

**Dimension**: Configuration Surface / Discoverability  
**Risk Description**: All configuration lives in:
- AGENTS.md / SKILL.md (prompt guidance)
- CLI flags (`check-gate --verify-upstream`)
- Hardcoded Tier 1 list (where?)
- No single file an operator can read to understand the system

**Mitigation Requirement**: Add `.egm/cross-plane.yaml` with:
```yaml
tier1_sources: [...]
verification_policy: BLOCK
max_staleness_days: 7
contract_version: "1.0"
transpiler: "scripts/transpile-upstream.py"
```

---

### 9. [Nit] No Observability / Metrics Hooks

**Dimension**: Operability / Debugging  
**Risk Description**: No logging, metrics, or tracing specified for:
- Verification latency (how long does `check-gate` take?)
- Drift detection rate (how often does drift occur?)
- False positive/negative rates
- Agent compliance rate (how often do agents actually read upstream?)

**Mitigation Requirement**: Emit structured logs to stdout/stderr with `event_type: "cross_plane_verification"` containing `source`, `status`, `latency_ms`, `drift_detected: boolean`

---

### 10. [Nit] SHA-1 is Deprecated — Future-Proofing Gap

**Dimension**: Cryptographic Hygiene  
**Risk Description**: BLOB_SHA1 uses git's internal SHA-1. Git is migrating to SHA-256. The design should:
- Abstract the hash algorithm behind a `HashAlgorithm` type
- Default to SHA-256 for new manifests; read SHA-1 for backward compat
- Store `algorithm: "sha256"` in the manifest

**Mitigation Requirement**: Trivial to fix now; painful later. Do it in v1.

---

## Summary Table

| # | Severity | Dimension | One-Line Risk |
|---|----------|-----------|---------------|
| 1 | Blocker | Architectural Integrity | Prompt-only enforcement = trust boundary, not a gate |
| 2 | Major | Workflow Correctness | P5 trigger = detect drift after implementation, not before |
| 3 | Major | Data Integrity | BLOB_SHA1 lacks freshness guarantee (no `generated_at`) |
| 4 | Major | Extensibility | TIER1_ONLY creates two-class system without promotion criteria |
| 5 | Major | Supply Chain | IN_REPO receipts leak into user repos, cause merge conflicts |
| 6 | Major | API Contracts | No explicit cross-plane contract — implicit schema coupling |
| 7 | Major | Error Handling | Failure modes underspecified (transient, permanent, missing, partial) |
| 8 | Nit | Configuration | No single config file — all implicit |
| 9 | Nit | Observability | No metrics, logs, or tracing hooks |
| 10 | Nit | Crypto Hygiene | SHA-1 deprecated; no algorithm agility |

---

## Recommended Next Steps (Priority Order)

1. **Add pre-P5 enforcement gate** with upstream hash verification (fixes #1, #2)
2. **Embed `source_sha1` + `generated_at` in `component.md`** (fixes #3)
3. **Define Tier 1 criteria + Tier 2 degraded path** (fixes #4)
4. **Move receipts to `.egm/` or `vendor/manifest/`** (fixes #5)
5. **Publish Cross-Plane Contract v1 (JSON Schema)** (fixes #6)
6. **Define VerificationPolicy + DriftReport schema** (fixes #7)
7. **Add `.egm/cross-plane.yaml`** (fixes #8)
8. **Add structured logging** (fixes #9)
9. **Abstract hash algorithm to support SHA-256** (fixes #10)

---

*Report generated by Design Critic Goldfish (EGM BRAINSTORM mode). No workspace modifications made.*
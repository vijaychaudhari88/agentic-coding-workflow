# Cross-Plane Integration Layer — Consolidated Concepts Brief

**Feature:** Cross-Plane Integration Layer for Allrounder Workflow  
**Author:** Vijay Chaudhari  
**Date:** 2026-12-11  
**EGM Phase:** BRAINSTORM → DRAFT Handoff  

---

## Overview

Build a Cross-Plane Integration Layer that ensures implementation agents (LLM agents) read BOTH:
1. The transpiled artifact in `build/compiled/<repo>/<component>/component.md` (intent, phase mapping, target files)
2. The original source files in `vendor/upstream/<repo>/...` (actual runnable code at pinned SHA)

**Design Decisions (anchored after clarification):**
- **Receipt Storage:** IN_REPO for adoption records (`upstream-sources.json`), EPHEMERAL for verification receipts (`.git/`, `$TMPDIR/`)
- **Enforcement:** PROMPT_ONLY (AGENTS.md/SKILL.md guidance + CLI verification via `check-gate --verify-upstream`)
- **Scope:** TIER1_ONLY (14 sources with dual-plane operational integration across skills/ AND workflows/)
- **Trigger:** Phase 5 (P5) — Test-First Execution phase where actual implementation occurs
- **Drift Detection:** BLOB_SHA1 (leverages existing vendor manifest infrastructure with git blob SHA-1)

---

## Consolidated Goldfish Review Findings

### Blocker-Level Findings (11 unique blockers across reviewers)

| # | Finding | Reviewer(s) | Core Issue |
|---|---------|-------------|------------|
| 1 | **No execution-time enforcement** — PROMPT_ONLY is trust boundary, not gate | DESIGN, ZOOM_OUT, STRUCTURAL | Agents can skip upstream source; CLI verification runs post-implementation |
| 2 | **P5 trigger too late** — Drift detected after implementation, not before | DESIGN, ZOOM_OUT, IMPLEMENTATION, STRUCTURAL | Re-planning cost 5-10x higher than pre-planning verification |
| 3 | **component.md lacks critical fields** — `source_sha1`, `generated_at`, `contract_version`, `upstream_files` | CODEBASE, IMPLEMENTATION, STRUCTURAL | Drift detection cannot work without these fields |
| 4 | **`check-gate --verify-upstream` does not exist** | CODEBASE, IMPLEMENTATION | Only `check-upstream` exists (probes GitHub, not agent behavior) |
| 5 | **No pre-P5 gate exists** — No orchestrator enforces phase ordering | IMPLEMENTATION, STRUCTURAL | Phases invoked via slash commands; no central gate enforcement |
| 6 | **SKILL.md contradicts design** — "Zero external sources needed" | CODEBASE, IMPLEMENTATION, STRUCTURAL | Product tells agents upstream sources are unnecessary |
| 7 | **Vendor snapshot not distributed** — `vendor/upstream/` and `build/compiled/` excluded from user workspaces | IMPLEMENTATION, STRUCTURAL | User agents cannot read upstream sources at runtime |
| 8 | **Layering violation** — Runtime dependency on build-time artifact | STRUCTURAL, ZOOM_OUT | Reference Plane not distributed; architecture prohibits runtime back-edge |
| 9 | **TIER1_ONLY not enforced in code** — Tier field unused, all 40 sources transpiled | CODEBASE, IMPLEMENTATION, STRUCTURAL | Tier is data-only, drives zero behavioral difference |
| 10 | **No Cross-Plane API Contract** — Implicit schema coupling only | DESIGN, CODEBASE, IMPLEMENTATION, STRUCTURAL | No versioned contract; schema evolution breaks verifiers silently |
| 11 | **Dual receipt systems fragment audit trail** | DESIGN, IMPLEMENTATION, STRUCTURAL | Three receipt systems, three schemas, no unified query |

---

### Major Findings (8 unique)

| # | Finding | Reviewer(s) | Core Issue |
|---|---------|-------------|------------|
| 1 | **BLOB_SHA1 wrong granularity** — File-level vs semantic intent | DESIGN, ZOOM_OUT, STRUCTURAL | False positives (whitespace) and false negatives (semantic changes in non-excerpted portions) |
| 2 | **Receipt storage split** — IN_REPO vs EPHEMERAL creates audit fragmentation | DESIGN, IMPLEMENTATION, STRUCTURAL | Three locations, different retention, no unified compliance query |
| 3 | **Failure modes underspecified** — No VerificationPolicy or DriftReport schema | DESIGN, CODEBASE, IMPLEMENTATION, STRUCTURAL | Gate cannot make principled decisions; only pass/fail |
| 4 | **SHA-1/SHA-256 inconsistency** — Hardcoded per use case, no abstraction | CODEBASE, IMPLEMENTATION, STRUCTURAL | Algorithm mismatch risk; SHA-1 deprecated |
| 5 | **No observability/metrics hooks** — Cannot measure adoption or debug failures | DESIGN, IMPLEMENTATION, STRUCTURAL | No structured event logging for cross-plane operations |
| 6 | **Scope creep disguised as tiering** — TIER1_ONLY is moving target | ZOOM_OUT, STRUCTURAL | "Dual-plane operational integration" undefined; adding 15th source forces revisit |
| 7 | **No migration path** — Dual-plane mandate becomes dead code if transpiler improves | ZOOM_OUT, STRUCTURAL | Encoded in AGENTS.md, SKILL.md, check-gate — no off-ramp |
| 8 | **Naming inflation** — "Cross-Plane Integration Layer" over-engineers simple concept | ZOOM_OUT, STRUCTURAL | Mechanism is "read two files, compare hashes" |

---

### Nit-Level Findings (4 unique)

| # | Finding | Reviewer(s) |
|---|---------|-------------|
| 1 | No `.egm/cross-plane.yaml` configuration file | DESIGN, CODEBASE, IMPLEMENTATION |
| 2 | No observability/metrics hooks | DESIGN, IMPLEMENTATION |
| 3 | "Pinned SHA" / "Transpiled artifact" used without explanation | COMPREHENSION |
| 3 | Path conventions implicit and fragile | COMPREHENSION |
| 4 | No error/recovery scenarios described | COMPREHENSION |

---

## Cross-Cutting Themes

### 1. **Wrong Verification Timing** (Design + Zoom Out + Implementation + Structural)
All reviewers agree: verification at P5 is fundamentally misplaced. The artifact is either current or it isn't. Verify at **build time** (pre-Phase 1) or **pre-planning** (Phase 0/1).

### 2. **Wrong Verification Location** (Implementation + Structural)
User workspaces lack **both** planes (`vendor/upstream/` and `build/compiled/` are not distributed). Verification must happen in the **source repository**, not user workspaces.

### 3. **Product Strategy Conflict** (Codebase + Implementation + Structural)
`SKILL.md` line 37–38 explicitly states: *"zero external source repos need to be installed — everything is already packaged."* This directly contradicts "agents must read upstream sources."

### 4. **Enforcement Fiction** (Design + Codebase + Implementation + Structural)
PROMPT_ONLY + optional CLI = **zero actual enforcement**. Agents will optimize for the artifact (path of least resistance).

### 5. **Architectural Inversion** (Structural + Zoom Out)
Architecture: Reference Plane → (build-time) → Product Plane (unidirectional).  
Design: Agent reads Reference Plane → Product Plane at runtime (creates dependency cycle).

---

## Alternatives Weighed (from reviewers)

| Approach | Complexity | Trust Model | Agent Burden | Auditability | Migration Path |
|----------|------------|-------------|--------------|--------------|----------------|
| **Cross-Plane Layer (proposed)** | High | Distrust build pipeline | High | Fragmented | None |
| **Build-Time Transpiler Verification** | Low | Trust build pipeline | Zero | Centralized | Natural |
| **Self-Verifying Artifacts** | Medium | Trust artifact | Zero | Embedded | Native (schema versioning) |
| **Transpiler Watch Mode** | Low | Trust dev loop | Zero | Local | N/A (dev tool) |
| **Context Synthesis Gateway (P4.5)** | Medium | Trust synthesis | Zero | Unified | Structural (Inventive Catalyst) |

**Consensus**: The proposed design is the **most complex, least auditable, highest agent burden, and has no migration path**.

---

## Inventive Resolution (from Inventive Catalyst)

**Core Contradiction**: [Comprehensive Dual-Plane Context] vs [Agent Cognitive Load + Weak Enforcement]

**Recommended Transform: Context Synthesis Gateway (P4.5)**
- Insert deterministic pre-processor **before P5** that merges `component.md` + relevant upstream slices
- Produces single `implementation-context.md` with unified, verified context
- Agent receives **one artifact** — enforcement becomes structural (impossible to skip)
- Uses existing blob-SHA1 infrastructure; bounded compute cost

---

## Goals vs. Non-Goals

### In-Scope Goals (if proceeding)
- [ ] Build-Time Transpiler Fidelity Verification (semantic hash at build time)
- [ ] Self-Verifying Artifacts (component.md with `source_sha`, `semantic_hash`, `transpiled_at`)
- [ ] Context Synthesis Gateway at P4.5 (unified context bundle)
- [ ] Single unified receipt schema (extend `proof-receipt.json`)
- [ ] Versioned Cross-Plane Contract v1 (JSON Schema)

### Out-of-Scope Non-Goals
- [ ] Runtime dual-plane reading enforcement in user workspaces
- [ ] Distributing `vendor/upstream/` to user workspaces
- [ ] Per-agent compliance tracking via PROMPT_ONLY
- [ ] Parallel receipt system for cross-plane verification

---

## Key Decisions & Staging for Next Steps

### Decision 1: Product Strategy Conflict Resolution
**Must resolve before any implementation:**
- Option A: Rewrite SKILL.md to mandate dual-plane reading (abandon "self-contained" claim)
- Option B: Accept single-plane (artifact-only) workflow; fix transpiler gaps instead
- **Recommendation**: Option B — aligns with architecture, distribution model, and token economy

### Decision 2: Verification Timing
- Move from P5 → **Build Time** (pre-Phase 1) or **Pre-Planning** (Phase 0)
- Build gate: `check-gate --verify-transpiler-fidelity` (semantic hash comparison)

### Decision 3: Verification Location
- Source repository only (where both planes exist)
- User workspaces receive only self-verifying artifacts

### Decision 4: Enforcement Model
- Replace PROMPT_ONLY with **tooling-level gates** (mandatory, pre-entry, verifiable)
- Integrate with existing `prove-run`/`verify-ledger` receipt system

---

## Recommended Next Step: **Build-Time Transpiler Fidelity Verification**

Instead of Cross-Plane Integration Layer, pursue:

1. **Extend vendor manifest** with `transpiler_output_hash` (semantic hash of extracted fields) + `last_verified_at`
2. **Add mandatory build gate** `check-gate --verify-transpiler-fidelity` — compare artifact semantic hash vs manifest
3. **Make artifacts self-describing**: `component.md` includes `source_sha`, `source_path`, `transpiled_at`, `semantic_hash`
4. **Agents read only the artifact** — trust build pipeline guarantee
5. **Fix transpiler gaps at source** — don't paper over with runtime dual-plane reading

**Achieves stated goal** ("agents work with code that matches pinned upstream SHA") with:
- Zero agent burden
- Centralized auditability  
- Natural migration path (gate becomes no-op once transpiler proven)

---

## Handoff Gate

**Brainstorming complete.** `concepts_brief.md` is finalized.

**Select next step:**

1. **Publish concepts_brief.md as RFC** for team feedback
2. **Proceed to egm-draft** (Initialize formal design document) — *Recommended*
3. **Continue refining** concepts_brief.md in ideation mode
4. **Conclude brainstorming** and keep brief for later

---

*Consolidated from 7 Goldfish Reviewers (DESIGN, CODEBASE_DETAILS, ZOOM_OUT, COMPREHENSION, IMPLEMENTATION_READINESS, STRUCTURAL, INVENTIVE_CATALYST). All reports available in `.egm/read-both-integration/review-egm-*.md`.*
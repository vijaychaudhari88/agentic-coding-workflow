# Cross-Plane Integration Layer — Structural Soundness Stress-Test Report

**Mode:** BRAINSTORM (Upstream Concept Ideation)  
**Lens:** Structural — Module boundaries, data flow, coupling, cohesion, separation of concerns, layering violations, dependency cycles, interface contracts  
**Date:** 2026-12-11

---

## Executive Summary

**Verdict: STRUCTURALLY UNSOUND.** The Cross-Plane Integration Layer design introduces a **fundamental layering violation** by mandating runtime dual-plane reading (artifact + upstream source) at Phase 5, when the existing architecture explicitly separates **build-time distillation** (reference plane → product plane) from **runtime execution** (product plane only). The design conflates two distinct architectural layers—**transpiler fidelity verification** (build-time concern) and **agent implementation guidance** (runtime concern)—creating a permanent coupling between agent behavior and vendor snapshot availability that the distribution model explicitly forbids.

The architecture has a clean two-plane separation:
- **Reference Plane** (build-time only): `temp_repos/`, `vendor/upstream/`, `upstream-sources.json` — maintainers, drift watcher
- **Product Plane** (runtime): `skills/`, `workflows/allrounder/` → `allrounder-workflow-plugins` — every user

The Cross-Plane design demands that **runtime agents read the Reference Plane** (`vendor/upstream/`), but the Reference Plane is **not distributed** to user workspaces (see `scripts/export_plugin_repo.py` line 4: vendor/upstream/ is copied to plugin repo but `plugin.json` declares `"skills": "./skills/"` only; `install-allrounder.py` has no mapping for vendor/). This is a **fatal structural mismatch** — the design assumes a runtime dependency that the architecture explicitly prohibits.

---

## Blocker Findings

### 1. [BLOCKER] Layering Violation: Runtime Dependency on Build-Time Artifact

**Severity:** Blocker  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The design mandates that implementation agents (at P5) read `vendor/upstream/<repo>/...` paths referenced in `component.md`. However, the architecture **explicitly excludes** `vendor/upstream/` from user workspace distribution:
- `scripts/export_plugin_repo.py` copies `vendor/upstream/` to the plugin repo, but `plugin.json` only exposes `./skills/`
- `install-allrounder.py` (line 292) states: "There is no mapping for `vendor/`. The snapshot is not in the manifest, so no installer path can ever copy it into a user workspace."
- `init-project.py` adds `vendor/` to `.gitignore`, `.ignore`, `.agentignore`

**Maintainability Requirement:** The Reference Plane must remain a **build-time concern only**. Any verification of transpiler fidelity must happen at build time (in the source repository), not at implementation time (in user workspaces). The artifact (`component.md`) must be **self-verifying** — containing all information agents need without requiring access to the vendor snapshot.

---

### 2. [BLOCKER] Coupling Violation: Agent Behavior Coupled to Vendor Snapshot Availability

**Severity:** Blocker  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The design creates a **hard runtime coupling** between agent implementation behavior and the presence of `vendor/upstream/` files. Since user workspaces lack this directory (by architectural design), agents in user workspaces **cannot comply** with the dual-plane reading mandate. This forces either:
- (a) Shipping vendor snapshots to users (violates licensing gates, bloats distribution, injects foreign instructions into agent context)
- (b) Making dual-plane reading advisory-only (defeats the design's enforcement goal)
- (c) Requiring network fetch at runtime (violates offline-first, self-contained product principle)

**Maintainability Requirement:** Agent runtime behavior must be **independent of build-time artifacts**. The product plane (`skills/`, `workflows/allrounder/`) must contain everything agents need. If transpiler gaps exist, fix the transpiler — don't push the gap to agents.

---

### 3. [BLOCKER] Data Flow Inversion: Verification Flow Reversed from Architecture

**Severity:** Blocker  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The architecture's data flow is **unidirectional**: Reference Plane → (transpiler) → Product Plane. The drift watcher (`upstream_watch.py`) monitors upstream → registry → alerts maintainers to re-distill. The Cross-Plane design **inverts this flow** by asking agents to read Reference Plane → Product Plane at runtime. This creates a **dependency cycle**:
```
Reference Plane (vendor/upstream) → [transpiler] → Product Plane (component.md)
       ↑                                                          ↓
       └──────────── [agent reads both at P5] ──────────────────┘
```
Agents now depend on Reference Plane at runtime, but Reference Plane is produced by the same transpiler that produces Product Plane. This circular dependency breaks the clean layering.

**Maintainability Requirement:** Data flow must remain **strictly unidirectional**: Reference Plane → (build-time only) → Product Plane. No runtime back-edges.

---

### 4. [BLOCKER] Interface Contract Absence: Implicit Schema Coupling Between Planes

**Severity:** Blocker  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The design assumes `component.md` has "Source Locations" pointing to `vendor/upstream/` paths, but:
- No formal contract exists between `component.md` frontmatter and `vendor-manifest.json`
- `build_skills.py` generates frontmatter fields (`origin_sha`, `origin_repo`) but **no per-file `blob_sha1`** from the vendor manifest
- `provenance.json` has `excerpt_sha256` (SHA-256 of excerpt text), not the upstream file's blob SHA-1
- The "Source Locations" section (lines 279–287 in `build_skills.py`) was added to code but **not present in current `build/compiled/` artifacts** (built with older code)

**Maintainability Requirement:** Define a **versioned Cross-Plane Contract** (JSON Schema) that explicitly specifies:
- `component.md` frontmatter schema (including `source_files: [{upstream_path, blob_sha1, local_path}]`)
- `vendor-manifest.json` entry schema
- Drift detection algorithm (semantic hash comparison, not blob SHA-1)
- Verification policy enum (`PASS`, `STALE`, `DRIFT`, `MISSING_SOURCE`, `NETWORK_ERROR`)

Without this contract, the two planes are implicitly coupled through generator code (`build_skills.py`), guaranteeing silent breakage on schema evolution.

---

### 5. [BLOCKER] Separation of Concerns Violation: Prompt-Only Enforcement Masquerades as Gate

**Severity:** Blocker  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The design claims "Enforcement: PROMPT_ONLY (AGENTS.md/SKILL.md guidance + CLI verification via `check-gate --verify-upstream`)". This is a **category error**:
- `AGENTS.md`/`SKILL.md` guidance is **documentation**, not enforcement
- `check-gate --verify-upstream` **does not exist** (Implementation Readiness report confirms)
- No runtime hook, no mandatory gate, no agent-side verification

Meanwhile, the actual `SKILL.md` (line 37–38) **actively contradicts** the design:
> "**100% Self-Contained Skill Pack:** Every distilled mechanism from all 40 source repositories is already packaged directly inside this plugin — **zero external source repos need to be installed**."

The product tells agents: "Don't read upstream sources." The design tells agents: "Read both planes." This is a **product strategy conflict**, not a code issue.

**Maintainability Requirement:** Enforcement must be **tooling-level**, not prompt-level. If dual-plane reading is required, the gate must be:
1. Mandatory (not optional flag)
2. Executed before P5 entry (not after implementation)
3. Verifiable (structured receipt, not ephemeral `.git/` file)
4. Integrated with existing `prove-run`/`verify-ledger` receipt system (not a parallel system)

---

### 6. [BLOCKER] Cohesion Failure: Dual Receipt Systems with No Unification

**Severity:** Blocker  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The design proposes **two separate receipt systems**:
1. **Adoption receipts** (IN_REPO): `upstream-sources.json` — records what was adopted from where
2. **Verification receipts** (EPHEMERAL): `.git/`, `$TMPDIR/` — records that agent verified at P5

But the codebase **already has a receipt system**: `prove-run` / `check-gate --lane` creates **ephemeral receipts in `.git/allrounder/proof-receipt.json`** tracking command execution fingerprints. The design ignores this and creates a **third receipt schema** with:
- Different storage locations (`.git/` vs `$TMPDIR/`)
- Different schema (no unification with `proof-receipt.json`)
- Different validation code paths

This creates **audit fragmentation** — three receipt systems, three schemas, no unified "did the agent do the right thing?" query.

**Maintainability Requirement:** Single receipt system with unified schema. Extend `proof-receipt.json` to include cross-plane verification metadata, or adopt a formal `VerificationReceipt` schema shared by all gates.

---

### 7. [BLOCKER] Module Boundary Violation: Tier Logic Exists Only in Data, Not Code

**Severity:** Blocker  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The design specifies "Scope: TIER1_ONLY (14 sources with dual-plane operational integration)". The `upstream-sources.json` has exactly 14 sources with `"tier": "tier-1-skills"` (IDs 1–7, 34–40). **However, no code consumes the `tier` field**:
- `build_skills.py` (line 340–351) processes all `registry.get("sources", [])` with no tier filtering
- `vendor_upstream.py` processes all sources regardless of tier
- `upstream_watch.py` processes all sources regardless of tier

The tier classification is **data-only**, driving **zero behavioral difference**. This violates module boundaries — the tier concept exists in the registry schema but has no corresponding code module that enforces it.

**Maintainability Requirement:** If tiering is a real architectural boundary, it must be **enforced in code** at every pipeline stage (build, vendor snapshot, watch, export). If not, remove the tier field from the registry — it's dead code masquerading as architecture.

---

## Major Findings

### 8. [MAJOR] Drift Detection at Wrong Granularity: Blob SHA-1 ≠ Semantic Fidelity

**Severity:** Major  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The design uses **git blob SHA-1** for drift detection. But `component.md` is a **derived artifact** extracting intent, phase mapping, target files from upstream source. Blob SHA-1 changes on:
- Whitespace/comment changes (false positive — semantic intent unchanged)
- Refactors preserving semantics (false positive)

And misses:
- Semantic changes not affecting transpiled excerpt (false negative — e.g., function signature change in non-excerpted portion)

The vendor manifest tracks blob SHA-1 per file, but the transpiler emits `excerpt_sha256` (hash of excerpt text). These are **incommensurable hashes** — comparing them detects nothing meaningful.

**Maintainability Requirement:** Drift detection must be **semantic**, not syntactic. The transpiler should emit a **semantic hash** of extracted fields (intent, phase mapping, target files). Compare semantic hash at build time. If semantic hash matches, artifact is current regardless of blob SHA. If differs, artifact is stale regardless of blob SHA.

---

### 9. [MAJOR] Phase Trigger Misplacement: P5 Is Too Late for Planning-Fidelity

**Severity:** Major  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** Triggering verification at **Phase 5 (Test-First Execution)** means the agent has already completed **Planning (P1–P4)** based on potentially stale artifacts. If drift is detected at P5, the agent must **re-do planning work**. The cost of re-planning exceeds the cost of early verification.

The architecture has **no central orchestrator** — phases are invoked via slash commands (`/allrounder-p5`, etc.) with no code enforcing "P5 cannot start until P4 completes and gate passes." Adding a pre-P5 gate requires either:
- Building an orchestrator (major architectural change), or
- Modifying all 9 phase skills to invoke the gate manually (fragile, bypassable)

**Maintainability Requirement:** Verification must happen **before planning starts** (Phase 0/1), or at **build time** (pre-Phase 1). The artifact is either current or it isn't — if current, all phases proceed with confidence; if stale, the build fails and transpiler re-runs. No per-phase gating needed.

---

### 10. [MAJOR] Hash Algorithm Inconsistency: SHA-1 vs SHA-256 Without Abstraction

**Severity:** Major  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The codebase uses **inconsistent hash algorithms** with no abstraction layer:
- `vendor_upstream.py` line 85–89: `git_blob_sha1()` uses **SHA-1** (git-compatible blob hash)
- `vendor-manifest.json` stores `blob_sha1` (SHA-1)
- `build_skills.py` line 300: `excerpt_sha256` uses **SHA-256** of excerpt text
- `allrounder.py` line 1590: `hashlib.sha256()` for ledger entries
- `verify/ledger.tsv` uses SHA-256 (16-char prefix)

The design's "BLOB_SHA1 drift detection" requires SHA-1 computation, but the rest of the system uses SHA-256. This creates **algorithm mismatch risk** and complicates future migration (SHA-1 is deprecated for security use).

**Maintainability Requirement:** Abstract hash computation behind a `ContentHasher` interface with configurable algorithm. Support migration path from SHA-1 to SHA-256 for vendor manifests.

---

### 11. [MAJOR] No Observability / Metrics Hooks for Cross-Plane Operations

**Severity:** Major  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The `check-gate`, `check-upstream`, `prove-run`, `verify-ledger` commands emit human-readable stdout and optional `--json` output. **No structured event logging** exists for:
- Cross-plane verification attempts
- Drift detection results
- Agent compliance tracking
- Latency metrics

Without observability, it's impossible to measure adoption, detect systemic drift, or debug verification failures in production.

**Maintainability Requirement:** Define a structured event schema (e.g., `CrossPlaneVerificationEvent`) emitted by all cross-plane operations, with fields: `event_type`, `source_id`, `component_id`, `verdict`, `semantic_hash`, `blob_sha1`, `latency_ms`, `agent_id`.

---

### 12. [MAJOR] Failure Modes Underspecified: No VerificationPolicy or DriftReport Schema

**Severity:** Major  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The `check-upstream` command emits verdicts (`UPDATE_WORTHWHILE`, `VENDORED_UPDATE`, etc.) but the design has **no**:
- `VerificationPolicy` enum (what to do on drift: `BLOCK`, `WARN`, `SKIP`, `AUTO_FIX`)
- `DriftReport` schema (structured drift details: which files, semantic vs syntactic, impact on target phases)
- Handling for: transient network failures, missing `vendor/upstream/` directory, hash collisions, partial verification (13/14 sources OK)

The `run_upstream_check` returns a report dict but no structured `action_required` field. The verification gate cannot make principled decisions — only pass/fail.

**Maintainability Requirement:** Define formal `VerificationPolicy` and `DriftReport` types with exhaustive failure mode handling before implementing any gate.

---

## Nit Findings

### 13. [NIT] Naming Inflation: "Cross-Plane Integration Layer" Over-Engineers a Simple Concept

**Severity:** Nit  
**Dimension:** Long-Term Tech Debt & Maintainability  
**Tech Debt Description:** The name suggests a sophisticated abstraction layer with adapters, transformers, runtime mediation. The actual mechanism is: "read two files and compare hashes." This naming inflation encourages over-engineering — future maintainers will expect a layer and build one.

**Maintainability Requirement:** Call it what it is: **Transpiler Fidelity Check** or **Artifact-Source Verification**. Names should reflect mechanism, not aspiration.

---

### 14. [NIT] Vendor Manifest Extension Over Parallel System

**Severity:** Nit  
**Dimension:** Code Reuse  
**Tech Debt Description:** The design "leverages existing vendor manifest infrastructure with git blob SHA-1" but only for drift detection. The vendor manifest already tracks: source URL, pinned SHA, fetch timestamp, file inventory, blob SHA-1 per file. **Why not extend it** to track `transpiler_output_hash` (semantic hash) and `last_verified_at`? That would make the manifest the single source of truth for "is this artifact current?" instead of inventing a parallel verification system.

**Maintainability Requirement:** Extend existing infrastructure before building parallel systems. The vendor manifest is the natural home for transpiler fidelity metadata.

---

## Structural Blind Spots

### 15. [BLIND SPOT] No Migration Path From Dual-Plane to Single-Plane

If the transpiler improves and artifacts become fully faithful, the dual-plane mandate becomes dead code. But it's encoded in `AGENTS.md`, `SKILL.md`, `check-gate`, and receipt schemas. Removing it requires coordinated changes across docs, tooling, and agent prompts. The design has **no "off ramp"** — it assumes dual-plane is permanent.

### 16. [BLIND SPOT] Organizational Ownership Ambiguity

- `upstream-sources.json` IN_REPO → owned by repo maintainers
- Verification receipts in `.git/` → owned by CI system (ephemeral)
- Verification receipts in `$TMPDIR/` → owned by agent runtime (ephemeral)

Three owners, no clear accountability. When verification fails, who fixes it? The transpiler team? The agent team? The repo maintainers? The design is silent.

### 17. [BLIND SPOT] Complexity Budget Spent on Wrong Problem

Every agent invocation now carries cognitive load: "read artifact, read source, compare, reconcile." Multiply by thousands of invocations. The complexity budget should be spent on:
- Making transpiler output **richer** (so agents don't need the source)
- Making transpiler **more reliable** (so artifacts are trustworthy)
- Making build **faster** (so re-transpilation is cheap)

Not on building a runtime verification layer that papers over transpiler gaps.

---

## Trade-Off Analysis

| Approach | Complexity | Trust Model | Agent Burden | Auditability | Migration Path |
|----------|------------|-------------|--------------|--------------|----------------|
| **Cross-Plane Layer (proposed)** | High (dual-plane runtime, split receipts, prompt enforcement) | Distrust build pipeline | High (read 2 files, reconcile) | Fragmented | None |
| **Build-Time Transpiler Verification** | Low (single gate, semantic hash compare) | Trust build pipeline | Zero | Centralized (build logs) | Natural (remove gate when transpiler proven) |
| **Self-Verifying Artifacts** | Medium (extend transpiler output schema) | Trust artifact | Zero (single file) | Embedded in artifact | Native (schema versioning) |
| **Transpiler Watch Mode** | Low (dev-time only) | Trust dev loop | Zero | Local only | N/A (dev tool) |

**The proposed design is the most complex, least auditable, highest agent burden, and has no migration path.** It optimizes for "verify at the last possible moment" instead of "guarantee correctness at the first possible moment."

---

## Recommendation

**Reject the Cross-Plane Integration Layer as designed.** The design has **fatal structural flaws**:

1. **Wrong layer:** Verification at runtime (P5) instead of build time
2. **Wrong location:** User workspaces lack both planes — verification must happen in source repo
3. **Wrong enforcement:** PROMPT_ONLY is unenforceable — needs tooling-level gates
4. **Product contradiction:** SKILL.md tells agents the opposite of what the design requires

**Instead, pursue Build-Time Transpiler Fidelity Verification:**

1. **Extend the vendor manifest** to include `transpiler_output_hash` (semantic hash of extracted fields) and `last_verified_at`
2. **Add a mandatory build gate** (`check-gate --verify-transpiler-fidelity`) that compares the current artifact's semantic hash against the manifest. Fail the build if they diverge.
3. **Make artifacts self-describing**: `component.md` includes `source_sha`, `source_path`, `transpiled_at`, `semantic_hash`
4. **Agents read only the artifact**. They trust it because the build pipeline guarantees it.
5. **When transpiler gaps are found**, fix the transpiler — don't paper over them with runtime dual-plane reading.

This achieves the stated goal ("agents work with code that matches the pinned upstream SHA") with **zero agent burden, centralized auditability, and a natural migration path** (the gate becomes a no-op once the transpiler is proven reliable).

---

## Files That Would Need Changes (If Design Proceeded Despite Structural Unsoundness)

### Core Implementation Files
1. `scripts/build_skills.py` — Add frontmatter fields, semantic hash, tier filtering
2. `skills/allrounder-workflow/bin/allrounder.py` — Add `--verify-upstream` flag, verification logic
3. `scripts/vendor_upstream.py` — Add tier filtering, hash abstraction
4. `skills/allrounder-workflow/bin/upstream_watch.py` — Add tier filtering
5. `skills/allrounder-workflow/references/verification-gate.md` — Add cross-plane verification guidance

### Configuration / Schema Files
6. `.egm/cross-plane.yaml` — New config file (or extend existing)
7. JSON Schema for ComponentManifest v1, DriftReport, VerificationPolicy

### Phase Skills (if no orchestrator)
8–13. All 9 phase skills (`allrounder-p1-substrate` through `allrounder-p9-release`) — add gate invocations

### Tests
14. `workflows/allrounder/tests/test_allrounder.py` — Unit tests for new verification logic
15. `skills/allrounder-workflow/evals/run_evals.py` — Eval checks for cross-plane behavior

### Distribution
16. `scripts/export_plugin_repo.py` — Ensure new verification logic exports correctly
17. `skills/release-manifest.json` — Rebuild after changes

---

*Report generated by Goldfish Reviewer (STRUCTURAL lens). No workspace modifications made.*
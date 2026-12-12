# Cross-Plane Integration Layer — ZOOM_OUT Stress-Test Report

**Mode:** BRAINSTORM (Upstream Concept Ideation)
**Lens:** Skeptical Architect — High-altitude simplicity, YAGNI, codebase reuse
**Date:** 2026-12-11

---

## Executive Summary

**This feature concept has Blocker-level strategic misalignment.** The Cross-Plane Integration Layer introduces a dual-plane reading mandate that solves a verification problem by adding architectural complexity, when the real need is simpler: **trust but verify the transpiled artifact against its source**. The design conflates *implementation-time drift detection* with *build-time artifact fidelity*, creating a permanent tax on every agent invocation for a problem that should be solved once at transpile time.

---

## Blocker Findings

### 1. YAGNI Violation: Dual-Plane Mandate at Implementation Time

**Severity:** Blocker
**Dimension:** Contrarian / YAGNI & Code Minimization

**Challenge/Risk:** The design requires every implementation agent (LLM) at Phase 5 (P5) to read **both** the compiled artifact (`build/compiled/.../component.md`) **and** the original upstream source (`vendor/upstream/...`). This is a permanent, per-invocation complexity tax. The stated goal — "ensure agents read actual runnable code at pinned SHA" — is a **build-time concern**, not an implementation-time concern.

If the transpiled artifact (`component.md`) faithfully represents the upstream source at the pinned SHA, agents need only read the artifact. If it doesn't, the transpiler is broken and should be fixed. Forcing agents to cross-reference two planes at runtime is a workaround for a transpiler fidelity problem, not a feature.

**Alternative / Reuse Opportunity:** Invest in **transpiler verification at build time**. A single `check-gate --verify-transpiler-fidelity` run during the build pipeline (or as a pre-commit gate) comparing `component.md` against `vendor/upstream/...` at the pinned SHA would catch drift once, authoritatively, without burdening every agent invocation. The existing vendor manifest infrastructure with git blob SHA-1 already supports this.

---

### 2. Architectural Dead-End: Prompt-Only Enforcement Is Unenforceable

**Severity:** Blocker
**Dimension:** Contrarian / YAGNI & Code Minimization

**Challenge/Risk:** The enforcement mechanism is **PROMPT_ONLY** — guidance in `AGENTS.md`/`SKILL.md` plus an optional CLI flag (`check-gate --verify-upstream`). This is not enforcement; it is documentation. LLMs do not reliably follow "read both files" instructions, especially when one file (the artifact) already contains the intent, phase mapping, and target files. Agents will optimize for the path of least resistance: read the artifact, skip the upstream source.

There is no runtime gate, no hook, no mandatory verification. The "verification receipts" stored in `.git/` or `$TMPDIR/` are ephemeral and unaudited. This creates a **false sense of security** — the system claims dual-plane reading but cannot prove it happened.

**Alternative / Reuse Opportunity:** If dual-plane reading is truly required, enforce it at the **tooling level**, not the prompt level. The `check-gate` CLI should be a mandatory pre-condition for Phase 5 entry, not an optional flag. Better: embed the upstream source reference *into* the artifact itself (e.g., `component.md` includes a `source_sha:` field and a `source_path:` pointer), so the artifact is self-verifying and agents need only read one file.

---

### 3. Scope Creep Disguised as Tiering: TIER1_ONLY (14 Sources) Is a Moving Target

**Severity:** Blocker
**Dimension:** Contrarian / YAGNI & Code Minimization

**Challenge/Risk:** Limiting scope to "14 sources with dual-plane operational integration across skills/ AND workflows/" sounds bounded, but:
- "Dual-plane operational integration" is undefined — does it mean the 14 sources already have both planes populated? Or that they *need* it?
- Skills and workflows are different abstraction layers with different update cadences. Coupling them under one integration layer creates cross-cutting dependency churn.
- The moment a 15th source is added, the tiering logic must be revisited. This is not a stable boundary; it's a snapshot of current state.

**Alternative / Reuse Opportunity:** Define the integration layer by **capability**, not by source count. If the transpiler produces faithful artifacts, *no sources need dual-plane reading*. If some sources have known transpiler gaps, fix the transpiler for those sources. Tiering by source count is a symptom of not trusting the transpiler.

---

## Major Findings

### 4. Receipt Storage Split Creates Audit Fragmentation

**Severity:** Major
**Dimension:** Contrarian / YAGNI & Code Minimization

**Challenge/Risk:** Splitting receipts — `upstream-sources.json` IN_REPO for adoption records, but verification receipts EPHEMERAL in `.git/` and `$TMPDIR/` — means **no single audit trail exists**. Adoption records say "we adopted this source at SHA X"; verification receipts say "we verified at time Y" but are thrown away. There is no queryable history of *whether* verification happened, *when*, or *what the result was*.

This fragments compliance evidence across three locations (repo file, git dir, tmp dir) with different retention policies. For any regulatory or security audit, this is a nightmare.

**Alternative / Reuse Opportunity:** Single source of truth. If receipts matter, store them in one place with a consistent schema (e.g., `build/verification-receipts/<source>-<sha>.json`). If they don't matter, don't create them. The current split satisfies neither.

---

### 5. Drift Detection via BLOB_SHA1 Is the Wrong Granularity

**Severity:** Major
**Dimension:** Contrarian / YAGNI & Code Minimization

**Challenge/Risk:** Using git blob SHA-1 for drift detection operates at **file-level granularity**. But the transpiled artifact (`component.md`) is a *derived* representation — it extracts intent, phase mapping, target files from the upstream source. A blob SHA change in the upstream source may be a whitespace change, a comment update, or a refactor that doesn't affect the extracted semantics. Conversely, a semantic change in the upstream source (e.g., a function signature change) might not change the blob SHA if the transpiler doesn't re-run.

Blob SHA tells you "the file changed," not "the extracted intent changed." This generates false positives (noise) and false negatives (missed semantic drift).

**Alternative / Reuse Opportunity:** Drift detection should be **semantic**, not syntactic. The transpiler should emit a content hash of the *extracted semantic fields* (intent, phase mapping, target files). Compare that hash at build time. If the semantic hash matches, the artifact is current regardless of blob SHA. If it differs, the artifact is stale regardless of blob SHA.

---

### 6. Phase 5 (P5) Trigger Is Too Late

**Severity:** Major
**Dimension:** Contrarian / YAGNI & Code Minimization

**Challenge/Risk:** Triggering dual-plane verification at **Phase 5 — Test-First Execution** means the agent has already done planning (P1-P4) based on potentially stale artifacts. If drift is detected at P5, the agent must re-do work. The verification should happen **before planning starts** (Phase 0 or Phase 1), so the agent plans against current reality.

Placing the gate at P5 optimizes for "catch drift before code writes" but ignores "catch drift before planning." The cost of re-planning is higher than the cost of re-verifying.

**Alternative / Reuse Opportunity:** Move verification to **build time** (pre-Phase 1). The artifact is either current or it isn't. If current, all phases proceed with confidence. If stale, the build fails and the transpiler re-runs. No per-phase gating needed.

---

## Nit Findings

### 7. "Cross-Plane Integration Layer" Naming Inflates a Simple Concept

**Severity:** Nit
**Dimension:** Contrarian / YAGNI & Code Minimization

**Challenge/Risk:** The name suggests a sophisticated abstraction layer with adapters, transformers, and runtime mediation. The actual mechanism is: "read two files and compare hashes." This naming inflation encourages over-engineering — future maintainers will expect a layer and build one.

**Alternative:** Call it what it is: **Transpiler Fidelity Check** or **Artifact-Source Verification**.

---

### 8. Vendor Manifest Infrastructure Already Exists — Why Not Use It Fully?

**Severity:** Nit
**Dimension:** Code Reuse

**Challenge/Risk:** The design "leverages existing vendor manifest infrastructure with git blob SHA-1" but only for drift detection. The vendor manifest likely already tracks: source URL, pinned SHA, fetch timestamp, file inventory. Why not extend it to track **transpiler output hash** and **last verified timestamp**? That would make the manifest the single source of truth for "is this artifact current?" instead of inventing a parallel verification system.

---

## Strategic Blind Spots

### 1. **The Allrounder Vision Is About Agent Autonomy, Not Agent Micromanagement**

The Allrounder workflow aims to give agents enough context to act autonomously. Forcing agents to cross-reference two planes at implementation time is **micromanagement via prompt**. It says: "We don't trust our build pipeline, so you (agent) do the quality control." This inverts the responsibility model. The build pipeline should guarantee artifact fidelity; agents should trust the artifact.

### 2. **Complexity Budget Is Spent on the Wrong Problem**

Every agent invocation now carries the cognitive load of "read artifact, read source, compare, reconcile." Multiply by thousands of invocations. The complexity budget should be spent on:
- Making the transpiler output *richer* (so agents don't need the source)
- Making the transpiler *more reliable* (so artifacts are trustworthy)
- Making the build *faster* (so re-transpilation is cheap)

Not on building a runtime verification layer that papers over transpiler gaps.

### 3. **No Migration Path From Dual-Plane to Single-Plane**

If the transpiler improves and artifacts become fully faithful, the dual-plane mandate becomes dead code. But it's encoded in `AGENTS.md`, `SKILL.md`, `check-gate`, and receipt schemas. Removing it requires coordinated changes across docs, tooling, and agent prompts. The design has no "off ramp" — it assumes dual-plane is permanent.

### 4. **Organizational Impact: Who Owns the Receipts?**

- `upstream-sources.json` IN_REPO → owned by the repo maintainers
- Verification receipts in `.git/` → owned by the CI system (ephemeral)
- Verification receipts in `$TMPDIR/` → owned by the agent runtime (ephemeral)

Three owners, no clear accountability. When verification fails, who fixes it? The transpiler team? The agent team? The repo maintainers? The design is silent.

---

## Trade-Offs With Alternative Approaches

| Approach | Complexity | Trust Model | Agent Burden | Auditability | Migration Path |
|----------|------------|-------------|--------------|--------------|----------------|
| **Cross-Plane Layer (proposed)** | High (dual-plane runtime, split receipts, prompt enforcement) | Distrust build pipeline | High (read 2 files, reconcile) | Fragmented | None |
| **Build-Time Transpiler Verification** | Low (single gate, semantic hash compare) | Trust build pipeline | Zero | Centralized (build logs) | Natural (remove gate when transpiler proven) |
| **Self-Verifying Artifacts** | Medium (extend transpiler output schema) | Trust artifact | Zero (single file) | Embedded in artifact | Native (schema versioning) |
| **Transpiler Watch Mode** | Low (dev-time only) | Trust dev loop | Zero | Local only | N/A (dev tool) |

**The proposed design is the most complex, least auditable, highest agent burden, and has no migration path.** It optimizes for "verify at the last possible moment" instead of "guarantee correctness at the first possible moment."

---

## Recommendation

**Reject the Cross-Plane Integration Layer as designed.**

Instead, pursue **Build-Time Transpiler Fidelity Verification**:

1. **Extend the vendor manifest** to include `transpiler_output_hash` (semantic hash of extracted fields) and `last_verified_at`.
2. **Add a mandatory build gate** (`check-gate --verify-transpiler-fidelity`) that compares the current artifact's semantic hash against the manifest. Fail the build if they diverge.
3. **Make artifacts self-describing**: `component.md` includes `source_sha`, `source_path`, `transpiled_at`, `semantic_hash`.
4. **Agents read only the artifact**. They trust it because the build pipeline guarantees it.
5. **When transpiler gaps are found**, fix the transpiler — don't paper over them with runtime dual-plane reading.

This achieves the stated goal ("agents work with code that matches the pinned upstream SHA") with **zero agent burden, centralized auditability, and a natural migration path** (the gate becomes a no-op once the transpiler is proven reliable).

---

## Closing Question for the Elephant

> If the transpiler cannot be trusted to produce faithful artifacts, why is it the source of truth for *planning* (Phases 1-4)? Either the artifact is trustworthy enough for the entire workflow, or it isn't. The Cross-Plane Layer admits it isn't — but only at Phase 5. That inconsistency is the real architectural smell.

*Report generated by Goldfish Reviewer (ZOOM_OUT lens). No workspace modifications made.*
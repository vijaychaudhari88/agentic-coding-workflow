# Goldfish ZOOM_OUT Review: Build-Time Transpiler Fidelity Verification

**Reviewer:** agent-13 (Goldfish)  
**Lens:** ZOOM_OUT — Strategic alignment, system-level coherence, product vision fit, organizational impact, long-term trajectory, trade-offs with alternatives  
**Target:** `docs/designs/build-time-transpiler-fidelity-verification.md`  
**Date:** 2026-12-11

---

## Executive Summary

**This design is directionally correct but strategically incomplete.** It correctly identifies the fatal flaws in the Cross-Plane Integration Layer (wrong timing, wrong location, unenforceable, product contradiction, layering violation) and proposes a build-time semantic hash gate as the alternative. However, it fails to address three strategic blind spots that will undermine the Allrounder product vision if shipped as-is:

1. **The "Self-Describing Artifact" Promise Is a Leaky Abstraction** — The design assumes agents can verify artifact freshness via `transpiled_at` and `semantic_hash` in frontmatter, but provides no mechanism for agents to *cryptographically verify* those fields weren't tampered with post-build. The artifact is self-describing but not self-*authenticating*.

2. **The Vendor Manifest Becomes a Single Point of Trust Failure** — Extending `vendor-manifest.json` with `transpiler_output_hash` centralizes trust in a file that itself has no integrity protection. A compromised build pipeline (or malicious maintainer) can rewrite both the artifact and the manifest in lockstep. The design has no supply-chain integrity story (no sigstore, no reproducibility attestation, no binary transparency).

3. **The Migration Path Ignores the Installed Plugin Reality** — The design treats `skills/` as the only runtime artifact, but `export_plugin_repo.py` *also* exports `vendor/upstream/` (line 208) and `workflows/allrounder/` (line 210). The claim "zero external source repos needed" is already violated in the exported plugin repo. The design doesn't reconcile this.

These are not implementation details — they are product-level architectural gaps that determine whether Allrounder can credibly claim "trustworthy, self-contained, portable" across 13+ harnesses.

---

## Strategic Context: What Allrounder Actually Is

Before critiquing the design, we must be precise about the product:

| Claim in SKILL.md | Reality in Code |
|-------------------|-----------------|
| "100% Self-Contained Skill Pack — zero external source repos need to be installed" | `export_plugin_repo.py` copies `vendor/upstream/` and `workflows/allrounder/` into the plugin repo (lines 208, 210) |
| "All workflow code, templates, references, and attribution live directly inside `skills/`" | `upstream-sources.json` in exported plugin still references `workflows/allrounder/templates/` paths (lines 231-240 rewrite them) |
| "Bundled Runtime Guardrails" via `allrounder.py` | `allrounder.py` is 1,600+ lines with embedded capability registry, phase definitions, lane logic — a monolith masquerading as a CLI |
| "Deterministic verification" via `check-gate` | `check-gate` does syntax/stub/secret/ledger checks but **no semantic fidelity verification of upstream adoption** |

**The product vision is: "A portable, verifiable, offline-first agentic workflow skill pack that works identically across 13+ harnesses without external dependencies."**

**The design's job is to close the gap between the vision and the reality.** It does this partially — but the three blind spots above leave the gap wide open for supply-chain attacks, silent drift, and harness-specific behavioral divergence.

---

## Blind Spot 1: Self-Describing ≠ Self-Authenticating

### The Design's Assumption
> "Agent verifies `transpiled_at` is recent (configurable threshold, e.g., <7 days). Agent trusts artifact fidelity — no need to read upstream source." (CUJ 3)

### The Reality
An agent reading `component.md` sees:
```yaml
source_sha: abc123...
transpiled_at: "2026-12-11T10:00:00Z"
semantic_hash: "sha256:deadbeef..."
contract_version: "1.0"
```

**Nothing in this design prevents:**
- A compromised CI runner from rewriting `transpiled_at` to "yesterday" while keeping an old `semantic_hash`
- A malicious maintainer from hand-editing `component.md` to change `mechanism` but keeping the same `semantic_hash` (hash collision aside, the field isn't bound to the content)
- An attacker who gains write access to `build/compiled/` from replacing the entire artifact with a crafted one that has a valid-looking hash

### Why This Matters Strategically
Allrounder's *entire value proposition* to harness adopters is **"you don't need to audit 40 upstream repos — we did it for you, and the artifact is the proof."** If the artifact can be spoofed post-build, the trust chain is broken at the weakest link: the artifact itself.

**The fix is not in this design's scope but must be acknowledged:** The artifact needs a **cryptographic attestation** (sigstore/Rekor entry, or at minimum a detached signature from the build key) that binds `semantic_hash` + `transpiled_at` + `contract_version` to the build identity. Without this, "self-describing" is security theater.

---

## Blind Spot 2: Vendor Manifest as Unprotected Root of Trust

### The Design's Architecture
```
vendor-manifest.json (source of truth)
    │
    ├── transpiler_output_hash (from build_skills.py)
    └── last_verified_at (timestamp)
         │
         ▼
check-gate --verify-transpiler-fidelity
    │
    ├── Reads manifest
    ├── Reads component.md semantic_hash
    └── Compares → PASS/FAIL
```

### The Attack Surface
1. **Manifest Tampering**: `vendor-manifest.json` is a plain JSON file in the repo. Anyone with write access (compromised CI token, malicious maintainer, supply-chain injection via `vendor_upstream.py` dependency) can update `transpiler_output_hash` to match a malicious artifact.
2. **No Reproducibility Proof**: The design assumes `build_skills.py` is deterministic, but there's no `reproducible-build` attestation. Two runs of the same transpiler on the same inputs *should* produce the same `semantic_hash` — but nothing verifies this property.
3. **No Binary Transparency**: There's no public log (Rekor, transparency log) where users can verify "this manifest hash was produced by this build at this time."

### Strategic Implication
Allrounder targets **13+ harnesses** (Claude Code, Codex, Cursor, Gemini, OpenCode, Windsurf, DeepSeek, Devin, Hermes, Kimi, Antigravity, etc.). Each harness installation is a **supply-chain endpoint**. If the plugin repo is compromised at the manifest level, *every downstream user* gets a poisoned skill pack with no way to detect it.

**This is not theoretical.** The `export_plugin_repo.py` script *is* the release pipeline. It copies `vendor/upstream/` (which includes `vendor-manifest.json`) into the plugin repo (line 208). A compromised `vendor-manifest.json` in the source repo → compromised manifest in the plugin repo → compromised artifacts in every user's workspace.

**The design needs at minimum:**
- A `manifest_signature` field (detached Ed25519 sig over canonical manifest JSON)
- A build-time reproducibility check (`build_skills.py --verify-reproducible`)
- Documentation of the trust model: "We trust the maintainer's signing key; verify the key fingerprint at install time."

---

## Blind Spot 3: The Exported Plugin Already Violates "Zero External Repos"

### The Evidence
`export_plugin_repo.py` line 208:
```python
_copy_entry(source_root / "vendor" / "upstream", dest_dir / "vendor" / "upstream")
```

Line 210:
```python
_copy_entry(source_root / "workflows" / "allrounder" / sub, dest_dir / "workflows" / "allrounder" / sub)
```

The exported plugin repo **contains the Reference Plane** (`vendor/upstream/`) and the **workflow source** (`workflows/allrounder/`). The SKILL.md claim ("zero external source repos need to be installed") is **false for the distributed artifact**.

### Why the Design Misses This
The design focuses on *user workspaces* (where `skills/` is installed) and assumes `vendor/upstream/` and `build/compiled/` are not distributed. But the **plugin distribution channel** *does* distribute them. This creates a bifurcated trust model:

| Channel | Artifacts Distributed | Fidelity Verification |
|---------|----------------------|----------------------|
| User workspace (via installer) | `skills/` only | **This design's gate** |
| Plugin repo (GitHub) | `skills/` + `vendor/upstream/` + `workflows/allrounder/` | **No gate exists** |

An attacker who compromises the plugin repo can modify `vendor/upstream/` files *and* `vendor-manifest.json` in lockstep. Users who install from the plugin repo (Option 1, 2, 3 in README.md) get the poisoned Reference Plane with a matching manifest. The build-time gate only runs in the *maintainer's CI* — not in the user's environment.

### Strategic Fix Required
The design must declare **which distribution channel is the trust anchor**:
- **Option A**: Plugin repo is the trust anchor → gate must run *on plugin repo publish* (GitHub Actions), and `vendor/upstream/` in the plugin repo must be covered by the gate.
- **Option B**: Maintainer's CI is the trust anchor → plugin repo must *not* contain `vendor/upstream/` (strip it in `export_plugin_repo.py`), and users must verify the plugin repo against a signed manifest.

**The current design implicitly assumes Option B but the code implements Option A.** This inconsistency will cause silent trust failures.

---

## Additional Strategic Risks

### 1. Semantic Hash Algorithm Is Underspecified (Open Question 1)
The design lists three options but commits to none. This is a **protocol ossification risk**: if v1 uses (a) canonical JSON SHA-256 and v2 needs (b) normalized concatenation, *every artifact in the ecosystem becomes invalid*. The `contract_version` field helps but doesn't solve migration — it just versions the breakage.

**Recommendation**: Pick (a) SHA-256 of canonical JSON (sorted keys, deterministic serialization) and *freeze it in a schema file* (`.egm/transpiler-contract-v1.json` as planned). Treat any change as a major version requiring coordinated rollout.

### 2. Staleness Threshold Is a UX Trap (Open Question 2 + CUJ 3)
> "`--max-staleness-days` (default 7) checks `transpiled_at` freshness"

**7 days is arbitrary and dangerous.** Consider:
- Upstream repo hasn't changed in 30 days → artifact is "stale" by this metric but *semantically current*
- Upstream repo changed yesterday but maintainer hasn't re-vendored → artifact is "fresh" but *semantically stale*

The design conflates *build recency* with *semantic currency*. A better signal: **compare `source_sha` in artifact against `last_seen_sha` in `upstream-sources.json`**. If they match, the artifact reflects the pinned source — regardless of when it was built.

### 3. The Gate Adds Latency to a Hot Path
`check-workspace.sh` runs on every PR and locally. Adding `build_skills.py --compile` (which re-renders the entire `build/compiled/` tree — see lines 410-431 in `build_skills.py`) + the new gate adds **~10-30 seconds** to the check. This encourages developers to skip it locally (`ALLROUNDER_VERIFY_TRANPILER=0`).

**The design mentions a feature flag** but doesn't address the *developer experience* of a slow gate. Consider:
- Incremental verification (only changed components)
- Caching semantic hashes between runs
- Making the gate *async* in CI (non-blocking warning → blocking after 30 days)

### 4. No Story for "What Happens When the Gate Fails in CI"
The design says: "No merge until transpiler is fixed or manifest is updated (intentional change)." But:
- Who decides it's "intentional"? A maintainer? The PR author?
- What if the transpiler *has a bug* that produces wrong hashes? The gate becomes a denial-of-service.
- There's no "break-glass" procedure documented for emergency merges.

This is a **governance gap**, not a technical one. But it determines whether the gate gets disabled in practice.

### 5. The "Natural Migration Path" Assumes Transpiler Reliability
> "The verification gate becomes a no-op once the transpiler is proven reliable"

**Transpilers are never "proven reliable" — they are continuously maintained.** Upstream sources change (40 repos, 30-day cadence), transpiler logic evolves, new edge cases appear. The gate *must remain active forever* as a regression detector. Framing it as "temporary until proven" sets wrong expectations and encourages future removal.

---

## What This Design Enables (The Good)

Despite the blind spots, the design **correctly solves the immediate architectural crisis**:

| Cross-Plane Layer (Rejected) | Build-Time Verification (This Design) |
|------------------------------|---------------------------------------|
| Runtime dual-plane reading in user workspaces | Build-time only; user workspaces get `skills/` only |
| PROMPT_ONLY enforcement (unenforceable) | Mandatory CI gate (enforceable) |
| Layering violation (Reference Plane at runtime) | Clean separation: Reference Plane → Build → Product Plane |
| Token overhead (agents read full upstream) | Zero token overhead (agents read distilled artifact) |
| No migration path | Feature-flagged rollout, backward compat |

**This is a genuine architectural improvement.** The pivot from "verify at implementation time" to "verify at build time" is the right strategic move. The design deserves credit for synthesizing 7 Goldfish reviews into a coherent alternative.

---

## What This Design Costs (Complexity Budget)

| Component | New Complexity | Maintenance Burden |
|-----------|---------------|-------------------|
| `build_skills.py` semantic hash computation | ~50 lines, new crypto dependency | Must stay deterministic across Python versions |
| `vendor_upstream.py` manifest extension | ~30 lines, schema evolution | Backward compat for legacy entries |
| `allrounder.py` new `check-gate` subcommand | ~100 lines, diff logic | Field-level diff output maintenance |
| `.egm/transpiler-contract-v1.json` schema | New file, versioning policy | Schema evolution process needed |
| Tests (7 new test cases) | ~150 lines | Must cover hash collision, staleness, drift, back-compat |
| `check-workspace.sh` integration | 2 new lines | CI latency impact |

**Total: ~330 lines of new code + 1 schema file + test burden.** For a project that values "zero-slop, deterministic gates," this is acceptable *if* the blind spots are addressed. Without the blind spot fixes, this complexity buys a **false sense of security**.

---

## Recommendation: Conditional Approval with Blocking Fixes

**Do not merge this design as-is.** Require the following additions before implementation:

### Blocking (Must Fix Before Implementation)
1. **Artifact Attestation**: Add a `build_attestation` field to `component.md` frontmatter — a detached signature (Ed25519) over `semantic_hash || transpiled_at || contract_version` produced by the build key. Document the key management model.
2. **Manifest Integrity**: Add `manifest_signature` to `vendor-manifest.json` — same signature scheme. `check-gate` must verify both signatures.
3. **Plugin Repo Alignment**: Update `export_plugin_repo.py` to either (a) strip `vendor/upstream/` and `workflows/allrounder/` from the export, or (b) run the fidelity gate as a GitHub Action on the plugin repo at publish time. Pick one and document the trust model.
4. **Staleness Signal**: Replace `--max-staleness-days` with `--max-sha-drift` comparing `artifact.source_sha` vs `upstream-sources.json.last_seen_sha`. Time-based staleness is the wrong metric.

### Non-Blocking (Fix in Follow-Up)
5. **Reproducibility Attestation**: Add `build_skills.py --verify-reproducible` that re-renders and compares hashes. Run in CI nightly.
6. **Break-Glass Procedure**: Document emergency merge process when gate fails (signed maintainer override, audit trail).
7. **Incremental Verification**: Cache semantic hashes by component; only re-verify changed components.
8. **Contract Freeze**: Publish `.egm/transpiler-contract-v1.json` *before* implementation and treat any change as major version.

---

## Final Assessment

| Criterion | Score | Notes |
|-----------|-------|-------|
| **Strategic Alignment** | 7/10 | Correct pivot, solves immediate architectural crisis |
| **System Coherence** | 5/10 | Trust model bifurcated between CI and plugin repo |
| **Product Vision Fit** | 6/10 | Enables "self-contained" claim but doesn't secure it |
| **Long-Term Trajectory** | 4/10 | No supply-chain integrity; technical debt in attestation |
| **Trade-off Clarity** | 8/10 | Honest about alternatives, clear rejection rationale |

**Verdict**: **CONDITIONALLY APPROVED** — The design addresses the right problem with the right architectural direction, but the three blind spots (artifact authentication, manifest integrity, plugin repo alignment) are *product-level security gaps* that will be exploited if shipped. Fix the blocking items, then proceed.

---

*Review conducted under EGM Goldfish ZOOM_OUT protocol. No implementation context retained — only strategic assessment of the design document against the Allrounder product vision and codebase reality.*
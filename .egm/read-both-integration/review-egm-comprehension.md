# Cross-Plane Integration Layer — Comprehension Stress-Test Report

**Mode:** BRAINSTORM  
**Lens:** COMPREHENSION (naive reader / fresh team member)  
**Date:** 2026-12-11

---

## Executive Summary

This design imposes **high cognitive load** on both humans and LLM agents. The core mental model — "dual-plane reading" — is not self-explanatory, the terminology is opaque without a glossary, and the enforcement mechanism (PROMPT_ONLY) creates a trust-but-verify gap that will confuse newcomers. Several concepts reference infrastructure ("vendor manifest," "Allrounder workflow," "Phase 5") that a new developer has no reason to know exists. The design needs a **Conceptual Onboarding Document** before it can be implemented.

---

## Blocker-Level Findings

### 1. "Cross-Plane" and "Dual-Plane" Are Undefined Metaphors
**Severity:** Blocker  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** The terms "cross-plane," "dual-plane," "Plane 1," "Plane 2" appear nowhere in the concept with definitions. A naive reader asks: *What is a plane? Why two? Is this a geometric metaphor? A deployment tier? A git branch strategy?*  
**Ergonomic Requirement:** Define "plane" in the concept brief. If it means "artifact plane" (transpiled intent) vs. "source plane" (runnable code), say that. If it means something else, explain the metaphor. Never ship jargon without a one-sentence definition.

### 2. "Allrounder Workflow" Is an Assumed Prerequisite
**Severity:** Blocker  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** The entire feature is "for the Allrounder workflow," but the concept never defines what that workflow is, its phases, or why it exists. A new developer cannot evaluate whether this integration layer solves a real problem without knowing the parent workflow.  
**Ergonomic Requirement:** Either (a) include a 3-sentence summary of the Allrounder workflow and its phases in the concept brief, or (b) link to its canonical documentation. The concept must be readable standalone.

### 3. "Phase 5 (P5) — Test-First Execution" Is an Opaque Trigger
**Severity:** Blocker  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** "Phase 5" implies a numbered sequence (P1–P4 exist), but none are described. Why does the integration layer trigger *only* at P5? What happens in P1–P4? Does the agent read only one plane before P5? The trigger logic is invisible.  
**Ergonomic Requirement:** Document the phase model or link to it. Explain the *reason* for P5 gating (e.g., "earlier phases are design-only; P5 is when code is written, so drift matters").

### 4. PROMPT_ONLY Enforcement Creates a Silent Failure Mode
**Severity:** Blocker  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** "PROMPT_ONLY (AGENTS.md/SKILL.md guidance + CLI verification via `check-gate --verify-upstream`)" means: *we tell the agent to do it, and provide a CLI to check, but nothing stops the agent from skipping it.* A new developer will ask: "So the agent can just... not read the upstream source? And we only catch it if someone runs the CLI manually?" This is not enforcement — it's a honor system with a linting tool.  
**Ergonomic Requirement:** Be honest about the trust model. If it's prompt-only, call it "Advisory Guidance with Optional Verification." If enforcement is desired, the design must specify *where* the gate runs (pre-commit? CI? agent runtime hook?) and what happens on failure.

### 5. "TIER1_ONLY (14 sources)" References an Undefined Classification
**Severity:** Blocker  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** What is Tier 1? What are Tiers 2–N? Why 14? The number "14" appears as magic — is it a current count or a hard limit? A new developer cannot reason about scope creep or future expansion.  
**Ergonomic Requirement:** Define the tiering criteria (e.g., "Tier 1 = skills/ and workflows/ repos with dual-plane operational integration"). Explain whether 14 is a snapshot or a cap.

---

## Major Findings

### 6. Receipt Storage Split (IN_REPO vs EPHEMERAL) Is Confusing Without Rationale
**Severity:** Major  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** Two storage locations for "receipts" with different lifetimes and purposes:
- `upstream-sources.json` (in-repo, adoption records)
- `.git/` and `$TMPDIR/` (ephemeral, verification receipts)

A naive reader asks: *Why split them? What is an "adoption record" vs a "verification receipt"? When does each get created? Who reads them?* The design mentions "leverages existing vendor manifest infrastructure" — but that infrastructure is not described.  
**Ergonomic Requirement:** Add a table: | Receipt Type | Storage | Lifetime | Producer | Consumer | Purpose |. Explain the "vendor manifest infrastructure" or link to its docs.

### 7. BLOB_SHA1 Drift Detection Assumes Git Internals Knowledge
**Severity:** Major  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** "BLOB_SHA1 (leverages existing vendor manifest infrastructure with git blob SHA-1)" — this assumes the reader knows:
- What a git blob is (vs commit/tree SHA)
- Why blob SHA-1 detects content drift better than commit SHA
- What the "vendor manifest infrastructure" stores

Most application developers don't know git object internals. This is a leaky abstraction.  
**Ergonomic Requirement:** Explain in one sentence: "We hash the *file contents* (git blob) not the *commit*, so we detect when upstream source files change even if the commit hasn't." Define "vendor manifest" or link to it.

### 8. Agent Instructions Are Scattered Across Two Files (AGENTS.md + SKILL.md)
**Severity:** Major  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** "AGENTS.md/SKILL.md guidance" — which file says what? Does the agent read both? In what order? If they conflict, which wins? A new developer (or agent) has to hunt across two files to understand the full protocol.  
**Ergonomic Requirement:** Consolidate into a single "Cross-Plane Reading Protocol" document, or clearly partition: AGENTS.md = workflow-level rules, SKILL.md = skill-specific invocation patterns. Link them bidirectionally.

### 9. The CLI Verification Tool (`check-gate --verify-upstream`) Is a Black Box
**Severity:** Major  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** What does this command *actually do*? Does it:
- Compare blob SHAs between `build/compiled/...` and `vendor/upstream/...`?
- Check that `upstream-sources.json` exists and is valid?
- Fail the build? Print a warning? Exit non-zero?
- Run automatically in CI or only manually?

The concept treats it as a known entity. It is not.  
**Ergonomic Requirement:** Specify the CLI contract: inputs, outputs, exit codes, CI integration point. If it doesn't exist yet, say "to be implemented" and sketch the interface.

### 10. Path Conventions Are Implicit and Fragile
**Severity:** Major  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** Two path patterns are given as examples:
- `build/compiled/<repo>/<component>/component.md`
- `vendor/upstream/<repo>/...`

But: What is `<repo>`? What is `<component>`? Are these fixed conventions? Can a repo have multiple components? What if the upstream source is a monorepo? The `...` in the second path is especially dangerous — it hides complexity.  
**Ergonomic Requirement:** Define the path schema formally. Provide 3–5 concrete examples covering mono-repo, multi-component, and edge cases.

---

## Nit-Level Findings

### 11. "Pinned SHA" Is Used Without Explanation
**Severity:** Nit  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** "actual runnable code at pinned SHA" — developers know "pinned version," but "pinned SHA" specifically means a git commit hash locked in a manifest. Worth a one-line gloss: "pinned SHA = immutable git commit hash recorded in the vendor manifest."

### 12. "Transpiled Artifact" Implies a Build Step That Isn't Described
**Severity:** Nit  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** `build/compiled/.../component.md` is a "transpiled artifact" — but what transpiles it? When? From what source? Is this part of the Allrounder workflow? The concept treats the artifact as a given.  
**Ergonomic Requirement:** One sentence: "The Allrounder workflow's P3 (Transpile) phase generates component.md from the upstream source + intent annotations."

### 13. No Error/Recovery Scenarios Described
**Severity:** Nit  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** What happens when:
- Drift is detected at P5?
- The upstream source is unavailable?
- The transpiled artifact is missing?
- The agent ignores the prompt and reads only one plane?

The design is happy-path only.  
**Ergonomic Requirement:** Add a "Failure Modes & Recovery" section to the concept brief, even if brief.

### 14. No Migration/Adoption Path for Existing Repos
**Severity:** Nit  
**Dimension:** UX & Developer Ergonomics  
**Usability Friction:** "14 sources with dual-plane operational integration" — are these 14 already set up? If not, how does a repo opt in? What's the onboarding checklist?  
**Ergonomic Requirement:** Sketch the adoption flow: manifest creation → path configuration → CI integration → agent skill update.

---

## Cognitive Load Assessment

| Actor | Load Source | Estimated Difficulty |
|-------|-------------|----------------------|
| **New Human Developer** | Undefined terms (plane, tier, phase, manifest, blob SHA), scattered docs, implicit conventions | **High** — needs 30–60 min of reading + asking questions to form a mental model |
| **LLM Agent (Implementation)** | Must read AGENTS.md + SKILL.md + understand dual-plane reading + invoke CLI verification + handle drift | **High** — prompt-only enforcement means the agent must *choose* to comply; easy to hallucinate compliance |
| **LLM Agent (Reviewer/Auditor)** | Must verify both planes were read, check receipts, run CLI | **Medium** — verification is deterministic if CLI exists |
| **Maintainer** | Two receipt stores, drift detection logic, tier governance | **Medium-High** — split storage adds operational complexity |

---

## Recommended Remediations (Priority Order)

1. **Write a "Cross-Plane Integration Layer — Conceptual Onboarding" doc** (2–3 pages) that defines: plane, tier, phase, vendor manifest, blob SHA, adoption record, verification receipt, transpiled artifact. Link it from the concept brief.

2. **Define the Allrounder workflow phases (P1–P5)** in one paragraph or link to canonical doc. Explain *why* P5 is the trigger.

3. **Rename or clarify "PROMPT_ONLY"** — if it's advisory, call it "Advisory." If there's a gate, specify where it runs (CI? pre-commit? agent runtime?) and the failure behavior.

4. **Consolidate agent guidance** into a single `CROSS_PLANE_READING_PROTOCOL.md` referenced by both AGENTS.md and SKILL.md.

5. **Specify the `check-gate --verify-upstream` CLI contract** (inputs, outputs, exit codes, CI integration).

6. **Formalize path schemas** with a table and 5 concrete examples.

7. **Add a Failure Modes section** to the concept brief.

8. **Document the adoption path** for the 14 Tier-1 sources (and future tiers).

---

## Final Verdict

**This design is not comprehensible to a new developer today.** It assumes deep institutional knowledge (Allrounder workflow, vendor manifest, phase model, tier classification, git blob semantics) and uses opaque terminology ("plane," "cross-plane," "dual-plane") without definitions. The enforcement model (PROMPT_ONLY) is misleadingly named and creates a silent failure mode. The receipt storage split adds operational complexity without explained benefit.

**Before implementation:** Produce the Conceptual Onboarding doc, define the phase model, clarify enforcement, and specify the CLI contract. The concept brief should be readable by a developer who has never heard of "Allrounder" or "vendor manifest."

---

*End of report*
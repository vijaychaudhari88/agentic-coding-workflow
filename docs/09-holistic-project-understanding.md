# Project Understanding & Holistic Architecture

**Date:** 2026-12-11  
**Status:** Canonical (verified against workspace state)

---

## 1. The Core Thesis
This repository is an **evidence-graded agentic engineering knowledge base** and **applied workbench**. It proves that **workflow structure and verification oracles beat raw model capabilities**, provided that structure enforces falsifiable gates rather than mere ceremony.

## 2. System Model (Two-Plane Architecture)
The workspace is bifurcated into two insulated planes to ensure product integrity and token economy:

| Plane | Scope | Contents | Policy |
|---|---|---|---|
| **Reference Plane** | External Substrate | 33 shallow clones (`temp_repos/`), 29 AST graphs (`graphify-results/`), 24-repo vendor snapshot (`vendor/upstream/`). | Ignored by Git, search, and agents. |
| **Product Plane** | Allrounder Workflow | 9-phase adaptive workflow, `allrounder.py` CLI router, portable AAIF skills, 28 repo maps, and 2 evidence-graded studies. | Committed, curated, and optimized for prompt caching. |

## 3. Four-Layer Functional Stack

### Layer 1: Workspace Control Plane
- **Governance:** `AGENTS.md` (<200L static prefix) + `CONTEXT_LEDGER.md` (anchored state).
- **Boundaries:** 4 layered ignore files (`.gitignore`, `.ignore`, `.agentignore`, `.graphifyignore`) reducing agent exposure to <0.02% of disk bloat.
- **Hygiene:** `scripts/stub-audit.py` (zero-stub/AST/link gate) and `bounded-exec.sh` (lossless CLI output).

### Layer 2: Evidence-Graded Research
- **SDLC Study:** Formulates the 4-layer AAIF architecture and 8-phase gate chain; identifies verification review as the primary agentic bottleneck.
- **Token Study:** Targets 50%–90% savings via Clean Orchestrator/Dirty Subagent patterns, cache-topology optimization, and 50%–60% compaction triggers.

### Layer 3: Structural Maps & Code Intelligence
- **Mappings:** 28 repo catalogs + 9 category summaries (Skills, Workflows, Agents, CLI, etc.).
- **Graphs:** ~800,000 node AST graphs enabling structural navigation without flooding context.

### Layer 4: Universal Allrounder Workflow (`v2.0`)
- **Adaptive Execution:** 4 Lanes (0–3) to match task complexity; 9 Target Profiles (Web, Android, macOS, AI, etc.) to match platform oracles.
- **CLI Router:** `allrounder.py` (doctor, classify, scaffold, check-gate, prove-run).
- **Integrity:** SHA-pinned vendor snapshot, mirror-pair registry enforcement, and cryptographic receipt lifecycle.

## 4. Current State
The workspace is **hardened and verified** (all checks passed). Every finding from the 33-repo corpus is distilled into the Allrounder product, which remains self-contained, offline-compatible, and MIT-licensed.

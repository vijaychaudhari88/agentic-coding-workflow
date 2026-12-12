# Project Understanding Documentation Hub

This directory records a comprehensive, empirically verified architectural and operational understanding of the **Agentic Coding Workflow** repository as of **2026-12-08**.

Every file path, line count, file size, symbol name, test result, and discrepancy documented here was verified directly against files and command outputs in this workspace.

---

## Architecture at a Glance

```mermaid
flowchart TB
    subgraph CTRL["1 · Workspace Control Plane (~26 KB)"]
        direction LR
        AG["AGENTS.md &lt;200L + CLAUDE.md symlink"]
        LD["CONTEXT_LEDGER.md (6 invariants)"]
        SK["skills/token-economy/SKILL.md"]
        SC["scripts/{check-workspace,bounded-exec,stub-audit} + .githooks/"]
        IG[".gitignore · .ignore · .agentignore · .graphifyignore"]
    end

    subgraph RES["2 · Evidence-Graded Research Studies (0.83 MB)"]
        direction LR
        S1["universal-agentic-sdlc-workflows/ (16 files, ~30k words)"]
        S2["token-economy-optimization/ (12 files, ~8.5k words, 3 deliverables)"]
    end

    subgraph MAP["3 · Structural Maps & Graph Summaries (~0.19 MB .md)"]
        direction LR
        MR["mapping-results/ (28 by-repo + 9 category + 3 index)"]
        GM["graphify-results/{index,project-level,categories,small-repos,medium-repos}/"]
    end

    subgraph RAW["4 · Ignored Local Substrate (~5.74 GiB total disk)"]
        direction LR
        TR["temp_repos/ (33 shallow clones · 1.91 GiB)"]
        GR["graphify-results/{small,medium,medium-repos}/*/graphify-out/ (29 graph.json · 2.54 GiB)"]
        GO["graphify-out/graphify-out/ (33,332 AST cache files · 1.28 GiB)"]
    end

    CTRL -->|"governs & protects"| RES
    CTRL -->|"shields & bounds"| RAW
    RES -->|"cites & audits"| MAP
    MAP -->|"abstracts"| RAW
```

---

## Document Guide

| File | Focus | Read If You Want To… |
|---|---|---|
| [`01-project-architecture-and-lifecycle.md`](01-project-architecture-and-lifecycle.md) | System model, 5-stage project evolution, exact disk & Git state | Understand *why* this repo looks the way it does, what is committed vs untracked, and how `~1.1 MB` of curated insight sits atop `~5.74 GiB` of local artifacts |
| [`02-workspace-governance-tooling-and-hooks.md`](02-workspace-governance-tooling-and-hooks.md) | `AGENTS.md`, `CONTEXT_LEDGER.md`, 4 ignore layers, `scripts/`, `.githooks/`, `skills/`, local CLI/MCP environment | Work inside or maintain the workspace scripts, pre-commit safety gates, token-economy controls, and Termux/Antigravity tooling |
| [`03-repo-corpus-mappings-and-graphs.md`](03-repo-corpus-mappings-and-graphs.md) | Reconciliation of the 33 cloned repos, 28 mappings, 29 AST graphs, and deep code-audit corrections | Navigate the reference repositories across all 7 categories and see where legacy mapping files miss real runtime code |
| [`04-research-studies-synthesis.md`](04-research-studies-synthesis.md) | Cross-study synthesis of both late-2026 PDF research studies and their unified engineering blueprint | Grasp the theoretical and empirical backbone behind the workspace (SDLC gates, verification oracles, caching math, routing, slop defense) |
| [`05-anomalies-gaps-and-recommendations.md`](05-anomalies-gaps-and-recommendations.md) | Observed quirks, broken links, stale metrics, orphaned caches, missing tools, and actionable backlog | See every factual inconsistency found across existing files without mutating them, plus a safe priority checklist for cleanup or commits |
| [`06-allrounder-workflow-proposal.md`](06-allrounder-workflow-proposal.md) | Universal Allrounder AI Agentic Coding Workflow summary & links into [`workflows/allrounder/`](../workflows/allrounder/README.md) | Adopt a single universal workflow spanning Web, Android, macOS, PC Desktop, Backend, Scripts, Games, and AI/RAG/MCP/Eval tasks |
| [`07-workflow-hardening.md`](07-workflow-hardening.md) | Four cross-cutting contracts (Ledger, Artifact Schema, Capability Probe, Non-Interactive, Receipt Lifecycle) from 74 friction items; T1-T9 task summary; CUJs; traceability; verification commands | Understand the hardening that makes every gate falsifiable and every phase agent non-blocking after a full Lane-2 run |
| [`08-upstream-source-integration.md`](08-upstream-source-integration.md) | Complete pipeline from external repository to installed product: registry schema, corpus analysis, distillation, license-gated vendor snapshot, export, install, drift watch, playbooks | Understand exactly how material is taken from other repos, what is shipped, and what is deliberately excluded |
| [`09-holistic-project-understanding.md`](09-holistic-project-understanding.md) | Complete project architecture, two-plane model, four-layer stack, and current verification state | Grasp the entire system model and how all components interrelate in one document |
| [`10-how-the-plugin-works.md`](10-how-the-plugin-works.md) | Plain-English, end-to-end explainer: installation → classify → 9 phases → gates → receipts → updates | Understand how the plugin works in simple words, from install to finish, without reading source code |
| [`11-adoption-protocol.md`](11-adoption-protocol.md) | Binding protocol for taking a new repo, skill, or tool into the plugin: license/security screen, phase fit, verdict rubric, snapshot, registry, proof gates, rollback | Decide whether and how to adopt something new without breaking provenance or license policy |

---

## Recommended Reading Paths

| Persona | Path | Outcome |
|---|---|---|
| **Maintainer / GitHub Contributor** | `01` → `02` → `05` | Safe git staging, understand hook/script invariants, review open anomalies before pushing |
| **Coding Agent / Tool Builder** | [`../AGENTS.md`](../AGENTS.md) → `02` → `04` | Internalize token-economy rules, static prefix hygiene, verification boundaries, and SDLC gates |
| **Ecosystem Researcher** | `03` → `04` → [`../research-study/README.md`](../research-study/README.md) | Explore the 33-repo taxonomy, Graphify structural patterns, and `[A]/[B]/[C]/[X]` evidence grades |

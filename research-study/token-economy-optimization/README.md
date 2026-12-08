# Token Economy & Context Optimization — Deep Study & Applied Blueprints

**Source documents:**
- Canonical: `Agentic Token Optimization Prompt Research (1).pdf` (11 pages · 247,739 bytes · 52 `Works cited`)
- Earlier export: `Agentic Token Optimization Prompt Research.pdf` (9 pages · 225,239 bytes · identical body, omits `Works cited`)
**Producer:** Skia/PDF m159 Google Docs Renderer
**Study & application date:** 2026-12-08
**Status:** Applied directly to this workspace (`AGENTS.md`, `.ignore`, `.agentignore`, `.gitignore`, `.graphifyignore`, `CONTEXT_LEDGER.md`, `scripts/`, `.githooks/pre-commit`, `skills/token-economy/`) and reconstructed below with offline evidence grading against local tools and `temp_repos/`.

---

## 1. What This Study Is

The source PDF contains two layers:
1. **A 9-section systems synthesis** (*Token Economy and Context Optimization in Autonomous Agentic Coding Workflows*) targeting a 50%–90% reduction in total tokens-per-completed-task without quality loss.
2. **A "Required Deliverable: Deep Research Prompt"** requesting a 7-pillar technical analysis plus three concrete artifacts: a **Comparative Decision Matrix**, **Reference Blueprints**, and an **Anti-Pattern & Failure Mode Catalog**.

This directory preserves the verbatim extraction in [`_extract/full.txt`](_extract/full.txt), evaluates every claim offline using the repository's `[A]`/`[B]`/`[C]`/`[X]` rubric, delivers all three requested artifacts, and links every pattern to live workspace files and local repositories.

## 2. File Map

| File | Contents | Covers |
|---|---|---|
| [`01-executive-brief.md`](01-executive-brief.md) | Thesis, 7-pillar map, headline numbers, workspace application summary | Executive overview |
| [`02-evidence-audit.md`](02-evidence-audit.md) | Offline claim grading (`[A]`/`[B]`/`[C]`/`[X]`), local telemetry (`rtk gain`), repo checks, PDF defect audit | Evidence quality |
| [`03-local-metric-trap-and-noise-pruning.md`](03-local-metric-trap-and-noise-pruning.md) | Pillar 1 & CLI filtering: Local Metric Trap, RoPE U-curve, lossless noise pruning vs truncation | Pillar 1 |
| [`04-prompt-caching-and-routing.md`](04-prompt-caching-and-routing.md) | Pillars 2 & 6: static-to-ephemeral prefix topology, 5m vs 1h TTL math, Clean Orchestrator / Dirty Subagent, gateways | Pillars 2, 6 |
| [`05-ast-indexing-and-compaction.md`](05-ast-indexing-and-compaction.md) | Pillars 3 & 4: Tree-sitter + Personalized PageRank, 50%–60% compaction trigger, Observation Masking, `CONTEXT_LEDGER.md` | Pillars 3, 4 |
| [`06-mcp-lazy-loading-browser-qa-and-guardrails.md`](06-mcp-lazy-loading-browser-qa-and-guardrails.md) | Pillars 5 & 7: MCP per-turn schema tax, lazy loading, A11y tree vs raw DOM, Slop Debt gates | Pillars 5, 7 |
| [`07-comparative-decision-matrix.md`](07-comparative-decision-matrix.md) | **Deliverable 1:** Comparative Decision Matrix across complexity, savings, cache compatibility, regression risk | Deliverable 1 |
| [`08-reference-blueprints.md`](08-reference-blueprints.md) | **Deliverable 2:** Templates + live links for `.ignore`/`.agentignore`, bounded wrappers, `CONTEXT_LEDGER.md`, `AGENTS.md`, stub hook | Deliverable 2 |
| [`09-antipattern-failure-catalog.md`](09-antipattern-failure-catalog.md) | **Deliverable 3:** Catalog of failure modes where naive token cutting backfires, plus deterministic fixes | Deliverable 3 |
| [`10-cross-reference-local-repos.md`](10-cross-reference-local-repos.md) | Offline cross-reference to `rtk`, `OmniRoute`, `graphify`, `jcodemunch`, `agy-fast`, and `temp_repos/` | Local corpus |
| [`11-critical-analysis-and-sources.md`](11-critical-analysis-and-sources.md) | Critical synthesis, tensions with `universal-agentic-sdlc-workflows`, and all 52 `Works cited` grouped by tier | Judgment & sources |

## 3. Architecture Applied to This Workspace

```mermaid
flowchart LR
    IG[".ignore / .agentignore / .gitignore<br/>shield temp_repos, raw graph.json, _extract"] --> LOC["Locate-Before-Reading<br/>mapping-results + graphify + rg"]
    AG["AGENTS.md (&lt;200L, static prefix)<br/>+ SKILL.md progressive disclosure"] --> CACHE["Prefix Cache Stability<br/>Static -&gt; Ledger -&gt; Ephemeral"]
    CLI["rtk + bounded-exec.sh<br/>head+tail + $TMPDIR raw log"] --> COMP["Compact at 50%-60%<br/>anchored by CONTEXT_LEDGER.md"]
    GATE["stub-audit.py + pre-commit<br/>+ check-workspace.sh"] --> DONE["Zero-Slop Verified State"]
    LOC --> CACHE --> COMP --> GATE
```

## 4. Confidence Legend (Shared with `research-study/`)

| Tag | Meaning |
|---|---|
| **[A]** | Verified directly in local source code/tooling telemetry or established primary methodology |
| **[B]** | Supported by credible mechanism or multi-source alignment, with unverified magnitude locally |
| **[C]** | Vendor/blog claim, practitioner report, or unverified online citation — treat as hypothesis |
| **[X]** | Unverified citation, self-contradictory figure, or artifact defect — do not build on alone |

## 5. Provenance & Integrity

- Original uploaded PDFs were **not modified**.
- Verbatim text extracted with `pdftotext -layout` lives in [`_extract/full.txt`](_extract/full.txt).
- Source PDF rendering artifacts (`[span_24](start_span)`, `CONTEXT_[span_52]...LEDGER.md`, repeated `1.` numbering in the Deep Research Prompt) are preserved in `_extract/full.txt` and flagged in `02-evidence-audit.md`.

# 01 · Executive Brief

**Purpose:** concise synthesis of *Token Economy and Context Optimization in Autonomous Agentic Coding Workflows*, what was verified offline on this machine and workspace, and what was applied to the project root.

---

## 1. Core Thesis in Five Sentences

1. Optimizing for **tokens per single tool call** ("Local Metric Trap") often **increases** total tokens per completed task when missing stack traces, types, or architectural invariants force retry loops.
2. Cutting total tokens by 50%–90% without quality loss requires **deterministic systems architecture**, not terse prompt phrasing: ignore boundaries, AST symbol maps, lossless CLI pruning, static prompt-cache prefixes, lazy MCP loading, and isolated subagents.
3. Because transformer retrieval degrades in the middle of long contexts (the U-shaped RoPE attention curve), compaction should trigger around **50%–60%** effective utilization and preserve a structured **`CONTEXT_LEDGER.md`** plus observation masking.
4. Naive per-turn model switching and dynamic system-prompt prefixes **destroy prompt-cache hits**, turning a supposed cost cut into repeated 1.25×–2.0× cache-write penalties.
5. Token pressure tempts agents into **"slop debt"** (`TODO` stubs, omitted edge checks, weakened tests); preventing regression requires moving enforcement out of prompts into **zero-token local deterministic gates** (AST/stub hooks, syntax/type checks, automated test suites).

## 2. The Seven Pillars & How They Map Locally

| # | Pillar | Report Mechanism | Local Workspace / Tool Realization |
|---|---|---|---|
| 1 | **Local Metric Trap vs Total Task Tokens** | Lossless noise pruning vs destructive truncation | [`scripts/bounded-exec.sh`](../../scripts/bounded-exec.sh) preserves head+tail+full log in `$TMPDIR`; `.ignore`/`.agentignore` block zero-entropy bloat |
| 2 | **Prompt Caching Topology** | Static → Semi-static → History → Ephemeral; 5m vs 1h TTL break-even | [`AGENTS.md`](../../AGENTS.md) stays static `<200` lines; mutable state isolated to [`CONTEXT_LEDGER.md`](../../CONTEXT_LEDGER.md) |
| 3 | **Surgical Exploration & AST Indexing** | Tree-sitter symbol maps, Personalized PageRank, locate-before-reading | Verified in `temp_repos/aider`, `temp_repos/code-review-graph`, `graphify`, and `jcodemunch` 3-verb router |
| 4 | **Compaction & Anchored Summarization** | Compact at 50%–60%; Observation Masking + 6-invariant `CONTEXT_LEDGER.md` | [`CONTEXT_LEDGER.md`](../../CONTEXT_LEDGER.md) deployed at root with all 6 invariant sections enforced by [`scripts/stub-audit.py`](../../scripts/stub-audit.py) |
| 5 | **Token-Lean Tooling, MCP & QA** | Lazy tool loading; Semantic A11y tree via CDP vs raw DOM | Host harness lazy-loads `browser_mcp`/`jcodemunch`/`qmd`/`terminal_mcp` (`agy-fast` eager); verified 18 `browser_mcp` schemas locally |
| 6 | **Subagent Isolation & Multi-Model Routing** | Clean Orchestrator / Dirty Subagent; OmniRoute/9Router/FreeLLMAPI | Global `OmniRoute 3.8.54` (`localhost:20128`) verified on Termux; read-only `research` subagents isolate `temp_repos/` audits |
| 7 | **Quality Guardrails Against Slop Debt** | Pre-commit stub/AST audits, strict checks, deterministic completion gates | [`scripts/stub-audit.py`](../../scripts/stub-audit.py), [`.githooks/pre-commit`](../../.githooks/pre-commit), and [`scripts/check-workspace.sh`](../../scripts/check-workspace.sh) active |

## 3. Headline Numbers: Report Claims vs Local Reality

| Claim / Metric | Source Report Figure | Local Offline Audit | Grade |
|---|---|---|---|
| **RTK CLI token reduction** | "60% to 90% reduction in bash output tokens" | Local `rtk gain` across **1,432** commands: **39.6%** overall saved (`364.8K` → `221.2K`); noisy `ls`/`find`/`git commit` reach **91%–99%**, `rtk grep` averages **38.4%** | **[A]** local / **[C]** headline |
| **Raw `graph.json` risk in this repo** | AST graphs cut exploration tokens | Confirmed necessary: `dify` `graph.json` is **394 MB** and `agno` is **156 MB**; `.ignore` now shields them from `rg` | **[A]** local |
| **Prompt cache TTL & write penalty** | 5-min write `1.25×`, 1-hr write `2.0×`, read `0.10×` (or `0.025×`) | Matches sibling study `08-model-routing-cost.md` (Bito: `435k` vs `197k` cache rewrites wiped routing savings) | **[B]** mechanism / **[C]** pricing |
| **Browser MCP tool schema surface** | "17 highly detailed tools" (`browser_open_url`, `browser_eval_js`, etc.) | Inspected `~/.gemini/antigravity-cli/mcp/browser_mcp/`: **18** JSON tool schemas + `instructions.md`, lazy-loaded via `call_mcp_tool` | **[A]** local |
| **Open-weight model table** | `DeepSeek V4.1 Flash` (90.6% Terminal-Bench), `GLM-5.3-Flash`, `Nemotron 3.5` | `omniroute/README.md` confirms `nvidia/nvidia/nemotron-3.5-lightning-30b-a3b` live; remaining benchmark scores unverified offline | **[C]** / **[X]** |

## 4. What Was Applied in This Directory

1. **Search & Context Boundaries:** [`.gitignore`](../../.gitignore), [`.ignore`](../../.ignore), [`.agentignore`](../../.agentignore), and [`.graphifyignore`](../../.graphifyignore) exclude `temp_repos/`, `graphify-out/`, raw `graphify-results/**/graphify-out/`, `_extract/`, lockfiles, and binary media while keeping `mapping-results/`, `graphify-results/**/*.md`, and `research-study/` searchable.
2. **Portable Policy & Skill Layer:** [`AGENTS.md`](../../AGENTS.md) (<200 lines, static prefix), [`CLAUDE.md`](../../CLAUDE.md) (symlink), [`CONTEXT_LEDGER.md`](../../CONTEXT_LEDGER.md), and [`skills/token-economy/SKILL.md`](../../skills/token-economy/SKILL.md).
3. **Deterministic Guardrails & Wrappers:** [`scripts/bounded-exec.sh`](../../scripts/bounded-exec.sh), [`scripts/stub-audit.py`](../../scripts/stub-audit.py), [`scripts/check-workspace.sh`](../../scripts/check-workspace.sh), and [`.githooks/pre-commit`](../../.githooks/pre-commit) (installed to `.git/hooks/pre-commit`).
4. **Research Deliverables:** Full study, evidence audit, comparative matrix, reusable blueprints, failure catalog, and repo cross-references in this directory.

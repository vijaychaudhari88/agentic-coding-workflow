# 07 · Comparative Decision Matrix (Deliverable 1)

**Source deliverable:** Required Deliverable #1 (*Comparative Decision Matrix*) from the Deep Research Prompt, calibrated with offline checks against local tooling (`rtk`, `OmniRoute`, `graphify`, `jcodemunch`, `agy-fast`, `browser_mcp`) and this repository.

---

## 1. Technique Ranking Matrix

| Technique / Tool | Complexity | Reported Token Reduction | Cache Compatibility | Risk of Quality Regression | Local Verification / Workspace Status |
|---|---|---|---|---|---|
| **Ignore boundaries (`.ignore` / `.agentignore` / `.graphifyignore`)** | **Low** (10 min) | **80%–99%** scan reduction in monorepos/corpora | **High** (prevents context pollution) | **Very Low** (explicit file reads still work) | **Verified & active:** shields `temp_repos/`, raw `graph.json` (394 MB `dify`, 156 MB `agno`), `_extract/` |
| **Static prefix ordering (`AGENTS.md` <200L + fixed schemas)** | **Low** (30 min) | **75%–90%** prefix input cost via cache hits | **Critical Enabler** | **None** | **Verified & active:** `AGENTS.md` + `CLAUDE.md` static; mutable state moved to `CONTEXT_LEDGER.md` |
| **Locate-before-reading (`rg` + ranged `read_file`)** | **Low** (habit/rule) | **60%–85%** file-read tokens | **High** (small append-only reads) | **Low** (provided full enclosing symbol/block is read) | **Active:** enforced in `AGENTS.md` & `skills/token-economy/SKILL.md` |
| **CLI lossless noise pruning (`rtk` + `bounded-exec.sh`)** | **Low–Med** (binary + hook) | **60%–90%** claimed (**39.6%** measured mixed average locally) | **High** (shrinks ephemeral tail without touching prefix) | **Low** when failing closed + keeping `$TMPDIR` raw log | **Verified (`rtk 1.3.0`):** 1,432 cmds, 39.6% saved; `scripts/bounded-exec.sh` adds head+tail fallback |
| **Zero-token deterministic guardrails (`stub-audit.py` + `pre-commit`)** | **Low–Med** (1–2 h) | **100%** verification token cost saved on caught lint/stub errors | **Neutral / High** (runs outside LLM loop) | **Negative risk** (prevents slop debt) | **Verified & active:** 0.30s runtime on workspace; `.git/hooks/pre-commit` installed |
| **Clean Orchestrator / Dirty Subagent isolation** | **Medium** (harness support) | **50%–80%** orchestrator context saved | **Very High** (protects primary prefix from search noise) | **Low–Med** (requires structured `path:line` return contract) | **Active:** `research` subagents handle multi-repo audits |
| **Lazy MCP / dynamic tool gating (`jcodemunch` 3-verb, `call_mcp_tool`)** | **Medium** (gateway/client) | **70%–90%** startup tool-tax reduction | **High** if front-door schema stays static; **Breaks cache** if top-level schemas mutate mid-thread | **Low** (extra discovery turn for rare tools) | **Verified:** host defers 4 MCP servers (`browser_mcp` = 18 schemas) behind `call_mcp_tool` |
| **AST repo mapping (`aider` RepoMap, `code-review-graph`, `graphify`)** | **Medium** (Tree-sitter/graph) | **85%–95%** vs full-repo ingestion (1k–4k token map) | **Medium–High** (keep map stable or in semi-static layer) | **Low–Med** (elided function bodies must still be read before editing) | **Verified locally:** `graphify 0.9.125` + `temp_repos/aider` & `code-review-graph` |
| **Observation masking + `CONTEXT_LEDGER.md` (compact @ 50%–60%)** | **Medium** (harness + schema) | **40%–70%** long-session context savings | **Resets on compact**, then stabilizes | **Low** if ledger invariants enforced; **High** without ledger (ghost reverts) | **Active:** `CONTEXT_LEDGER.md` enforced by `stub-audit.py` |
| **Semantic A11y tree browser QA (vs raw DOM)** | **Medium** (CDP/Playwright MCP) | **90%–95%** vs raw HTML DOM (45k–200k tokens) | **High** | **Low** (misses purely visual layout bugs -> pair with targeted screenshots) | **Verified schema:** `browser_mcp` (`browser_read_page`, `browser_eval_js`, `browser_get_console_logs`) |
| **Phase-based multi-model routing (via `OmniRoute`)** | **Med–High** (gateway + evals) | **44%–93%** vendor-claimed (**-9% / -6.2 pts** if done per-turn!) | **Very High if per-thread**; **Catastrophic if per-turn** | **Medium–High** (cheap models fail/retry on hard bugs) | **Verified local gateway:** `OmniRoute 3.8.54` (`localhost:20128`) |
| **Output prose compression (`caveman` / recoverable hash)** | **Low–Med** (skill/tool) | **50%–75%** output tokens | **High** (tail only) | **Medium** (terse prose drops human-review rationale) | **Not installed:** apply only to machine-to-machine or draft loops |

## 2. Recommended Adoption Order

1. **Immediate (Zero Risk):** `.ignore`/`.agentignore`/`.gitignore`, static `<200`-line `AGENTS.md`, locate-before-reading, and deterministic pre-commit stub/syntax checks.
2. **Next (High Leverage):** `rtk` + `bounded-exec.sh` head+tail wrapper, `CONTEXT_LEDGER.md` + 50%–60% compaction, and Clean Orchestrator / Dirty Subagent delegation.
3. **Selective (Workload-Dependent):** AST/graph indexing (`graphify` / `jcodemunch` / `code-review-graph`) on large codebases, lazy MCP schemas, A11y browser QA, and **per-phase** (never per-turn) routing via `OmniRoute`.

# 03 · Repo Corpus, Mappings & AST Graphs

This document reconciles the **33 reference checkouts** on disk (`temp_repos/`), the **28 human-curated catalogs** (`mapping-results/`), and the **29 Graphify AST extractions** (`graphify-results/`), along with deep code-verification findings from inspecting actual implementations.

---

## 1. Three Views of the Reference Corpus

| Layer | Location | Exact Count on Disk | Coverage & Notes |
|---|---|---|---|
| **Raw Git Clones** | `temp_repos/` *(git-ignored)* | **33** repositories (`80,879` files · `1.91 GiB`) | Shallow clones (`--depth 1`) remaining from an original batch of 44 after pruning 7 `>350 MB` (`ToolJet`, `crewAI`, `pydantic-ai`, `orca`, `helicone`, `n8n`, `langflow`) and 2 user-removed (`prime-agent`, `open-interpreter`). |
| **Human Mapping Catalogs** | [`../mapping-results/`](../mapping-results/index/INDEX.md) | **28** repo summaries + `9` category `README.md`s + `3` index files (`40` files total · `0.14 MB`) | Covers 28 of the 33 local clones; omits **5** present clones (`AgentVerse`, `agno`, `awesome-ai-agents`, `awesome-ai-agents-2026`, `awesome-llm-apps`). Deep detail focuses on skill packs (`76–121` lines); framework/agent repos are often `22`-line summaries. |
| **Graphify AST Graphs** | [`../graphify-results/`](../graphify-results/index/INDEX.md) | **29** `graph.json` files (`9` in `small/`, `18` in `medium/`, `2` in `medium-repos/`) + **29** repo `README.md`s + **7** category `README.md`s + **3** project-level `.md`s (`41,602` files · `2.54 GiB`) | Headless `--code-only` AST extractions (`~800,000` nodes, `~2,300,000` edges, `~14,000` communities reported across index/project summaries). **Zero** per-repo `GRAPH_REPORT.md` files have been generated yet. |

---

## 2. Corpus Inventory by Functional Category

Grouped cleanly across the 7 taxonomy categories documented in [`../mapping-results/index/CATEGORY-SUMMARY.md`](../mapping-results/index/CATEGORY-SUMMARY.md) and [`../graphify-results/index/CATEGORIES.md`](../graphify-results/index/CATEGORIES.md), showing actual presence in `temp_repos/`, `mapping-results/by-repo/`, and `graphify-results/`:

### A · Skill Packs & Prompt Systems (5 clones — highest mapping detail)
| Repo | Cloned (`temp_repos/`) | Mapped (`mapping-results/`) | Graph (`graphify-results/` `graph.json`) | Key Graph / Design Highlights |
|---|---|---|---|---|
| `agent-skills` (addyosmani) | Yes | Yes (`107` lines) | `small/` (`0.36 MB`, `550` nodes, `41` communities) | Full lifecycle (`DEFINE→SHIP`), `5` personas, `7` checklists, recoverable `BLOCK_<8hex>` hook, diff-scoped `floor-guard.md` |
| `skills` (mattpocock) | Yes | Yes (`76` lines) | `small/` (`0.21 MB`, `409` nodes, `55` communities) | Composable primitives, `GLOSSARY.md` shared vocabulary, `/automate-me`, grilling sessions |
| `superpowers` (obra) | Yes | Yes (`106` lines) | `small/` (`0.52 MB`, `733` nodes, `76` communities) | TDD-first skill pack, `13` platform plugin manifests, `SessionStart` bootstrap hooks, `<20 KB` skill-size check |
| `elephant-goldfish-model` | Yes | Yes (`121` lines) | `small/` (`1.00 MB`, `1,348` nodes, `96` communities) | Elephant (full context) vs Goldfish (fresh context) design-review separation, `8` Windsurf workflows |
| `plugins` (`cursor/plugins`, `pstack`) | Yes | Yes (`106` lines) | `medium/` (`1.35 MB`, `1,286` nodes, `82` communities) | `40+` skills, `22` playbooks, formal verification (`/statechart`, TLA+, Lean 4) |

### B · AI Coding Workflows & Code Intelligence (6 clones; `orca`, `ToolJet`, `prime-agent` removed)
| Repo | Cloned | Mapped | Graph `graph.json` | Verified Role & Size |
|---|---|---|---|---|
| `claude-code` | Yes | Yes (`55` lines) | `medium/` (`7.82 MB`, `8,723` nodes, `444` communities) | Public mods/hooks/types repo (`1,920+` files in `mods/`); CLI binary itself is closed-source |
| `ruflo` | Yes | Yes (`22` lines) | `medium/` (`82.72 MB`, `79,654` nodes, `2,388` communities) | Multi-agent swarm orchestration & MCP plugin harness |
| `gstack` | Yes | Yes (`51` lines) | `medium/` (`38.56 MB`, `40,996` nodes, `1,041` communities) | Real executable guardrails (`226` `bin/` scripts): `gstack-verify-gate`, `careful/`, `browse/` ARIA snapshots, `gstack-ship-receipt` |
| `ponytail` | Yes | Yes (`38` lines) | `medium/` (`0.63 MB`, `976` nodes, `48` communities) | YAGNI-enforcing `SKILL.md` (`lite`/`full`/`ultra`), `2,000`-char export map hook, `shortcut:` debt ledger |
| `code-review-graph` | Yes | Yes (`22` lines) | `medium/` (`21.06 MB`, `20,138` nodes, `649` communities) | Tree-sitter SQLite dependency graph (`82` extensions), incremental `git diff` + SHA-256 index, `30` `@mcp.tool`s |
| `Claude-Code-Game-Studios` | Yes | Yes (`22` lines) | `medium/` (`0.74 MB`, `1,082` nodes, `152` communities) | Specialized game-dev studio agent/skill workflow (`49` agents, `75` workflow skills noted in Top-10 doc) |

### C · Autonomous Coding Agents (6 clones; `open-interpreter` removed)
| Repo | Cloned | Mapped | Graph `graph.json` | Verified Role & Size |
|---|---|---|---|---|
| `OpenHands` | Yes | Yes (`22` lines) | `medium/` (`23.20 MB`, `16,618` nodes, `391` communities) | Local checkout is `@openhands/agent-canvas` UI/Helm/Docker wrapper (`v1.49.0`); defines condenser config (`max_size: 240`, planning `100`/`keep_first: 6`) |
| `aider` | Yes | Yes (`22` lines) | `medium/` (`2.51 MB`, `2,906` nodes, `185` communities) | CLI pair programmer featuring Tree-sitter + `nx.MultiDiGraph()` Personalized PageRank `RepoMap` (`aider/repomap.py`) |
| `SWE-agent` | Yes | Yes (`22` lines) | `medium/` (`2.74 MB`, `3,439` nodes, `234` communities) | Issue-solving benchmark harness (`SWE-bench`) |
| `gpt-pilot` | Yes | Yes (`46` lines) | `small/` (`3.07 MB`, `3,423` nodes, `217` communities) | Code-based multi-role Python agents (`17` listed in repo overview, `23` Python agent modules cataloged in `agents/README.md`) |
| `browser-use` | Yes | Yes (`22` lines) | `small/` (`3.87 MB`, `4,233` nodes, `176` communities) | Browser-control agent runtime & DOM action loop |
| `gpt-researcher` | Yes | Yes (`22` lines) | `medium/` (`5.08 MB`, `5,707` nodes, `341` communities) | Multi-step autonomous web research and synthesis pipeline |

### D · Core Agent Frameworks, Visual Builders, Observability & Token Control (11 clones)
| Category | Repo | Cloned | Mapped | Graph `graph.json` | Notes |
|---|---|---|---|---|---|
| **Agent Frameworks** | `langchain` | Yes | Yes (`22`L) | `medium/` (`44.96 MB`, `37,949` nodes, `1,487` communities) | LangChain + LangGraph ecosystem |
| **Agent Frameworks** | `autogen` | Yes | Yes (`22`L) | `medium/` (`23.53 MB`, `17,054` nodes, `510` communities) | Microsoft Python + .NET actor/group-chat runtime |
| **Agent Frameworks** | `MetaGPT` | Yes | Yes (`22`L) | `medium/` (`9.56 MB`, `9,661` nodes, `481` communities) | Multi-persona SOP software simulation |
| **Agent Frameworks** | `agno` | Yes | **No** | `medium/` (`155.93 MB`, `119,209` nodes, `1,965` communities) | #2 largest AST graph on disk (`5,807` extracted files), yet absent from `mapping-results/by-repo/` |
| **Agent Frameworks** | `AgentVerse` | Yes | **No** | No (`graphify` unrun) | Multi-agent simulation repo present in `temp_repos/` only |
| **Agent Frameworks** | `babyagi` | Yes | Yes (`28`L) | `small/` (`0.38 MB`, `462` nodes, `28` communities) | Minimal task-queue loop |
| **Agent Frameworks** | `MemGPT` | Yes | Yes (`22`L) | `small/` (`0.01 MB`, `22` nodes, `4` communities) | Local clone is a 1-commit `letta-ai/letta` landing page (`9` docs); contains no runtime memory code |
| **LLM Control** | `guidance` | Yes | Yes (`22`L) | `medium/` (`2.61 MB`, `3,090` nodes, `188` communities) | `llguidance.LLInterpreter` token masking + `ff_tokens` fast-forward (local engines; skipped on remote OpenAI API) |
| **Visual Builders** | `dify` | Yes | Yes (`22`L) | **`medium-repos/`** (`393.87 MB`, `255,283` nodes, `3,820` communities) | **Largest graph overall** (`17,530` files extracted); JSON stored under `medium-repos/` rather than `medium/` |
| **Visual Builders** | `Flowise` | Yes | Yes (`22`L) | `medium/` (`17.07 MB`, `12,864` nodes, `570` communities) | Visual node/flow LLM builder |
| **Observability** | `langfuse` | Yes | Yes (`22`L) | **`medium-repos/`** (`84.68 MB`, `64,439` nodes, `1,629` communities) | LLM trace/eval/prompt platform; JSON also placed under `medium-repos/` |
| **Observability** | `agentops` | Yes | Yes (`22`L) | `medium/` (`11.78 MB`, `11,831` nodes, `500` communities) | Agent trace/session analytics |

### E · Curated Lists & Awesome Collections (5 clones)
| Repo | Cloned | Mapped | Graph `graph.json` | Notes |
|---|---|---|---|---|
| `500-AI-Agents-Projects` | Yes | Yes (`22`L) | `small/` (`0.43 MB`, `708` nodes, `44` communities) | Catalog + web frontend |
| `awesome-ai-agents` | Yes | **No** | No (empty cache dir; markdown only) | Curated agent catalog |
| `awesome-ai-agents-2026` | Yes | **No** | No (empty cache dir; markdown only) | 2026 curated agent list |
| `awesome-llm-apps` | Yes | **No** | No (`graphify` unrun) | Tutorial LLM applications |

*(Total across Sections A–E: `5 + 6 + 6 + 12 + 4 = 33` repository clones in `temp_repos/`.)*

---

## 3. Deep Code Audits vs Surface Mappings

Direct source audits documented in [`../research-study/token-economy-optimization/10-cross-reference-local-repos.md`](../research-study/token-economy-optimization/10-cross-reference-local-repos.md) uncovered sharp differences between surface `mapping-results/by-repo/` summaries and actual code inside `temp_repos/`:

1. **`aider` (`aider/repomap.py`):** True mechanism uses `tree_sitter` via `grep_ast`, `nx.MultiDiGraph()`, `nx.pagerank` (`personalization = 100 / len(fnames)`), binary search (`ok_err = 0.15`), `clamp(max_input/8, 1024, 4096)` budget, `⋮` elision via `TreeContext`, and `--cache-prompts` switching `--map-refresh` to `"files"` (`main.py:954`). CLI flag `--map-multiplier-no-files=2` (`args.py:263`) overrides class default `8` (`repomap.py:56`).
2. **`code-review-graph`:** Headline `~63x` saving compares against reading the whole repository; `agent_baseline.py` against `grep + top-3 files` drops median reduction to **`6.65x`** (and **`<1x`** on small single-file commits). Exposing all `30` `@mcp.tool` definitions costs **`~8k tokens/turn`** unless filtered (`main.py:1576–1578`).
3. **`gstack`:** Mapping claims `CLI Tools (0)`, missing `226` executable scripts in `bin/`, opt-in `Stop` hook `bin/gstack-verify-gate` (`MAX_REENTRY_BLOCKS=3`), `careful/` destructive-command `PreToolUse` guards, `browse/src/snapshot.ts` `ariaSnapshot()`, and `bin/gstack-ship-receipt` proof checks.
4. **`superpowers`:** Ships `SessionStart` bootstrap hooks (`hooks/session-start`) and `skills/` size checks (`<20,000` bytes), **not** `PreToolUse`/`Stop` enforcement hooks (`94% PR rejection` refers to repo maintainers rejecting contributor slop PRs).
5. **`ponytail`:** Not a generic "Code Review" CLI (`mapping-results/` label); an engineer-ergonomic YAGNI plugin that explicitly rejects "fewest tokens" golf, filters `SKILL.md` by `lite`/`full`/`ultra`, injects a `2,000`-char export map, and tracks `shortcut:` debt.
6. **`MemGPT` & `OpenHands`:** `temp_repos/MemGPT` has zero memory/compaction runtime code (only 9 Letta landing docs), while `temp_repos/OpenHands` contains the Node/React `@openhands/agent-canvas` wrapper and condenser config types (`max_size: 240`), pulling Python `openhands-agent-server` externally.

---

## 4. Cross-Repo Architectural Synthesis (From `graphify-results/project-level/`)

Across the corpus, [`../graphify-results/project-level/PROJECT-GRAPH.md`](../graphify-results/project-level/PROJECT-GRAPH.md) and [`../graphify-results/project-level/CROSS-REPO-ANALYSIS.md`](../graphify-results/project-level/CROSS-REPO-ANALYSIS.md) identify five recurring structural hubs ("God Nodes"):
1. **Skill/Lifecycle Routers** (`superpowers`, `agent-skills`, `skills`, `pstack`, `claude-code`) — enforce procedure dispatch, progressive disclosure, and platform manifests (`superpowers` spans `13` client formats).
2. **Actor / Graph / Role Orchestrators** (`langchain`/`langgraph`, `autogen`, `MetaGPT`, `agno`, `ruflo`, `babyagi`) — manage state transitions, message buses, and multi-agent handoffs.
3. **File Editors & Terminal/Sandbox Loops** (`aider`, `claude-code`, `OpenHands`, `SWE-agent`, `gpt-pilot`) — bind LLM decisions to deterministic filesystem diffs, git commits, and test runners.
4. **AST / Dependency Intelligence Engines** (`code-review-graph`, `aider`, `graphify`) — construct structural maps (`CALLS`, `IMPORTS_FROM`, PageRank) to prevent whole-repo context flooding.
5. **Trace & Verification Gates** (`langfuse`, `agentops`, `gstack`, `elephant-goldfish-model`) — separate creation from inspection (fresh-context reviewers, trace spans, deterministic verification hooks).

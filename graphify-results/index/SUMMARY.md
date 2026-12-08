# Project Summary — Graphify Analysis

**Working Directory:** `/data/user/0/ai.antigem/files/home/projects/agentic coding workflow`  
**Analysis Date:** 2026-12-08  
**Total Repos Cloned:** 44  
**Total Repos Removed (>350 MB):** 7  
**Total Repos Successfully Extracted:** 28  
**Total Repos Pending Extraction:** 0  
**Empty Graphs (no code):** 2

---

## 📈 Graph Statistics by Repository

### Small Repos (Completed)

| Repo | Nodes | Edges | Communities | Graph Density* |
|------|-------|-------|-------------|----------------|
| MemGPT | 22 | 20 | 4 | 0.087 |
| babyagi | 462 | 878 | 28 | 0.008 |
| skills (mattpocock) | 409 | 385 | 55 | 0.005 |
| superpowers (obra) | 733 | 1130 | 76 | 0.004 |
| agent-skills (addyosmani) | 550 | 817 | 41 | 0.005 |
| gpt-pilot | 3423 | 7530 | 217 | 0.001 |
| 500-AI-Agents-Projects | 708 | 1017 | 44 | 0.002 |
| browser-use | 4233 | 9631 | 176 | 0.001 |
| elephant-goldfish-model | 1348 | 2045 | 96 | 0.001 |

*Graph Density = edges / (nodes × (nodes - 1) / 2)

### Medium Repos (Completed)

| Repo | Nodes | Edges | Communities | Graph Density |
|------|-------|-------|-------------|---------------|
| claude-code | 8723 | 16322 | 444 | 0.0004 |
| Claude-Code-Game-Studios | 1082 | 1525 | 152 | 0.003 |
| code-review-graph | 20138 | 51292 | 649 | 0.0003 |
| gpt-researcher | 5707 | 12111 | 341 | 0.0007 |
| guidance | 3090 | 6579 | 188 | 0.001 |
| ponytail | 976 | 1725 | 48 | 0.004 |
| plugins (pstack) | 1286 | 3091 | 82 | 0.004 |
| agentops | 11831 | 25807 | 500 | 0.0004 |
| gstack | 40996 | 107989 | 1041 | 0.0001 |
| aider | 2906 | 6701 | 185 | 0.002 |
| Flowise | 12864 | 38859 | 570 | 0.0005 |
| MetaGPT | 9661 | 24304 | 481 | 0.001 |
| OpenHands | 16618 | 57250 | 391 | 0.0004 |
| SWE-agent | 3439 | 6311 | 234 | 0.001 |
| langchain | 37949 | 88585 | 1487 | 0.0001 |
| autogen | 17054 | 42427 | 510 | 0.0003 |
| agno | 119209 | 349719 | 1965 | 0.00005 |
| ruflo | 79654 | 179743 | 2388 | 0.00006 |
| langfuse | 64439 | 185515 | 1629 | 0.00009 |
| dify | 255283 | 867550 | 3820 | 0.00003 |

---

## 🏆 Graph Superlatives

| Metric | Winner | Value |
|--------|--------|-------|
| Most Nodes | **dify** | **255,283** |
| Most Edges | **dify** | **867,550** |
| Most Communities | **dify** | **3,820** |
| Highest Density | ponytail | 0.004 |
| Fewest Communities | MemGPT | 4 |
| Smallest Graph | MemGPT | 22 nodes |

---

## 🔑 Key Architectural Patterns Observed

### 1. Skill-Based Architecture (agent-skills, skills, superpowers, elephant-goldfish-model)
- Skills as modular, reusable units
- Slash-command routing
- Subagent delegation for task isolation
- Context management across skill invocations

### 2. Multi-Agent Orchestration (autogen, langchain, MetaGPT, babyagi)
- Agent-to-agent communication patterns
- Role-based agent specialization
- Shared memory and state management
- Handoff protocols between agents

### 3. Visual/Flow-Based (Flowise, code-review-graph)
- Node-based visual programming
- Graph-based code review and analysis
- DAG-based workflow execution

### 4. Autonomous Coding (OpenHands, aider, SWE-agent, gpt-pilot)
- Terminal and file system access
- PR creation and code submission
- Bug fixing and feature implementation loops
- Test-driven development integration

### 5. Observability (agentops)
- Distributed tracing for LLM calls
- Span-based agent tracking
- Production monitoring dashboards

---

## 📂 Output Directory Structure

```
graphify-results/
├── index/
│   ├── INDEX.md          # Master index with navigation
│   ├── CATEGORIES.md     # Category groupings
│   └── SUMMARY.md        # This file — project overview
├── small-repos/
│   ├── MemGPT/
│   │   ├── GRAPH_REPORT.md
│   │   └── graphify-out/
│   ├── babyagi/
│   ├── skills/
│   ├── superpowers/
│   ├── agent-skills/
│   ├── gpt-pilot/
│   ├── 500-AI-Agents-Projects/
│   ├── browser-use/
│   ├── elephant-goldfish-model/
│   └── (empty: awesome-ai-agents, awesome-ai-agents-2026)
├── medium-repos/
│   ├── claude-code/
│   ├── Claude-Code-Game-Studios/
│   ├── code-review-graph/
│   ├── gpt-researcher/
│   ├── guidance/
│   ├── ponytail/
│   ├── plugins/          # pstack
│   ├── agentops/
│   ├── gstack/
│   ├── aider/
│   ├── Flowise/
│   ├── MetaGPT/
│   ├── OpenHands/
│   ├── SWE-agent/
│   ├── langchain/
│   ├── autogen/
│   ├── agno/             # ✅ Complete
│   ├── ruflo/            # ✅ Complete
│   ├── langfuse/         # ✅ Complete
│   └── dify/             # ✅ Complete
├── categories/
│   ├── agent-frameworks/
│   ├── skill-packs/
│   ├── observability/
│   ├── visual-builders/
│   ├── autonomous-coding/
│   └── curated-lists/
└── project-level/
    ├── PROJECT-GRAPH.md
    ├── GOD-NODES.md
    └── CROSS-REPO-ANALYSIS.md
```

---

## 🚀 Next Steps

1. **Run `graphify cluster-only`** on each completed repo to generate GRAPH_REPORT.md and name communities
2. **Run `graphify god-nodes`** on each repo to find architectural hubs
3. **Run `graphify cycles`** to detect circular dependencies
4. **Merge graphs** with `graphify merge-graphs` for cross-repo analysis
5. **Export reports** with `graphify export html`, `graphify export obsidian`, etc.

---

*Generated by graphify extract + manual analysis.*
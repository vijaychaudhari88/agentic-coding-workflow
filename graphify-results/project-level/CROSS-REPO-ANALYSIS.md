# Cross-Repo Analysis

**Project:** AI Agentic Coding Workflow  
**Analysis Date:** 2026-12-08  
**Total Repos Extracted:** 28  
**Total Repos Pending:** 0  
**Total Repos Removed by User:** 2 (prime-agent, open-interpreter)

---

## 📊 Collection-Wide Statistics

| Metric | Value |
|--------|-------|
| Total repos cloned | 44 |
| Repos removed (>350 MB) | 7 |
| Repos successfully extracted | 28 |
| Repos pending extraction | 0 |
| Empty graphs (markdown only) | 2 |
| Total nodes extracted | ~800,000 |
| Total edges extracted | ~2,300,000 |
| Total communities | ~14,000 |

---

## 🏆 Cross-Repo Superlatives

| Category | Winner | Value |
|----------|--------|-------|
| **Largest Graph (Nodes)** | dify | 255,283 |
| **Largest Graph (Edges)** | dify | 867,550 |
| **Most Communities** | ruflo | 2,388 |
| **Highest Graph Density** | ponytail | 0.004 |
| **Smallest Graph** | MemGPT | 22 nodes |
| **Fewest Communities** | MemGPT | 4 |

---

## 🏗️ Architectural Patterns Across Collection

### Pattern 1: Skill-Based Architecture
**Repos:** agent-skills, skills, superpowers, elephant-goldfish-model, plugins/pstack  
**Common Elements:**
- Modular skill definitions with clear interfaces
- Router/dispatcher for skill invocation
- Subagent delegation for task isolation
- Context management between skill calls

**Key Difference:** Enforcement level ranges from mandatory auto-trigger (superpowers) to fully optional composable primitives (mattpocock/skills).

### Pattern 2: Multi-Agent Orchestration
**Repos:** autogen, langchain, MetaGPT, babyagi, agno  
**Common Elements:**
- Agent-to-agent message passing
- Role-based agent specialization
- Shared memory/state management
- Handoff protocols between agents

**Key Difference:** Range from simple task loops (babyagi) to complex simulated companies (MetaGPT) to production frameworks (langchain, agno).

### Pattern 3: Autonomous Coding
**Repos:** OpenHands, aider, SWE-agent, gpt-pilot, gpt-researcher, browser-use  
**Common Elements:**
- Terminal and file system access
- Bug fixing and feature implementation loops
- PR creation and code submission
- Browser or web interaction capabilities

**Key Difference:** Range from CLI pair programmers (aider) to autonomous Devin alternatives (OpenHands) to browser agents (browser-use).

### Pattern 4: Observability
**Repos:** agentops, langfuse  
**Common Elements:**
- Distributed tracing for LLM calls
- Span-based agent tracking
- Production monitoring dashboards
- Token usage and cost monitoring

**Key Difference:** agentops focuses on agent-specific monitoring; langfuse is broader LLM engineering observability.

### Pattern 5: Visual/Flow-Based
**Repos:** Flowise, code-review-graph  
**Common Elements:**
- Node-based visual programming
- Graph-based analysis
- DAG-based workflow execution

**Key Difference:** Flowise is for building AI apps visually; code-review-graph is for analyzing code dependencies.

---

## 🔗 Cross-Repo Dependency Patterns

### Most Common Node Types
1. **Agent classes** — present in nearly every repo
2. **LLM interface/abstraction** — universal across LLM-powered tools
3. **File editors/writers** — common in autonomous coding agents
4. **Tool executors** — universal across agent frameworks
5. **Router/dispatchers** — common in skill systems and orchestrators

### Most Common Edge Types
1. **Call/Invoke** — agent calls tool or LLM
2. **Import/Require** — code module dependencies
3. **Message passing** — agent-to-agent communication
4. **State transition** — workflow state changes
5. **Skill delegation** — router delegates to skill

---

## 🎯 Recommendations by Use Case

| Use Case | Top Recommendation | Why |
|----------|-------------------|-----|
| **Team enforcing production workflows** | agent-skills (addyosmani) | 26 skills, lifecycle phases, team-centric enforcement |
| **Solo engineer wanting flexibility** | skills (mattpocock) | Composable primitives, `/automate-me`, engineer-centric |
| **Formal verification + rigor** | pstack (cursor/plugins) | TLA+, Lean 4, 24 principles, 22 playbooks |
| **TDD-first autonomous development** | superpowers (obra) | Mandatory auto-trigger, subagent-driven, 94% PR rejection |
| **Design-review separation** | elephant-goldfish-model | Fresh-context Goldfish reviewers, unbiased review |
| **Swarm-based parallel agents** | ruflo | 2,388 communities, parallel subagent execution |
| **Production observability** | langfuse or agentops | Tracing, monitoring, evaluation dashboards |
| **Visual AI app building** | Flowise | Drag-and-drop UI, node-based flows |
| **Autonomous coding agent** | OpenHands or SWE-agent | Open-source Devin alternative, SWE-bench proven |
| **LLM framework** | langchain | Most popular, 1,487 communities, massive ecosystem |

---

## 📂 File Locations

All graph outputs are in:
```
/data/user/0/ai.antigem/files/home/projects/agentic coding workflow/graphify-results/
```

Each repo directory contains:
- `README.md` — Detailed analysis
- `graphify-out/graph.json` — Raw extraction graph (JSON)
- `graphify-out/.graphify_analysis.json` — Analysis metadata

---

## 🚀 Remaining Work

1. **Run `graphify cluster-only`** on each completed repo for community naming
2. **Run `graphify god-nodes`** for architectural hub identification
3. **Run `graphify cycles`** for circular dependency detection
4. **Merge graphs** with `graphify merge-graphs` for cross-repo analysis
5. **Export visualizations** with `graphify export html` / `graphify export obsidian`

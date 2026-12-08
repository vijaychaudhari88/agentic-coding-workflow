# Project-Level Graph Analysis

**Project:** AI Agentic Coding Workflow  
**Working Directory:** `/data/user/0/ai.antigem/files/home/projects/agentic coding workflow`  
**Analysis Date:** 2026-12-08  
**Total Repos Analyzed:** 28 (2 empty, 14 removed)

---

## 📊 Project Overview

This project cloned 44 agentic AI repositories from GitHub, removed 7 that exceeded 350 MB, removed 2 more by user request, and ran graphify AST extraction on the remaining 35 repos. Of those, 28 produced graphs, 2 were empty (markdown-only).

---

## 📈 Aggregate Statistics

| Metric | Value |
|--------|-------|
| Repos cloned | 44 |
| Repos removed (>350 MB) | 7 |
| Repos removed by user | 2 |
| Repos successfully extracted | 28 |
| Repos pending extraction | 0 |
| Empty graphs (no code) | 2 |
| Total nodes extracted | ~800,000 |
| Total edges extracted | ~2,300,000 |
| Total communities | ~14,000 |

### Top 10 Repos by Node Count

| Rank | Repo | Nodes | Edges | Communities |
|------|------|-------|-------|-------------|
| 1 | gstack | 40,996 | 107,989 | 1,041 |
| 2 | langchain | 37,949 | 88,585 | 1,487 |
| 3 | code-review-graph | 20,138 | 51,292 | 649 |
| 4 | autogen | 17,054 | 42,427 | 510 |
| 5 | OpenHands | 16,618 | 57,250 | 391 |
| 6 | Flowise | 12,864 | 38,859 | 570 |
| 7 | agentops | 11,831 | 25,807 | 500 |
| 8 | claude-code | 8,723 | 16,322 | 444 |
| 9 | MetaGPT | 9,661 | 24,304 | 481 |
| 10 | gpt-researcher | 5,707 | 12,111 | 341 |

---

## 🏗️ Architectural Patterns Across All Repos

### Pattern 1: Skill-Based Architecture
**Repos:** agent-skills, skills, superpowers, elephant-goldfish-model, plugins/pstack  
**Characteristics:**
- Skills as modular, reusable units
- Slash-command or router-based dispatch
- Subagent delegation for task isolation
- Context management across invocations

### Pattern 2: Multi-Agent Orchestration
**Repos:** autogen, langchain, MetaGPT, babyagi, AgentVerse  
**Characteristics:**
- Agent-to-agent communication
- Role-based specialization
- Shared memory and state management
- Handoff protocols

### Pattern 3: Autonomous Coding
**Repos:** OpenHands, aider, SWE-agent, gpt-pilot, gpt-researcher, browser-use  
**Characteristics:**
- Terminal and file system access
- Bug fixing and feature implementation loops
- PR creation and code submission
- Test-driven development integration

### Pattern 4: Observability
**Repos:** agentops, langfuse  
**Characteristics:**
- Distributed tracing for LLM calls
- Span-based agent tracking
- Production monitoring dashboards

### Pattern 5: Visual/Flow-Based
**Repos:** Flowise, dify, code-review-graph  
**Characteristics:**
- Node-based visual programming
- Graph-based analysis
- DAG-based workflow execution

---

## 🔑 Key Differentiators by Repository

| Repo | Unique Feature |
|------|---------------|
| **elephant-goldfish-model** | Only design-review separation with fresh-context Goldfish reviewers |
| **agent-skills** | Only 5 specialist personas + 7 reference checklists + anti-rationalization tables |
| **skills (mattpocock)** | Only GLOSSARY.md shared language + `/grilling` primitive + `/automate-me` |
| **pstack** | Only formal verification (TLA+/Lean 4) + 24 principles indexed + runtime forensics |
| **superpowers** | Only mandatory auto-trigger bootstrap + subagent-driven-dev + 94% PR rejection |
| **langchain** | Most popular LLM framework — 1,487 communities |
| **gstack** | Largest graph — 40,996 nodes, 107,989 edges |
| **agentops** | Only ClickHouse/Supabase-based agent monitoring |
| **browser-use** | Only browser-controlling agent |
| **code-review-graph** | Only graph-based code review with dependency mapping |

---

## 📁 Output File Structure

```
graphify-results/
├── index/
│   ├── INDEX.md        # Master index with navigation links
│   ├── CATEGORIES.md   # Category groupings
│   └── SUMMARY.md      # Project overview and statistics
├── small-repos/        # Repos under 5 MB (9 extracted, 2 empty)
├── medium-repos/       # Repos 5-70 MB (24 extracted, 0 pending)
├── categories/         # 7 category directories with READMEs
└── project-level/      # Cross-repo analysis (this directory)
```

---

## 🚀 Recommended Next Steps

1. **Run `graphify cluster-only`** on each completed repo to generate GRAPH_REPORT.md
2. **Run `graphify god-nodes`** on each repo to find architectural hubs
3. **Run `graphify cycles`** to detect circular dependencies
4. **Merge graphs** with `graphify merge-graphs` for cross-repo analysis
5. **Export visualizations** with `graphify export html`, `graphify export obsidian`

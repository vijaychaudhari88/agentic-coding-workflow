# Graphify Analysis Index — AI Agentic Coding Workflow Project

**Project Root:** `/data/user/0/ai.antigem/files/home/projects/agentic coding workflow`  
**Analysis Date:** 2026-12-08  
**Tool:** Graphify (headless AST extraction)  
**Extraction Mode:** `--code-only` (AST-based symbol extraction, no LLM semantic inference)

---

## 📊 Executive Summary

| Metric | Value |
|--------|-------|
| Total repos originally cloned | 44 |
| Repos removed (>350 MB) | 7 (ToolJet, crewAI, pydantic-ai, orca, helicone, n8n, langflow) |
| Repos removed by user | 2 (prime-agent, open-interpreter) |
| Repos successfully extracted | 28 |
| Repos pending extraction | 0 |
| Repos with no code (empty graphs) | 2 (awesome-ai-agents, awesome-ai-agents-2026) |

---

## 📁 Directory Structure

```
graphify-results/
├── index/                          # This directory — master index and cross-references
│   ├── INDEX.md                    # Master index (this file)
│   ├── CATEGORIES.md               # Category groupings of all repos
│   └── SUMMARY.md                  # Overall project summary
├── small-repos/                    # Repos under 5 MB
│   ├── MemGPT/
│   ├── babyagi/
│   ├── skills/                     # mattpocock/skills
│   ├── superpowers/                # obra/superpowers
│   ├── agent-skills/               # addyosmani/agent-skills
│   ├── gpt-pilot/
│   ├── 500-AI-Agents-Projects/
│   ├── browser-use/
│   ├── elephant-goldfish-model/
│   └── (empty: awesome-ai-agents, awesome-ai-agents-2026)
├── medium-repos/                   # Repos 5 MB – 70 MB
│   ├── claude-code/
│   ├── Claude-Code-Game-Studios/
│   ├── code-review-graph/
│   ├── gpt-researcher/
│   ├── guidance/
│   ├── ponytail/
│   ├── plugins/                    # cursor/plugins (pstack)
│   ├── agentops/
│   ├── gstack/
│   ├── aider/
│   ├── Flowise/
│   ├── MetaGPT/
│   ├── OpenHands/
│   ├── SWE-agent/
│   ├── langchain/
│   ├── autogen/
│   └── dify/
├── categories/                     # Groupings by functional category
│   ├── agent-frameworks/
│   ├── skill-packs/
│   ├── observability/
│   ├── visual-builders/
│   ├── autonomous-coding/
│   └── curated-lists/
└── project-level/                  # Whole-project analysis
    ├── PROJECT-GRAPH.md
    ├── GOD-NODES.md
    └── CROSS-REPO-ANALYSIS.md
```

---

## 📋 Repository Listings by Size

### Small Repos (< 5 MB)

| Repository | Original Size | Nodes | Edges | Communities | Status |
|------------|--------------|-------|-------|-------------|--------|
| MemGPT | 302K | 22 | 20 | 4 | ✅ Complete |
| babyagi | 1.8M | 462 | 878 | 28 | ✅ Complete |
| skills (mattpocock) | 2.3M | 409 | 385 | 55 | ✅ Complete |
| superpowers (obra) | 3.2M | 733 | 1130 | 76 | ✅ Complete |
| agent-skills (addyosmani) | 3.5M | 550 | 817 | 41 | ✅ Complete |
| gpt-pilot | 3.8M | 3423 | 7530 | 217 | ✅ Complete |
| 500-AI-Agents-Projects | 3.9M | 708 | 1017 | 44 | ✅ Complete |
| browser-use | 4.9M | 4233 | 9631 | 176 | ✅ Complete |
| elephant-goldfish-model | 6.6M | 1348 | 2045 | 96 | ✅ Complete |
| awesome-ai-agents | 6.9M | 0 | 0 | 0 | ⚠️ Empty (no code) |
| awesome-ai-agents-2026 | 271K | 0 | 0 | 0 | ⚠️ Empty (no code) |

### Medium Repos (5–70 MB)

| Repository | Original Size | Nodes | Edges | Communities | Status |
|------------|--------------|-------|-------|-------------|--------|
| claude-code | 46M | 8723 | 16322 | 444 | ✅ Complete |
| Claude-Code-Game-Studios | 13M | 1082 | 1525 | 152 | ✅ Complete |
| code-review-graph | 25M | 20138 | 51292 | 649 | ✅ Complete |
| gpt-researcher | 43M | 5707 | 12111 | 341 | ✅ Complete |
| guidance | 48M | 3090 | 6579 | 188 | ✅ Complete |
| ponytail | 24M | 976 | 1725 | 48 | ✅ Complete |
| plugins (pstack) | 13M | 1286 | 3091 | 82 | ✅ Complete |
| agentops | 309M | 11831 | 25807 | 500 | ✅ Complete |
| gstack | 143M | 40996 | 107989 | 1041 | ✅ Complete |
| aider | 141M | 2906 | 6701 | 185 | ✅ Complete |
| Flowise | 394M | 12864 | 38859 | 570 | ✅ Complete |
| MetaGPT | 62M | 9661 | 24304 | 481 | ✅ Complete |
| OpenHands | 58M | 16618 | 57250 | 391 | ✅ Complete |
| SWE-agent | 66M | 3439 | 6311 | 234 | ✅ Complete |
| langchain | 72M | 37949 | 88585 | 1487 | ✅ Complete |
| autogen | 76M | 17054 | 42427 | 510 | ✅ Complete |
| langfuse | 120M | 64439 | 185515 | 1629 | ✅ Complete |
| dify | 277M | 255283 | 867550 | 3820 | ✅ Complete |
| ruflo | 267M | 79654 | 179743 | 2388 | ✅ Complete |
| agno | 111M | 119209 | 349719 | 1965 | ✅ Complete |

---

## 🏷️ Category Groupings

### Agent Frameworks
- autogen, crewAI, langchain, MetaGPT, agno, pydantic-ai, AgentVerse, camel-ai, langroid, babyagi

### Skill Packs / Prompt Systems
- agent-skills (addyosmani), skills (mattpocock), superpowers (obra), elephant-goldfish-model, plugins/pstack

### Visual / No-Code Builders
- dify, langflow, Flowise, n8n

### Autonomous Coding Agents
- OpenHands, aider, SWE-agent, gpt-pilot, browser-use, gpt-researcher

### Observability / Monitoring
- langfuse, helicone, agentops

### Curated Lists / Awesome Collections
- awesome-ai-agents, awesome-ai-agents-2026, 500-AI-Agents-Projects, awesome-llm-apps, awesome-sdks

### AI Coding Workflow (Top 10)
- claude-code, ruflo, gstack, ponytail, Claude-Code-Game-Studios, ToolJet, code-review-graph

---

## 🔗 Navigation Links

Each repository directory contains:
- `GRAPH_REPORT.md` — Clustered graph report (generated by `graphify cluster-only`)
- `graphify-out/graph.json` — Raw extraction graph (JSON)
- `graphify-out/.graphify_analysis.json` — Analysis metadata

### Quick Access to Completed Reports

[Small Repos →](./small-repos/README.md) | [Medium Repos →](./medium-repos/README.md) | [Categories →](./CATEGORIES.md)

---

## 📝 Extraction Notes

- **Mode:** `--code-only` — Only code files are AST-extracted; docs, images, and binary files are skipped
- **Deduplication:** Graphify deduplicates exact and fuzzy-matched nodes
- **Missing extractors:** Some file types (Terraform .tf, SQL, Solidity .sol, R, OCaml, Common Lisp) lack tree-sitter parsers and contribute no graph nodes
- **Pending repos:** 0 (all extractions complete)

---

*Generated by graphify extract — see each repo directory for full details.*
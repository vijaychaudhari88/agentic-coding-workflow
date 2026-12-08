# Master Index — Complete Repository Mapping

**Project:** AI Agentic Coding Workflow  
**Working Directory:** `/data/user/0/ai.antigem/files/home/projects/agentic coding workflow`  
**Analysis Date:** 2026-12-08  
**Total Repos Analyzed:** 28 (after removing 7 repos >350MB and 2 repos by user request)

---

## 📁 Directory Structure

```
mapping-results/
├── index/                          # Master index and cross-references
│   ├── INDEX.md                    # Master index (this file)
│   ├── REPO-INDEX.md               # Per-repo summary index
│   └── CATEGORY-SUMMARY.md         # Cross-repo category summary
├── documents/                      # All documentation files across repos
│   ├── README.md                   # Category overview
│   ├── by-repo/                    # Documents grouped by repository
│   └── by-type/                    # Documents grouped by type (README, AGENTS, SKILL, etc.)
├── cli-tools/                      # CLI tools and executables
│   ├── README.md                   # Category overview
│   ├── by-repo/
│   └── by-type/
├── cli-scripts/                    # CLI scripts (shell, Python, etc.)
│   ├── README.md                   # Category overview
│   ├── by-repo/
│   └── by-type/
├── config-files/                   # Configuration files (JSON, YAML, TOML, etc.)
│   ├── README.md                   # Category overview
│   ├── by-repo/
│   └── by-type/
├── agents/                         # Agent definitions and configurations
│   ├── README.md                   # Category overview
│   ├── by-repo/
│   └── by-type/
├── sub-agents/                     # Sub-agent definitions
│   ├── README.md                   # Category overview
│   ├── by-repo/
│   └── by-type/
├── mcp-tools/                      # MCP (Model Context Protocol) tools
│   ├── README.md                   # Category overview
│   ├── by-repo/
│   └── by-type/
├── skills/                         # Skill definitions (SKILL.md, etc.)
│   ├── README.md                   # Category overview
│   ├── by-repo/
│   └── by-type/
├── workflows/                      # Workflow definitions and automations
│   ├── README.md                   # Category overview
│   ├── by-repo/
│   └── by-type/
└── by-repo/                        # Complete per-repo breakdowns
    ├── elephant-goldfish-model/
    ├── agent-skills/
    ├── skills/                     # mattpocock/skills
    ├── superpowers/                # obra/superpowers
    ├── gpt-pilot/
    ├── claude-code/
    ├── plugins/                    # cursor/plugins (pstack)
    ├── gstack/
    ├── langchain/
    ├── autogen/
    ├── MetaGPT/
    ├── OpenHands/
    ├── SWE-agent/
    ├── aider/
    ├── Flowise/
    ├── langfuse/
    ├── agentops/
    ├── dify/
    ├── ruflo/
    ├── gpt-researcher/
    ├── guidance/
    ├── ponytail/
    ├── code-review-graph/
    ├── Claude-Code-Game-Studios/
    ├── babyagi/
    ├── 500-AI-Agents-Projects/
    ├── browser-use/
    ├── MemGPT/
    └── awesome-* (curated lists)
```

---

## 📊 Repo Summary

| Repository | Size | Primary Category | Key Item Types |
|------------|------|-----------------|----------------|
| elephant-goldfish-model | 6.6M | Skill Pack | Agents, Skills, Workflows, CLI Scripts, Config |
| agent-skills (addyosmani) | 3.5M | Skill Pack | Agents, Commands, Skills, Docs, Evals |
| skills (mattpocock) | 2.3M | Skill Pack | Skills, Docs, ADRs, Glossary |
| superpowers (obra) | 3.2M | Skill Pack | Skills, Hooks, Scripts, Plugins, Evals |
| gpt-pilot | 3.8M | Autonomous Coding | Agents, CLI, Config, Scripts |
| claude-code | 46M | AI Coding Workflow | Commands, Scripts, Config, Examples |
| plugins (pstack) | 13M | Skill Pack | Agents, Skills, Automations, Formal Verification |
| gstack | 143M | AI Coding Workflow | CLI, Scripts, Config, Actions, Workflows |
| langchain | 72M | Agent Framework | Core Libs, Integrations, Docs |
| autogen | 76M | Agent Framework | Core Libs, .NET, Python, Docs |
| MetaGPT | 62M | Agent Framework | Core Libs, Roles, Examples |
| OpenHands | 58M | Autonomous Coding | Core Libs, CLI, Config, Helm |
| SWE-agent | 66M | Autonomous Coding | Core Libs, CLI, Config, Scripts |
| aider | 141M | Autonomous Coding | CLI, Core Libs, Website |
| Flowise | 394M | Visual Builder | UI Components, Backend, Nodes |
| langfuse | 120M | Observability | Core Libs, Frontend, Migrations |
| agentops | 309M | Observability | Core Libs, SDK, Analytics |
| dify | 277M | Visual Builder | Frontend, Backend, API, Contracts |
| ruflo | 267M | AI Coding Workflow | Swarm, Plugins, CLI, Scripts |
| gpt-researcher | 43M | Autonomous Coding | Backend, Frontend, Research |
| guidance | 48M | LLM Control | Core Libs, Client, Library |
| ponytail | 24M | Code Review | CLI, Plugins, Config |
| code-review-graph | 25M | Code Review | Graph Analysis, Review Tools |
| Claude-Code-Game-Studios | 13M | AI Coding Workflow | Game Dev Tools, Claude Code Integration |
| babyagi | 1.8M | Autonomous Agent | Core Loop, Task Management |
| 500-AI-Agents-Projects | 3.9M | Curated List | Project Catalog, Web Frontend |
| browser-use | 4.9M | Autonomous Coding | Browser Control, Agent |
| MemGPT | 302K | Agent Framework | Memory Management, Core Lib |
| awesome-* | varies | Curated List | Markdown Catalogs |

---

## 🔗 Navigation

[Per-Repo Index →](./REPO-INDEX.md) | [Category Summary →](./CATEGORY-SUMMARY.md) | [Documents →](./documents/README.md) | [CLI Tools →](./cli-tools/README.md) | [CLI Scripts →](./cli-scripts/README.md) | [Config Files →](./config-files/README.md) | [Agents →](./agents/README.md) | [Sub-Agents →](./sub-agents/README.md) | [MCP Tools →](./mcp-tools/README.md) | [Skills →](./skills/README.md) | [Workflows →](./workflows/README.md)

---

## 📝 Item Description Format

Each item in this mapping includes:
- **What** — The item name and type
- **Purpose** — Why it exists
- **Use** — How it's used
- **Why** — The rationale/importance
- **How** — How it works/implementation
- **When** — When it's invoked/triggered
- **Where** — Location (repo + path)

---

*Generated from graphify AST extraction + manual repository analysis.*
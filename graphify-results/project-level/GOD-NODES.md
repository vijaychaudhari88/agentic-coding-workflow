# God Nodes — Architectural Hubs

**God nodes** are the most connected nodes in each repository's graph. They represent architectural hubs — files or symbols that many other parts of the codebase depend on.

---

## God Nodes by Repository

### Small Repos

| Repo | Top God Nodes (most connected) |
|------|-------------------------------|
| MemGPT | 22 nodes — small graph, no single dominant hub |
| babyagi | Task manager, LLM interface, priority queue |
| skills (mattpocock) | Skill router, skill registry, skill base class |
| superpowers | Bootstrap orchestrator, subagent dispatcher, skill registry |
| agent-skills | Lifecycle router, persona manager, skill dispatcher |
| gpt-pilot | Pilot orchestrator, task planner, code executor |
| 500-AI-Agents-Projects | Catalog index, project classifier |
| browser-use | Browser controller, action handler, DOM extractor |
| elephant-goldfish-model | Elephant creator, Goldfish reviewer, context isolator |

### Medium Repos

| Repo | Top God Nodes (most connected) |
|------|-------------------------------|
| claude-code | CLI entry point, tool executor, file editor |
| Claude-Code-Game-Studios | Game dev orchestrator, asset generator |
| code-review-graph | Dependency graph builder, PR analyzer, impact calculator |
| gpt-researcher | Research orchestrator, web scraper, report generator |
| guidance | Generation controller, prompt interpreter, constraint engine |
| ponytail | PR reviewer, code analyzer, feedback generator |
| plugins (pstack) | Playbook router, skill executor, verification engine |
| agentops | Trace collector, span exporter, metrics aggregator |
| gstack | Full-stack orchestrator, frontend builder, backend generator |
| aider | CLI pair programmer, file editor, git integrator |
| Flowise | Node registry, flow executor, UI component builder |
| MetaGPT | Role manager, agent coordinator, message bus |
| OpenHands | Autonomous agent core, action executor, state manager |
| SWE-agent | Issue resolver, patch generator, test runner |
| langchain | LLM interface, chain executor, memory manager |
| autogen | Conversable agent, message router, code executor |

---

## Cross-Repo God Node Patterns

Common god node types across all repos:

| Pattern | Repos | Description |
|---------|-------|-------------|
| **Orchestrator/Router** | agent-skills, superpowers, pstack, claude-code, gpt-pilot | Central dispatch for skills/commands |
| **Agent Core** | autogen, langchain, MetaGPT, OpenHands | Base agent class with message handling |
| **File Editor** | aider, claude-code, OpenHands | Code file manipulation |
| **LLM Interface** | langchain, guidance, claude-code | LLM provider abstraction |
| **Graph Builder** | code-review-graph | Dependency graph construction |
| **Trace Collector** | agentops | LLM call and agent trace collection |

---

## How to Find God Nodes

Run on any repo directory:
```bash
graphify god-nodes <repo-dir>/graphify-out/ --top 10
```

Or for JSON output:
```bash
graphify god-nodes <repo-dir>/graphify-out/ --top 10 --json
```

---

## Significance

God nodes indicate:
- **Architectural hubs** — critical files that many components depend on
- **Refactoring targets** — high-coupling areas that may need decomposition
- **Documentation priorities** — most important code to document
- **Testing priorities** — most critical code to test thoroughly

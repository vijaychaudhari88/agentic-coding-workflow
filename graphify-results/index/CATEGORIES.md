# Category Groupings — Graphify Analysis

This document groups all 44 cloned repositories by functional category, with descriptions of each category's purpose, use cases, and representative repos.

---

## 1. Agent Frameworks

**Purpose:** Core libraries and platforms for building, orchestrating, and deploying autonomous AI agents. These provide the foundational abstractions (agents, tools, memory, planning) that other systems build on.

**Use cases:** Building multi-agent systems, task delegation, agent-to-agent communication, tool use integration.

**Why important:** These are the infrastructure layer of agentic AI — without them, every agent would need to be built from scratch.

**Where found:** `temp_repos/` — each cloned repo

| Repo | Size | Nodes | Edges | Communities | Description |
|------|------|-------|-------|-------------|-------------|
| autogen | 76M | 17054 | 42427 | 510 | Microsoft's multi-agent conversation framework |
| langchain | 72M | 37949 | 88585 | 1487 | Most popular LLM application framework |
| MetaGPT | 62M | 9661 | 24304 | 481 | Meta programming framework for multi-agent collaboration |
| agno | 111M | 119209 | 349719 | 1965 | Agent framework — largest graph in collection |
| AgentVerse | 41M | — | — | — | Open-source agent platform |
| babyagi | 1.8M | 462 | 878 | 28 | Task-driven autonomous agent |
| langroid | — | — | — | — | Lightweight agent framework |
| camel-ai | — | — | — | — | Communicative agents for "AI society" |

**Key tools/skills:** Agent orchestration, tool calling, memory management, multi-agent conversation, task planning, role assignment.

---

## 2. Skill Packs / Prompt Systems

**Purpose:** Collections of pre-defined skills, prompts, and workflows that agents can invoke. These encapsulate best practices for specific tasks (code review, testing, planning, documentation).

**Use cases:** Adding structured capabilities to agents without writing prompts from scratch, enforcing consistent workflows, sharing reusable agent behaviors.

**Why important:** Skills are the "standard library" of agentic engineering — they let teams reuse proven patterns rather than reinventing prompts.

**Where found:** `temp_repos/`

| Repo | Size | Nodes | Edges | Communities | Description |
|------|------|-------|-------|-------------|-------------|
| agent-skills | 3.5M | 550 | 817 | 41 | addyosmani's full-lifecycle skill system |
| skills | 2.3M | 409 | 385 | 55 | mattpocock's composable skill primitives |
| superpowers | 3.2M | 733 | 1130 | 76 | obra's TDD-first autonomous workflow |
| elephant-goldfish-model | 6.6M | 1348 | 2045 | 96 | Design-review separation pattern |
| plugins (pstack) | 13M | 1286 | 3091 | 82 | cursor/plugins monorepo (pstack subdir) |

**Key tools/skills:** Skill authoring, slash commands, subagent delegation, TDD workflows, design review, code review, session continuity, formal verification.

---

## 3. Observability / Monitoring

**Purpose:** Tools for tracing, monitoring, and evaluating agentic AI systems in production. They capture LLM calls, agent traces, token usage, latency, and errors.

**Use cases:** Debugging agent behavior, tracking costs, evaluating performance, monitoring production deployments.

**Why important:** You can't improve what you can't measure — observability is critical for production agent systems.

**Where found:** `temp_repos/`

| Repo | Size | Nodes | Edges | Communities | Description |
|------|------|-------|-------|-------------|-------------|
| langfuse | 120M | 64439 | 185515 | 1629 | LLM engineering platform |
| agentops | 309M | 11831 | 25807 | 500 | AI agent monitoring and analytics |
| helicone | 480M | — | — | — | LLM observability (removed: >350 MB) |

**Key tools/skills:** LLM tracing, span tracking, evaluation datasets, cost monitoring, error detection, production dashboards.

---

## 4. Visual / No-Code Builders

**Purpose:** Drag-and-drop interfaces for building LLM applications and agent workflows without writing code.

**Use cases:** Rapid prototyping, non-technical user empowerment, visual flow design, enterprise workflow automation.

**Why important:** Lowers the barrier to entry for building AI applications and enables business users to participate.

**Where found:** `temp_repos/` (some removed for size)

| Repo | Size | Nodes | Edges | Communities | Description |
|------|------|-------|-------|-------------|-------------|
| Flowise | 394M | 12864 | 38859 | 570 | Visual LLM app builder |
| dify | 277M | 255283 | 867550 | 3820 | LLM app platform — largest graph |
| langflow | 394M | — | — | — | Visual AI flow builder (removed: >350 MB) |
| n8n | 455M | — | — | — | Workflow automation (removed: >350 MB) |

**Key tools/skills:** Visual programming, node-based flows, drag-and-drop UI, API integration, workflow templates.

---

## 5. Autonomous Coding Agents

**Purpose:** Agents that can autonomously write, test, debug, and ship code. They operate on real codebases, create PRs, fix bugs, and implement features.

**Use cases:** Automated bug fixes, feature implementation, code refactoring, test generation, pull request creation.

**Why important:** These represent the cutting edge of AI-assisted software development — agents that actually write and ship production code.

**Where found:** `temp_repos/`

| Repo | Size | Nodes | Edges | Communities | Description |
|------|------|-------|-------|-------------|-------------|
| OpenHands | 58M | 16618 | 57250 | 391 | Open-source Devin alternative |
| aider | 141M | 2906 | 6701 | 185 | CLI-based pair programmer |
| SWE-agent | 66M | 3439 | 6311 | 234 | Software engineering agent (SWE-bench) |
| gpt-pilot | 3.8M | 3423 | 7530 | 217 | Autonomous AI developer |
| browser-use | 4.9M | 4233 | 9631 | 176 | Browser-controlling agent |
| gpt-researcher | 43M | 5707 | 12111 | 341 | Autonomous web research agent |

**Key tools/skills:** Code generation, debugging, terminal control, browser automation, web research, PR creation, test execution.

---

## 6. Curated Lists / Awesome Collections

**Purpose:** Curated lists of AI agent projects, tools, and resources. These are discovery tools for finding new repos and understanding the ecosystem.

**Use cases:** Research, discovery, learning about available tools, keeping up with the ecosystem.

**Why important:** The agent ecosystem moves fast — curated lists help developers find the right tools quickly.

**Where found:** `temp_repos/`

| Repo | Size | Nodes | Edges | Communities | Description |
|------|------|-------|-------|-------------|-------------|
| awesome-ai-agents | 6.9M | 0 | 0 | 0 | Empty (no code files — markdown only) |
| awesome-ai-agents-2026 | 271K | 0 | 0 | 0 | Empty (no code files — markdown only) |
| 500-AI-Agents-Projects | 3.9M | 708 | 1017 | 44 | Catalog of 500+ AI agent projects |
| awesome-llm-apps | — | — | — | — | LLM application collection |
| awesome-sdks | — | — | — | — | SDK collection |

**Key tools/skills:** Discovery, curation, categorization, ecosystem mapping.

---

## 7. AI Coding Workflow (Top 10)

**Purpose:** Top-tier repositories specifically focused on AI-powered coding workflows — from IDE integration to code review to deployment.

**Use cases:** AI-assisted development, code review automation, game development with AI, code generation pipelines.

**Where found:** `temp_repos/` (AI_CODING_WORKFLOW_TOP10 list)

| Repo | Size | Nodes | Edges | Communities | Description |
|------|------|-------|-------|-------------|-------------|
| claude-code | 46M | 8723 | 16322 | 444 | Anthropic's Claude Code CLI |
| ruflo | 267M | 79654 | 179743 | 2388 | AI coding workflow (swarm-based) |
| gstack | 143M | 40996 | 107989 | 1041 | Full-stack AI coding platform |
| ponytail | 24M | 976 | 1725 | 48 | AI code review assistant |
| Claude-Code-Game-Studios | 13M | 1082 | 1525 | 152 | Game development with Claude Code |
| code-review-graph | 25M | 20138 | 51292 | 649 | Graph-based code review |

**Key tools/skills:** AI-native IDE, code review graphs, game dev automation, full-stack generation, PR automation.

---

## 8. Removed Repos (> 350 MB)

These repos were cloned but removed to save disk space:

| Repo | Size | Reason |
|------|------|--------|
| ToolJet | 2.5G | Exceeds 350 MB threshold |
| crewAI | 839M | Exceeds 350 MB threshold |
| pydantic-ai | 572M | Exceeds 350 MB threshold |
| orca | 528M | Exceeds 350 MB threshold |
| helicone | 480M | Exceeds 350 MB threshold |
| n8n | 455M | Exceeds 350 MB threshold |
| langflow | 394M | Exceeds 350 MB threshold |
| prime-agent | 50M | Removed — extraction stopped by user |
| open-interpreter | 136M | Removed — extraction stopped by user |

---

*Generated by graphify analysis. See each category directory for detailed per-repo breakdowns.*
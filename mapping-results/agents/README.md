# Agents — Complete Catalog

**Category:** Agent Definitions  
**Total Count:** ~32 agents across 5 repositories  
**Description:** Agent definitions, configurations, and instruction files found across all analyzed repositories.

---

## 🤖 Agents by Repository

### elephant-goldfish-model

| Agent | What | Purpose | Use | Why | How | When | Where |
|-------|------|---------|-----|-----|-----|------|-------|
| bootstrap_orchestrator | Bootstrap orchestrator agent | Orchestrate EGM bootstrap process | Initialize EGM workflow | Standardize project startup | Loaded as agent instruction | When starting EGM project | `agents/bootstrap_orchestrator.md` |
| codebase_details | Codebase details agent | Analyze codebase details | Examine codebase structure | Understand codebase | Loaded as agent instruction | During codebase analysis | `agents/codebase_details.md` |
| comprehension | Comprehension agent | Improve comprehension | Understand complex code | Enhance understanding | Loaded as agent instruction | When reading complex code | `agents/comprehension.md` |
| design_critic | Design critic agent | Critique designs | Review design decisions | Ensure design quality | Loaded as agent instruction | During design review | `agents/design_critic.md` |
| implementation_readiness | Implementation readiness agent | Assess implementation readiness | Check if ready to implement | Validate implementation | Loaded as agent instruction | Before implementation | `agents/implementation_readiness.md` |
| inventive_catalyst | Inventive catalyst agent | Spark creative ideas | Generate innovative solutions | Enable creativity | Loaded as agent instruction | During brainstorming | `agents/inventive_catalyst.md` |
| structural | Structural agent | Analyze structure | Examine code structure | Understand architecture | Loaded as agent instruction | During structural analysis | `agents/structural.md` |
| style | Style agent | Enforce style guidelines | Check code style | Maintain consistency | Loaded as agent instruction | During style review | `agents/style.md` |
| synthesizer | Synthesizer agent | Synthesize information | Combine information | Create comprehensive outputs | Loaded as agent instruction | During synthesis | `agents/synthesizer.md` |
| zoom_out | Zoom out agent | Get big picture | View overall architecture | Understand system holistically | Loaded as agent instruction | When needing overview | `agents/zoom_out.md` |

### agent-skills (addyosmani)

| Agent | What | Purpose | Use | Why | How | When | Where |
|-------|------|---------|-----|-----|-----|------|-------|
| accessibility-auditor | Accessibility auditor | Audit accessibility | Check accessibility compliance | Ensure accessible code | Loaded as agent instruction | During accessibility review | `agents/accessibility-auditor.md` |
| code-reviewer | Code reviewer | Review code | Perform code reviews | Ensure code quality | Loaded as agent instruction | During code review | `agents/code-reviewer.md` |
| security-auditor | Security auditor | Audit security | Check security vulnerabilities | Ensure secure code | Loaded as agent instruction | During security review | `agents/security-auditor.md` |
| test-engineer | Test engineer | Engineer tests | Write and review tests | Ensure test coverage | Loaded as agent instruction | During test creation | `agents/test-engineer.md` |
| web-performance-auditor | Web performance auditor | Audit web performance | Check web performance | Ensure fast web apps | Loaded as agent instruction | During perf review | `agents/web-performance-auditor.md` |

### gpt-pilot

| Agent | What | Purpose | Use | Why | How | When | Where |
|-------|------|---------|-----|-----|-----|------|-------|
| architect | Architect agent | Design architecture | Design system architecture | Plan system structure | Python class | During architecture phase | `core/agents/architect.py` |
| base | Base agent | Base agent class | Foundation for all agents | Common agent functionality | Python class | When creating agents | `core/agents/base.py` |
| bug_hunter | Bug hunter agent | Find bugs | Hunt for bugs in code | Ensure bug-free code | Python class | During debugging | `core/agents/bug_hunter.py` |
| code_monkey | Code monkey agent | Write code | Implement code changes | Write application code | Python class | During implementation | `core/agents/code_monkey.py` |
| convo | Conversation agent | Handle conversation | Manage LLM conversations | Enable agent communication | Python class | During agent interaction | `core/agents/convo.py` |
| developer | Developer agent | Develop features | Implement features | Build application features | Python class | During development | `core/agents/developer.py` |
| error_handler | Error handler agent | Handle errors | Manage error recovery | Ensure graceful error handling | Python class | When errors occur | `core/agents/error_handler.py` |
| executor | Executor agent | Execute tasks | Execute planned tasks | Carry out actions | Python class | During task execution | `core/agents/executor.py` |
| external_docs | External docs agent | Access external docs | Read external documentation | Research external info | Python class | During research | `core/agents/external_docs.py` |
| frontend | Frontend agent | Frontend development | Build frontend code | Create user interfaces | Python class | During frontend dev | `core/agents/frontend.py` |
| git | Git agent | Git operations | Manage git operations | Version control | Python class | During git operations | `core/agents/git.py` |
| human_input | Human input agent | Get human input | Request human input | Enable human-in-the-loop | Python class | When human input needed | `core/agents/human_input.py` |
| importer | Importer agent | Import code | Import existing code | Reuse existing code | Python class | When importing | `core/agents/importer.py` |
| legacy_handler | Legacy handler agent | Handle legacy code | Manage legacy code | Support legacy systems | Python class | When dealing with legacy | `core/agents/legacy_handler.py` |
| mixins | Mixins agent | Agent mixins | Reusable agent functionality | Share agent behavior | Python class | When extending agents | `core/agents/mixins.py` |
| orchestrator | Orchestrator agent | Orchestrate agents | Coordinate multiple agents | Manage agent workflow | Python class | During agent coordination | `core/agents/orchestrator.py` |
| problem_solver | Problem solver agent | Solve problems | Solve coding problems | Find solutions | Python class | During problem solving | `core/agents/problem_solver.py` |
| spec_writer | Spec writer agent | Write specifications | Create technical specs | Document requirements | Python class | During spec writing | `core/agents/spec_writer.py` |
| task_completer | Task completer agent | Complete tasks | Finish assigned tasks | Ensure task completion | Python class | When completing tasks | `core/agents/task_completer.py` |
| tech_lead | Tech lead agent | Technical leadership | Provide technical guidance | Lead technical decisions | Python class | During technical leadership | `core/agents/tech_lead.py` |
| tech_writer | Tech writer agent | Write documentation | Create technical documentation | Document the project | Python class | During documentation | `core/agents/tech_writer.py` |
| troubleshooter | Troubleshooter agent | Troubleshoot issues | Diagnose and fix issues | Resolve problems | Python class | During troubleshooting | `core/agents/troubleshooter.py` |
| wizard | Wizard agent | Guide users | Guide through processes | Enable guided workflows | Python class | During guided setup | `core/agents/wizard.py` |

### plugins/pstack

| Agent | What | Purpose | Use | Why | How | When | Where |
|-------|------|---------|-----|-----|-----|------|-------|
| comment-sicko | Comment sicko agent | Analyze comments | Review code comments | Ensure comment quality | Markdown agent def | During comment review | `pstack/agents/comment-sicko.md` |
| poteto-agent | Poteto agent | Run poteto mode | Execute poteto workflow | Automated development | Markdown agent def | During poteto mode | `pstack/agents/poteto-agent.md` |

---

## 🤖 Agents Summary Table

| Repo | Agent Count | Agent Type | Definition Format | Primary Use Case |
|------|-------------|------------|-------------------|------------------|
| elephant-goldfish-model | 10 | Instruction-based agents | Markdown (.md) | Design review, code analysis |
| agent-skills | 5 | Instruction-based agents | Markdown (.md) | Code review, security, accessibility, testing |
| gpt-pilot | 17 | Code-based agents | Python (.py) | Autonomous app development |
| pstack | 2 | Instruction-based agents | Markdown (.md) | Comment analysis, poteto mode |
| **Total** | **34** | | | |

---

## 🏷️ Agent Categories

| Category | Agents | Repos |
|----------|--------|-------|
| Architecture/Design | architect, design_critic, structural, zoom_out, tech_lead | gpt-pilot, elephant-goldfish-model |
| Code Review | code-reviewer, comment-sicko, bug_hunter, troubleshooter | agent-skills, elephant-goldfish-model, gpt-pilot, pstack |
| Security | security-auditor | agent-skills |
| Testing | test-engineer, error_handler | agent-skills, gpt-pilot |
| Implementation | code_monkey, developer, implementation_readiness | gpt-pilot, elephant-goldfish-model |
| Documentation | tech_writer, synthesizer, comprehension | gpt-pilot, elephant-goldfish-model |
| Orchestration | orchestrator, bootstrap_orchestrator, poteto-agent | gpt-pilot, elephant-goldfish-model, pstack |
| Specialized | accessibility-auditor, web-performance-auditor, git, human_input, importer, legacy_handler, problem_solver, task_completer, wizard, codebase_details, inventive_catalyst, style, frontend, external_docs, executor, convo | gpt-pilot, agent-skills, elephant-goldfish-model |

---

*Next: See [Sub-Agents](./sub-agents/README.md)*
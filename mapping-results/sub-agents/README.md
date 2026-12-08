# Sub-Agents — Complete Catalog

**Category:** Sub-Agent Definitions  
**Total Count:** ~8 sub-agents across 2 repositories  
**Description:** Sub-agent definitions, delegation patterns, and sub-agent orchestration found across all analyzed repositories.

---

## 👥 Sub-Agents by Repository

### elephant-goldfish-model

| Sub-Agent | What | Purpose | Use | Why | How | When | Where |
|-----------|------|---------|-----|-----|-----|------|-------|
| Goldfish reviewer | Fresh-context reviewer | Review without context bias | Review designs without creation bias | Ensure unbiased review | Fresh subagent with no prior context | During design review | `.claude-plugin/agents/` + `agents/` |
| Elephant creator | Context-aware creator | Create with full context | Create designs with full knowledge | Leverage creation context | Main agent with full context | During design creation | `.claude-plugin/agents/` + `agents/` |

### plugins/pstack

| Sub-Agent | What | Purpose | Use | Why | How | When | Where |
|-----------|------|---------|-----|-----|-----|------|-------|
| poteto-agent | Poteto mode agent | Execute poteto workflow | Run automated development | Enable overnight development | Subagent delegation | During poteto mode | `pstack/agents/poteto-agent.md` |

### skills (mattpocock)

| Sub-Agent | What | Purpose | Use | Why | How | When | Where |
|-----------|------|---------|-----|-----|-----|------|-------|
| triage-labels | Triage labels agent | Label issues/PRs | Categorize issues | Organize issue tracking | Markdown doc | During triage | `docs/agents/triage-labels.md` |

---

## 👥 Sub-Agents Summary Table

| Repo | Sub-Agent Count | Type | Pattern | Primary Use Case |
|------|----------------|------|---------|------------------|
| elephant-goldfish-model | 2 | Instruction-based | Elephant/Goldfish (creator/reviewer separation) | Unbiased design review |
| pstack | 1 | Instruction-based | Poteto agent | Overnight automated development |
| skills (mattpocock) | 1 | Documentation-based | Triage labels | Issue/PR categorization |
| **Total** | **4** | | | |

---

## 🏷️ Sub-Agent Patterns

### Elephant/Goldfish Pattern (elephant-goldfish-model)
- **Elephant**: Creates drafts with full context (aware of all prior decisions)
- **Goldfish**: Reviews with fresh context (no memory of creation process)
- **Purpose**: Eliminate creation bias in design review
- **When to use**: Architectural decisions, design reviews, code quality assessment

### Poteto Agent Pattern (pstack)
- **Poteto-agent**: Executes overnight development workflow
- **Purpose**: Enable autonomous overnight development
- **When to use**: Overnight builds, automated feature implementation

### Triage Labels Pattern (skills/mattpocock)
- **Triage-labels**: Categorizes and labels issues/PRs
- **Purpose**: Organize issue tracking
- **When to use**: Issue triage, PR labeling

---

*Next: See [MCP Tools](./mcp-tools/README.md)*
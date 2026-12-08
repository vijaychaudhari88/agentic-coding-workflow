# Workflows — Complete Catalog

**Category:** Workflow Definitions & Automations  
**Total Count:** ~20+ workflows across 4 repositories  
**Description:** Workflow definitions, automation scripts, and process definitions found across all analyzed repositories.

---

## 🔄 Workflows by Repository

### elephant-goldfish-model

| Workflow | What | Purpose | Use | Why | How | When | Where |
|----------|------|---------|-----|-----|-----|------|-------|
| egm-bootstrap | EGM bootstrap workflow | Initialize EGM workflow | Run egm-bootstrap | Standardize project startup | Follow workflow steps | When starting EGM project | `.windsurf/workflows/egm-bootstrap.md` |
| egm-review | EGM review workflow | Conduct EGM review | Run egm-review | Ensure quality review | Follow workflow steps | During code review | `.windsurf/workflows/egm-review.md` |
| egm-review-loop | EGM review loop workflow | Iterative EGM review | Run egm-review-loop | Enable continuous improvement | Follow loop steps | During review cycles | `.windsurf/workflows/egm-review-loop.md` |
| egm-draft | EGM draft workflow | Draft EGM content | Run egm-draft | Standardize documentation | Follow workflow steps | When creating docs | `.windsurf/workflows/egm-draft.md` |
| egm-drift-report | EGM drift report workflow | Detect codebase drift | Run egm-drift-report | Monitor codebase drift | Follow workflow steps | When detecting drift | `.windsurf/workflows/egm-drift-report.md` |
| egm-lite | EGM lite workflow | Lightweight EGM | Run egm-lite | Quick setup for small projects | Follow workflow steps | For small projects | `.windsurf/workflows/egm-lite.md` |
| egm-resolve | EGM resolve workflow | Resolve conflicts | Run egm-resolve | Resolve disagreements | Follow workflow steps | During conflicts | `.windsurf/workflows/egm-resolve.md` |
| egm-brainstorm | EGM brainstorm workflow | Brainstorm ideas | Run egm-brainstorm | Generate ideas | Follow workflow steps | During ideation | `.windsurf/workflows/egm-brainstorm.md` |

### plugins/pstack

| Workflow | What | Purpose | Use | Why | How | When | Where |
|----------|------|---------|-----|-----|-----|------|-------|
| poteto-mode | Poteto mode workflow | Automated development workflow | Run `/poteto-mode` | Enable overnight development | Follow 10-step guide | During overnight runs | `docs/guide/02-poteto-mode.md` |
| setup | Setup workflow | Configure pstack | Run setup | Get started quickly | Follow setup steps | When first using | `docs/guide/01-setup.md` |
| understand | Understand workflow | Understand codebase | Run understand | Learn codebase | Follow understand steps | During initial exploration | `docs/guide/03-understand.md` |
| design | Design workflow | Design features | Run design | Plan system design | Follow design steps | During design | `docs/guide/04-design.md` |
| build-and-clean | Build and clean workflow | Build and clean code | Run build-and-clean | Build and refactor | Follow build steps | During development | `docs/guide/05-build-and-clean.md` |
| verify-and-ship | Verify and ship workflow | Verify and deploy | Run verify-and-ship | Ensure quality before ship | Follow verify steps | During verification | `docs/guide/06-verify-and-ship.md` |
| overnight | Overnight workflow | Overnight automation | Run overnight | Automate overnight work | Follow overnight steps | During overnight runs | `docs/guide/07-overnight.md` |
| recipes-and-pitfalls | Recipes and pitfalls | Best practices | Run recipes-and-pitfalls | Learn best practices | Follow recipes | During troubleshooting | `docs/guide/10-recipes-and-pitfalls.md` |

### gstack

| Workflow | What | Purpose | Use | Why | How | When | Where |
|----------|------|---------|-----|-----|-----|------|-------|
| CI/CD workflows (.github/workflows/*.yml) | GitHub Actions workflows | Automate CI/CD | Triggered on events | Automate testing/deployment | YAML workflow definitions | On GitHub events | `.github/workflows/` |
| GitHub Actions (.github/actions/*.yml) | Reusable GitHub Actions | Modular CI/CD actions | Used in workflows | Reusable CI/CD components | YAML action definitions | During workflow runs | `.github/actions/` |

### claude-code

| Workflow | What | Purpose | Use | Why | How | When | Where |
|----------|------|---------|-----|-----|-----|------|-------|
| GitHub Actions (.github/workflows/*.yml) | GitHub Actions workflows | Automate CI/CD | Triggered on events | Automate testing/deployment | YAML workflow definitions | On GitHub events | `.github/workflows/` |

### superpowers

| Workflow | What | Purpose | Use | Why | How | When | Where |
|----------|------|---------|-----|-----|-----|------|-------|
| Hooks (hooks.json, hooks-cursor.json) | Hook workflows | Execute hooks | Triggered on events | Automate task execution | JSON hook definitions | On hook events | `hooks/` |
| Session start (hooks/session-start) | Session start workflow | Initialize session | Run at session start | Setup session environment | Shell script | At session start | `hooks/session-start` |

### agent-skills

| Workflow | What | Purpose | Use | Why | How | When | Where |
|----------|------|---------|-----|-----|-----|------|-------|
| Lifecycle (DEFINE→SHIP) | Lifecycle workflow | Full development lifecycle | Follow lifecycle | Standardize development | Follow phase order | During development | `commands/*.toml` + `agents/` |

### skills (mattpocock)

| Workflow | What | Purpose | Use | Why | How | When | Where |
|----------|------|---------|-----|-----|-----|------|-------|
| /automate-me | Automate-me workflow | Create custom skills | Run `/automate-me` | Build custom skill | Interactive process | When creating skills | `docs/engineering/` + changesets |

---

## 🔄 Workflows Summary Table

| Repo | Workflow Count | Format | Primary Use Cases |
|------|---------------|--------|-------------------|
| elephant-goldfish-model | 8 | Markdown (.md) | EGM design-review lifecycle |
| pstack | 8 | Markdown (.md) + SKILL.md | Poteto mode, full dev lifecycle |
| gstack | 20+ | YAML (.yml) | GitHub Actions CI/CD |
| claude-code | 10+ | YAML (.yml) | GitHub Actions CI/CD |
| superpowers | 5+ | JSON + Shell | Hooks, session bootstrap |
| agent-skills | 1 | TOML commands | Full lifecycle (DEFINE→SHIP) |
| skills (mattpocock) | 1 | Markdown + changesets | /automate-me skill creation |

---

## 🏷️ Workflow Categories

| Category | Workflows | Repos |
|----------|-------------|-------|
| CI/CD | GitHub Actions workflows | gstack, claude-code, agentops, dify, langfuse, Flowise, autogen, langchain, MetaGPT, OpenHands, SWE-agent, aider, gpt-pilot |
| Design-Review | EGM workflows | elephant-goldfish-model |
| Full Dev Lifecycle | Poteto mode, lifecycle commands | pstack, agent-skills |
| Session Management | Hooks, session-start | superpowers |
| Skill Creation | /automate-me | skills (mattpocock) |

---

## 🔄 Key Workflow Patterns

### EGM Design-Review Pattern (elephant-goldfish-model)
1. **Elephant** creates draft with full context
2. **Goldfish** reviews with fresh context (no bias)
3. **Review loop** iterates until quality threshold met
4. **Drift report** monitors codebase drift over time
5. **Resolve** handles disagreements between creators and reviewers

### Poteto Mode Pattern (pstack)
1. **Setup** - Configure environment
2. **Understand** - Analyze codebase
3. **Design** - Plan features
4. **Build and clean** - Implement and refactor
5. **Verify and ship** - Test and deploy
6. **Overnight** - Run automated overnight workflows
7. **Principles** - Follow 24 engineering principles
8. **Recipes** - Apply best practices and avoid pitfalls

### Full Lifecycle Pattern (agent-skills)
1. **DEFINE** - spec, plan
2. **PLAN** - planning-and-task-breakdown
3. **BUILD** - build, incremental, TDD
4. **TEST** - test, review
5. **REVIEW** - code-review-and-quality
6. **SHIP** - ship, git-workflow, CI/CD

---

*Next: See [By-Repo Index](./by-repo/README.md)*
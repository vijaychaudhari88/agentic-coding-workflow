# Documents — Complete Catalog

**Category:** Documentation Files  
**Total Count:** ~400+ documents across 28 repositories  
**Description:** All markdown, text, and documentation files found across all analyzed repositories.

---

## 📄 By Document Type

| Type | Count | Primary Repos | Description |
|------|-------|---------------|-------------|
| README.md | 28 | All repos | Project overview and getting started |
| AGENTS.md | ~10 | agent-skills, superpowers, skills, claude-code, gstack, dify, etc. | Agent instruction files |
| CLAUDE.md | ~8 | agent-skills, claude-code, superpowers, gstack, dify, etc. | Claude Code configuration |
| GEMINI.md | ~3 | superpowers, elephant-goldfish-model | Gemini CLI configuration |
| SKILL.md | ~100+ | pstack (40+), agent-skills (26+), skills (25+), superpowers (17+) | Skill definitions |
| GLOSSARY.md | 1 | skills (mattpocock) | Shared terminology |
| SCOPE.md | 1 | skills (mattpocock) | Project scope |
| CONTRIBUTING.md | ~15 | Multiple repos | Contribution guidelines |
| TESTING.md | ~5 | elephant-goldfish-model, superpowers | Testing documentation |
| AI_POLICY.md | 1 | elephant-goldfish-model | AI usage policy |
| ACCESSIBILITY.md | 1 | elephant-goldfish-model | Accessibility guidelines |
| SECURITY.md | 1 | claude-code | Security policy |
| CHANGELOG.md | ~10 | Multiple repos | Version history |
| RELEASE-NOTES.md | 1 | superpowers | Release information |
| DOCS/ directories | ~20+ | Multiple repos | Detailed documentation |

---

## 📄 Documents by Repository

### elephant-goldfish-model

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| AGENTS.md | Agent instruction file | Configure AI agents for EGM workflow | Loaded by AI agents to understand EGM methodology | Standardize agent behavior | Read by agents at startup | When agent initializes | `AGENTS.md` |
| AI_POLICY.md | AI usage policy | Define AI usage guidelines for the project | Reference for contributors | Ensure consistent AI practices | Read before contributing | When setting up project | `AI_POLICY.md` |
| ACCESSIBILITY.md | Accessibility guidelines | Define accessibility standards | Reference for UI development | Ensure inclusive design | Read when building UI | During development | `ACCESSIBILITY.md` |
| TESTING.md | Testing documentation | Define testing strategies and practices | Guide for writing tests | Ensure code quality | Read before writing tests | During development | `TESTING.md` |
| CONTRIBUTING.md | Contribution guidelines | Define how to contribute | Reference for contributors | Standardize contributions | Read before contributing | When contributing | `CONTRIBUTING.md` |
| README.md | Project overview | Introduce the project | Get started with EGM | Understand the project | Read first | When discovering project | `README.md` |
| .windsurf/workflows/egm-bootstrap.md | Workflow definition | EGM bootstrap workflow | Define initial setup steps | Standardize onboarding | Follow workflow steps | When starting new project | `.windsurf/workflows/` |
| .windsurf/workflows/egm-review.md | Workflow definition | EGM review workflow | Define review process | Ensure quality review | Follow workflow steps | During code review | `.windsurf/workflows/` |
| .windsurf/workflows/egm-review-loop.md | Workflow definition | EGM review loop | Define iterative review | Enable continuous improvement | Follow loop steps | During review cycles | `.windsurf/workflows/` |
| .windsurf/workflows/egm-draft.md | Workflow definition | EGM draft workflow | Define drafting process | Standardize documentation | Follow workflow steps | When creating docs | `.windsurf/workflows/` |
| .windsurf/workflows/egm-drift-report.md | Workflow definition | EGM drift report workflow | Define drift detection | Monitor codebase drift | Follow workflow steps | When detecting drift | `.windsurf/workflows/` |
| .windsurf/workflows/egm-lite.md | Workflow definition | EGM lite workflow | Lightweight EGM process | Quick setup for small projects | Follow workflow steps | For small projects | `.windsurf/workflows/` |
| .windsurf/workflows/egm-resolve.md | Workflow definition | EGM resolve workflow | Define conflict resolution | Resolve disagreements | Follow workflow steps | During conflicts | `.windsurf/workflows/` |
| .windsurf/workflows/egm-brainstorm.md | Workflow definition | EGM brainstorm workflow | Define brainstorming process | Generate ideas | Follow workflow steps | During ideation | `.windsurf/workflows/` |

### agent-skills (addyosmani)

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| AGENTS.md | Agent instruction file | Configure AI agents for agent-skills workflow | Loaded by AI agents | Standardize agent behavior | Read by agents at startup | When agent initializes | `AGENTS.md` |
| CLAUDE.md | Claude configuration | Configure Claude Code for agent-skills | Used by Claude Code CLI | Integrate with Claude Code | Read by Claude Code | When Claude Code starts | `CLAUDE.md` |
| docs/getting-started.md | Getting started guide | Introduce agent-skills | New user onboarding | Help users start quickly | Read sequentially | When first using | `docs/getting-started.md` |
| docs/skill-anatomy.md | Skill anatomy guide | Explain skill structure | Reference for skill authors | Understand skill format | Read when authoring skills | When creating skills | `docs/skill-anatomy.md` |
| docs/agents.md | Agents documentation | Explain agent system | Reference for agent users | Understand agent capabilities | Read when using agents | When configuring agents | `docs/agents.md` |
| docs/comparison.md | Comparison guide | Compare agent-skills with alternatives | Help users choose | Inform decision making | Read when evaluating | When comparing tools | `docs/comparison.md` |
| docs/adoption-guide.md | Adoption guide | Guide for adopting agent-skills | Team onboarding | Enable team adoption | Read when planning rollout | During team planning | `docs/adoption-guide.md` |
| docs/advanced-per-agent-configuration.md | Advanced config guide | Explain per-agent configuration | Reference for advanced users | Fine-tune agent behavior | Read when customizing | During customization | `docs/advanced-per-agent-configuration.md` |
| docs/cursor-setup.md | Cursor setup guide | Configure agent-skills for Cursor | Cursor IDE setup | Integrate with Cursor | Follow setup steps | When installing on Cursor | `docs/cursor-setup.md` |
| docs/claude-code-setup.md | Claude Code setup guide | Configure agent-skills for Claude Code | Claude Code setup | Integrate with Claude Code | Follow setup steps | When installing on Claude Code | `docs/claude-code-setup.md` |
| docs/gemini-cli-setup.md | Gemini CLI setup guide | Configure agent-skills for Gemini CLI | Gemini CLI setup | Integrate with Gemini | Follow setup steps | When installing on Gemini | `docs/gemini-cli-setup.md` |
| docs/opencode-setup.md | OpenCode setup guide | Configure agent-skills for OpenCode | OpenCode setup | Integrate with OpenCode | Follow setup steps | When installing on OpenCode | `docs/opencode-setup.md` |
| docs/copilot-setup.md | Copilot setup guide | Configure agent-skills for GitHub Copilot | Copilot setup | Integrate with Copilot | Follow setup steps | When installing on Copilot | `docs/copilot-setup.md` |
| docs/codex-setup.md | Codex setup guide | Configure agent-skills for Codex CLI | Codex setup | Integrate with Codex | Follow setup steps | When installing on Codex | `docs/codex-setup.md` |
| docs/windsurf-setup.md | Windsurf setup guide | Configure agent-skills for Windsurf | Windsurf setup | Integrate with Windsurf | Follow setup steps | When installing on Windsurf | `docs/windsurf-setup.md` |
| docs/antigravity-setup.md | Antigravity setup guide | Configure agent-skills for Antigravity | Antigravity setup | Integrate with Antigravity | Follow setup steps | When installing on Antigravity | `docs/antigravity-setup.md` |
| docs/commandcode-setup.md | Command Code setup guide | Configure agent-skills for Command Code | Command Code setup | Integrate with Command Code | Follow setup steps | When installing on Command Code | `docs/commandcode-setup.md` |
| docs/other-hosts.md | Other hosts setup guide | Configure agent-skills for other platforms | Multi-platform support | Broaden compatibility | Follow setup steps | When installing on other platforms | `docs/other-hosts.md` |
| docs/developer-onboarding.md | Developer onboarding | Onboard new developers | Team onboarding | Get developers productive | Read when joining team | When new developer joins | `docs/developer-onboarding.md` |
| evals/README.md | Evals documentation | Explain evaluation system | Reference for eval users | Understand eval methodology | Read when using evals | When running evaluations | `evals/README.md` |

### skills (mattpocock)

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| GLOSSARY.md | Shared terminology | Define shared language for skills | Reference for skill users | Ensure consistent terminology | Read when encountering terms | During skill usage | `GLOSSARY.md` |
| SCOPE.md | Project scope | Define project boundaries | Reference for contributors | Clarify what's in/out of scope | Read when contributing | When contributing | `SCOPE.md` |
| CLAUDE.md | Claude configuration | Configure Claude Code for skills | Used by Claude Code CLI | Integrate with Claude Code | Read by Claude Code | When Claude Code starts | `CLAUDE.md` |
| CONTRIBUTING.md | Contribution guidelines | Define how to contribute | Reference for contributors | Standardize contributions | Read before contributing | When contributing | `CONTRIBUTING.md` |
| CHANGELOG.md | Version history | Track changes across versions | Reference for users | Understand version history | Read when upgrading | When checking versions | `CHANGELOG.md` |
| docs/engineering/ask-matt.md | Engineering doc | Explain ask-matt skill | Reference for users | Understand ask-matt capability | Read when using ask-matt | When using ask-matt | `docs/engineering/ask-matt.md` |
| docs/engineering/code-review.md | Engineering doc | Explain code-review skill | Reference for users | Understand code-review capability | Read when reviewing code | During code review | `docs/engineering/code-review.md` |
| docs/engineering/codebase-design.md | Engineering doc | Explain codebase-design skill | Reference for users | Understand design capability | Read when designing | During architecture | `docs/engineering/codebase-design.md` |
| docs/engineering/diagnosing-bugs.md | Engineering doc | Explain diagnosing-bugs skill | Reference for users | Understand debugging capability | Read when debugging | During debugging | `docs/engineering/diagnosing-bugs.md` |
| docs/engineering/domain-modeling.md | Engineering doc | Explain domain-modeling skill | Reference for users | Understand domain modeling | Read when modeling domains | During architecture | `docs/engineering/domain-modeling.md` |
| docs/engineering/grill-with-docs.md | Engineering doc | Explain grill-with-docs skill | Reference for users | Understand grilling with docs | Read when grilling | During documentation review | `docs/engineering/grill-with-docs.md` |
| docs/engineering/implement-spec.md | Engineering doc | Explain implement-spec skill | Reference for users | Understand spec implementation | Read when implementing specs | During implementation | `docs/engineering/implement-spec.md` |
| docs/engineering/implement.md | Engineering doc | Explain implement skill | Reference for users | Understand implementation | Read when coding | During development | `docs/engineering/implement.md` |
| docs/engineering/improve-codebase-architecture.md | Engineering doc | Explain improve-codebase-architecture skill | Reference for users | Understand architecture improvement | Read when refactoring | During refactoring | `docs/engineering/improve-codebase-architecture.md` |
| docs/engineering/pr.md | Engineering doc | Explain PR skill | Reference for users | Understand PR workflow | Read when creating PRs | During PR creation | `docs/engineering/pr.md` |
| docs/engineering/prototype.md | Engineering doc | Explain prototype skill | Reference for users | Understand prototyping | Read when prototyping | During prototyping | `docs/engineering/prototype.md` |
| docs/engineering/research.md | Engineering doc | Explain research skill | Reference for users | Understand research capability | Read when researching | During research | `docs/engineering/research.md` |
| docs/engineering/resolving-merge-conflicts.md | Engineering doc | Explain merge conflict resolution | Reference for users | Understand conflict resolution | Read when resolving conflicts | During merge conflicts | `docs/engineering/resolving-merge-conflicts.md` |

### superpowers (obra)

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| AGENTS.md | Agent instruction file | Configure AI agents for superpowers | Loaded by AI agents | Standardize agent behavior | Read by agents at startup | When agent initializes | `AGENTS.md` |
| GEMINI.md | Gemini configuration | Configure Gemini CLI for superpowers | Used by Gemini CLI | Integrate with Gemini | Read by Gemini | When Gemini starts | `GEMINI.md` |
| README.md | Project overview | Introduce superpowers | Get started with superpowers | Understand the project | Read first | When discovering project | `README.md` |
| CODE_OF_CONDUCT.md | Code of conduct | Define community standards | Reference for contributors | Ensure respectful community | Read before contributing | When contributing | `CODE_OF_CONDUCT.md` |
| CONTRIBUTING.md | Contribution guidelines | Define how to contribute | Reference for contributors | Standardize contributions | Read before contributing | When contributing | `CONTRIBUTING.md` |
| RELEASE-NOTES.md | Release notes | Document releases | Reference for users | Understand version changes | Read when upgrading | When checking releases | `RELEASE-NOTES.md` |
| docs/testing.md | Testing documentation | Define testing strategies | Guide for writing tests | Ensure code quality | Read before writing tests | During development | `docs/testing.md` |
| docs/porting-to-a-new-harness.md | Porting guide | Explain porting to new harnesses | Reference for porters | Enable multi-harness support | Read when porting | During porting | `docs/porting-to-a-new-harness.md` |
| docs/plans/2025-11-22-opencode-support-design.md | Design doc | OpenCode support design | Reference for developers | Understand OpenCode integration | Read when working on OpenCode | During OpenCode development | `docs/plans/` |
| docs/superpowers/specs/*.md | Design specs | Various design specifications | Reference for implementers | Understand design decisions | Read when implementing | During implementation | `docs/superpowers/specs/` |

### gpt-pilot

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| README.md | Project overview | Introduce gpt-pilot | Get started with gpt-pilot | Understand the project | Read first | When discovering project | `README.md` |
| CHANGELOG.md | Version history | Track changes | Reference for users | Understand version history | Read when upgrading | When checking versions | `CHANGELOG.md` |
| Dockerfile | Docker config | Define container build | Build Docker image | Containerize gpt-pilot | Read when building | During deployment | `Dockerfile` |
| example-config.json | Example config | Show config format | Reference for users | Understand config format | Read when configuring | During setup | `example-config.json` |
| docs/TELEMETRY.md | Telemetry doc | Explain telemetry | Reference for users | Understand data collection | Read when concerned about privacy | When configuring telemetry | `docs/TELEMETRY.md` |

### claude-code

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| README.md | Project overview | Introduce Claude Code | Get started with Claude Code | Understand the project | Read first | When discovering project | `README.md` |
| CLAUDE.md | Claude configuration | Configure Claude Code | Used by Claude Code CLI | Customize behavior | Read by Claude Code | When Claude Code starts | `CLAUDE.md` |
| LICENSE.md | License | Define license terms | Reference for users | Understand usage rights | Read when evaluating | When checking license | `LICENSE.md` |
| SECURITY.md | Security policy | Define security practices | Reference for security | Ensure secure usage | Read when configuring security | During security review | `SECURITY.md` |

### plugins/pstack

| File | What | Purpose | Use | Why | How | When | Where |
|------|------|---------|-----|-----|-----|------|-------|
| README.md | Project overview | Introduce pstack | Get started with pstack | Understand the project | Read first | When discovering project | `README.md` |
| LICENSE | License | Define license terms | Reference for users | Understand usage rights | Read when evaluating | When checking license | `LICENSE` |
| docs/guide/01-setup.md | Setup guide | Configure pstack | New user onboarding | Help users start quickly | Read sequentially | When first using | `docs/guide/01-setup.md` |
| docs/guide/02-poteto-mode.md | Poteto mode guide | Explain poteto mode | Reference for users | Understand poteto mode | Read when using poteto mode | During poteto mode | `docs/guide/02-poteto-mode.md` |
| docs/guide/03-understand.md | Understand guide | Explain understanding phase | Reference for users | Learn codebase understanding | Read when starting work | During initial exploration | `docs/guide/03-understand.md` |
| docs/guide/04-design.md | Design guide | Explain design phase | Reference for users | Learn design process | Read when designing | During design | `docs/guide/04-design.md` |
| docs/guide/05-build-and-clean.md | Build guide | Explain build and clean | Reference for users | Learn build process | Read when building | During development | `docs/guide/05-build-and-clean.md` |
| docs/guide/06-verify-and-ship.md | Verify guide | Explain verify and ship | Reference for users | Learn verification process | Read when verifying | During verification | `docs/guide/06-verify-and-ship.md` |
| docs/guide/07-overnight.md | Overnight guide | Explain overnight workflow | Reference for users | Learn overnight automation | Read when running overnight | During overnight runs | `docs/guide/07-overnight.md` |
| docs/guide/08-principles.md | Principles guide | Explain pstack principles | Reference for users | Understand core principles | Read when learning pstack | During learning | `docs/guide/08-principles.md` |
| docs/guide/09-make-it-yours.md | Customization guide | Explain customization | Reference for users | Learn how to customize | Read when customizing | During customization | `docs/guide/09-make-it-yours.md` |
| docs/guide/10-recipes-and-pitfalls.md | Recipes guide | Explain recipes and pitfalls | Reference for users | Learn best practices | Read when encountering issues | During troubleshooting | `docs/guide/10-recipes-and-pitfalls.md` |
| docs/harness/claude-code.md | Harness guide | Explain Claude Code integration | Reference for Claude Code users | Integrate with Claude Code | Read when using Claude Code | During Claude Code setup | `docs/harness/claude-code.md` |

---

## 📄 Documents by Type

### README.md Files (28 total — one per repo)
Each repository contains a README.md at its root providing project overview, installation, and usage instructions.

### AGENTS.md Files (~10 total)
Found in: elephant-goldfish-model, agent-skills, superpowers, skills, claude-code, gstack, dify, and others. These files configure AI agent behavior and provide instructions for agent operation.

### CLAUDE.md Files (~8 total)
Found in: agent-skills, claude-code, superpowers, gstack, dify, and others. These files configure Claude Code CLI behavior and provide project-specific instructions.

### SKILL.md Files (~100+ total)
Found primarily in: pstack (40+), agent-skills (26+), skills (25+), superpowers (17+). Each SKILL.md defines a reusable skill with frontmatter and structured sections.

---

*Next: See [CLI Tools](./cli-tools/README.md), [CLI Scripts](./cli-scripts/README.md), [Config Files](./config-files/README.md)*
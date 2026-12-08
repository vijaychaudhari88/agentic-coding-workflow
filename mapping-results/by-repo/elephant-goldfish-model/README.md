# elephant-goldfish-model — Detailed Mapping

**Repository:** `temp_repos/elephant-goldfish-model`  
**Size:** 6.6M  
**Category:** Skill Pack  
**Total Items Mapped:** ~60+

---

## 🤖 Agents (10)

| Agent | Path | Purpose | When Triggered |
|-------|------|---------|----------------|
| bootstrap_orchestrator | `agents/bootstrap_orchestrator.md` | Orchestrate EGM bootstrap | Project startup |
| codebase_details | `agents/codebase_details.md` | Analyze codebase details | Codebase analysis |
| comprehension | `agents/comprehension.md` | Improve comprehension | Reading complex code |
| design_critic | `agents/design_critic.md` | Critique designs | Design review |
| implementation_readiness | `agents/implementation_readiness.md` | Assess implementation readiness | Before implementation |
| inventive_catalyst | `agents/inventive_catalyst.md` | Spark creative ideas | Brainstorming |
| structural | `agents/structural.md` | Analyze structure | Structural analysis |
| style | `agents/style.md` | Enforce style guidelines | Style review |
| synthesizer | `agents/synthesizer.md` | Synthesize information | Synthesis |
| zoom_out | `agents/zoom_out.md` | Get big picture | When needing overview |

---

## 🧠 Skills (8+)

| Skill | Path | Purpose | When Triggered |
|-------|------|---------|----------------|
| egm-review | `skills/egm-review/` | EGM review skill | Design review |
| egm-bootstrap | `skills/egm-bootstrap/` | EGM bootstrap skill | Project startup |
| (additional skills in skills/ directory) | `skills/` | Various EGM skills | Various |

---

## 🔄 Workflows (8)

| Workflow | Path | Purpose | When Triggered |
|----------|------|---------|----------------|
| egm-bootstrap | `.windsurf/workflows/egm-bootstrap.md` | Initialize EGM workflow | Project startup |
| egm-review | `.windsurf/workflows/egm-review.md` | Conduct EGM review | Code review |
| egm-review-loop | `.windsurf/workflows/egm-review-loop.md` | Iterative EGM review | Review cycles |
| egm-draft | `.windsurf/workflows/egm-draft.md` | Draft EGM content | Doc creation |
| egm-drift-report | `.windsurf/workflows/egm-drift-report.md` | Detect codebase drift | Drift detection |
| egm-lite | `.windsurf/workflows/egm-lite.md` | Lightweight EGM | Small projects |
| egm-resolve | `.windsurf/workflows/egm-resolve.md` | Resolve conflicts | Conflicts |
| egm-brainstorm | `.windsurf/workflows/egm-brainstorm.md` | Brainstorm ideas | Ideation |

---

## 🔌 MCP Plugins (7)

| Plugin | Path | Platform | Purpose |
|--------|------|----------|---------|
| .claude-plugin/plugin.json | `.claude-plugin/plugin.json` | Claude Code | Integrate EGM with Claude |
| .claude-plugin/marketplace.json | `.claude-plugin/marketplace.json` | Claude Code | Marketplace listing |
| .codex-plugin/plugin.json | `.codex-plugin/plugin.json` | Codex CLI | Integrate EGM with Codex |
| .cursor-plugin/plugin.json | `.cursor-plugin/plugin.json` | Cursor | Integrate EGM with Cursor |
| .cursor-plugin/marketplace.json | `.cursor-plugin/marketplace.json` | Cursor | Marketplace listing |
| .gemini/config.yaml | `.gemini/config.yaml` | Gemini CLI | Integrate EGM with Gemini |
| .plugin/plugin.json | `.plugin/plugin.json` | Generic | Generic plugin integration |

---

## ⚙️ Config Files (15+)

| File | Path | Type | Purpose |
|------|------|------|---------|
| .claude-plugin/plugin.json | `.claude-plugin/plugin.json` | JSON | Claude plugin config |
| .claude-plugin/marketplace.json | `.claude-plugin/marketplace.json` | JSON | Claude marketplace config |
| .codex-plugin/plugin.json | `.codex-plugin/plugin.json` | JSON | Codex plugin config |
| .cursor-plugin/plugin.json | `.cursor-plugin/plugin.json` | JSON | Cursor plugin config |
| .cursor-plugin/marketplace.json | `.cursor-plugin/marketplace.json` | JSON | Cursor marketplace config |
| .gemini/config.yaml | `.gemini/config.yaml` | YAML | Gemini config |
| .gemini/styleguide.md | `.gemini/styleguide.md` | Markdown | Gemini styleguide |
| .plugin/plugin.json | `.plugin/plugin.json` | JSON | Generic plugin config |
| .vscode/settings.json | `.vscode/settings.json` | JSON | VS Code settings |
| .windsurf/rules/egm.md | `.windsurf/rules/egm.md` | Markdown | Windsurf EGM rules |
| .github/dependabot.yml | `.github/dependabot.yml` | YAML | Dependabot config |
| .github/workflows/*.yml | `.github/workflows/` | YAML | CI/CD workflows (9 files) |

---

## 📄 Documents (15+)

| Document | Path | Type | Purpose |
|----------|------|------|---------|
| AGENTS.md | `AGENTS.md` | Agent config | Agent instructions |
| AI_POLICY.md | `AI_POLICY.md` | Policy | AI usage policy |
| ACCESSIBILITY.md | `ACCESSIBILITY.md` | Policy | Accessibility guidelines |
| TESTING.md | `TESTING.md` | Guide | Testing documentation |
| CONTRIBUTING.md | `CONTRIBUTING.md` | Guide | Contribution guidelines |
| README.md | `README.md` | Overview | Project overview |
| .windsurf/workflows/*.md | `.windsurf/workflows/` | Workflow | 8 EGM workflow files |

---

## 📜 CLI Scripts (5)

| Script | Path | Language | Purpose |
|--------|------|----------|---------|
| review_pr.py | `.github/scripts/review_pr.py` | Python | PR review automation |
| unsigned_cla_report.cjs | `.github/scripts/unsigned_cla_report.cjs` | JavaScript | CLA report |
| pr_triage_post.cjs | `tests/pr_triage_post.cjs` | JavaScript | PR triage results |
| scope_advisory.cjs | `tests/scope_advisory.cjs` | JavaScript | Scope advisory |
| unsigned_cla_report.cjs | `tests/unsigned_cla_report.cjs` | JavaScript | Unsigned CLA report |

---

## 📋 Key Differentiators

- **Elephant/Goldfish pattern**: Only repo with fresh-context review separation
- **8 EGM workflows**: Most comprehensive workflow system among skill packs
- **7 MCP platforms**: Claude, Codex, Cursor, Gemini + generic plugin support
- **10 agents**: Largest agent set among skill packs
- **Windsurf-native**: Windsurf workflows and rules (unique among repos)

---

*See [Master Index](../index/INDEX.md) for cross-repo navigation.*
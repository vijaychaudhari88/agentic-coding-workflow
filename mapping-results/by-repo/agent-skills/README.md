# agent-skills (addyosmani) — Detailed Mapping

**Repository:** `temp_repos/agent-skills`  
**Size:** 3.5M  
**Category:** Skill Pack  
**Total Items Mapped:** ~80+

---

## 🤖 Agents (5)

| Agent | Path | Purpose | When Triggered |
|-------|------|---------|----------------|
| accessibility-auditor | `agents/accessibility-auditor.md` | Audit accessibility | Accessibility review |
| code-reviewer | `agents/code-reviewer.md` | Review code | Code review |
| security-auditor | `agents/security-auditor.md` | Audit security | Security review |
| test-engineer | `agents/test-engineer.md` | Engineer tests | Test creation |
| web-performance-auditor | `agents/web-performance-auditor.md` | Audit web perf | Perf review |

---

## 🧠 Skills (26+)

| Skill | Path | Type | Purpose |
|-------|------|------|---------|
| a11y | `commands/a11y.toml` | TOML command | Accessibility checks |
| build | `commands/build.toml` | TOML command | Build process |
| code-simplify | `commands/code-simplify.toml` | TOML command | Simplify code |
| constraints | `commands/constraints.toml` | TOML command | Apply constraints |
| planning | `commands/planning.toml` | TOML command | Plan tasks |
| review | `commands/review.toml` | TOML command | Code review |
| ship | `commands/ship.toml` | TOML command | Ship code |
| spec | `commands/spec.toml` | TOML command | Write specs |
| test | `commands/test.toml` | TOML command | Run tests |
| webperf | `commands/webperf.toml` | TOML command | Web performance |

---

## 🔄 Workflows (1)

| Workflow | Path | Purpose |
|----------|------|---------|
| Full lifecycle (DEFINE→SHIP) | `commands/*.toml` + `agents/` | Full development lifecycle |

---

## 🔌 MCP Plugins (3)

| Plugin | Path | Platform |
|--------|------|----------|
| .claude-plugin/plugin.json | `.claude-plugin/plugin.json` | Claude Code |
| .claude-plugin/marketplace.json | `.claude-plugin/marketplace.json` | Claude Code |
| .codex-plugin/plugin.json | `.codex-plugin/plugin.json` | Codex CLI |

---

## ⚙️ Config Files (20+)

| File | Path | Type | Purpose |
|------|------|------|---------|
| .claude/commands/*.toml | `.claude/commands/` | TOML | Claude command configs (10 files) |
| .gemini/commands/*.toml | `.gemini/commands/` | TOML | Gemini command configs (10 files) |
| commands/*.toml | `commands/` | TOML | Generic command configs (10 files) |
| .claude-plugin/plugin.json | `.claude-plugin/plugin.json` | JSON | Claude plugin config |
| .claude-plugin/marketplace.json | `.claude-plugin/marketplace.json` | JSON | Claude marketplace config |
| .codex-plugin/plugin.json | `.codex-plugin/plugin.json` | JSON | Codex plugin config |

---

## 📄 Documents (20+)

| Document | Path | Type | Purpose |
|----------|------|------|---------|
| AGENTS.md | `AGENTS.md` | Agent config | Agent instructions |
| CLAUDE.md | `CLAUDE.md` | Claude config | Claude Code configuration |
| docs/getting-started.md | `docs/getting-started.md` | Guide | Getting started |
| docs/skill-anatomy.md | `docs/skill-anatomy.md` | Guide | Skill anatomy |
| docs/agents.md | `docs/agents.md` | Guide | Agents documentation |
| docs/comparison.md | `docs/comparison.md` | Guide | Comparison with alternatives |
| docs/adoption-guide.md | `docs/adoption-guide.md` | Guide | Adoption guide |
| docs/cursor-setup.md | `docs/cursor-setup.md` | Guide | Cursor setup |
| docs/claude-code-setup.md | `docs/claude-code-setup.md` | Guide | Claude Code setup |
| docs/gemini-cli-setup.md | `docs/gemini-cli-setup.md` | Guide | Gemini CLI setup |
| docs/opencode-setup.md | `docs/opencode-setup.md` | Guide | OpenCode setup |
| docs/copilot-setup.md | `docs/copilot-setup.md` | Guide | Copilot setup |
| docs/codex-setup.md | `docs/codex-setup.md` | Guide | Codex setup |
| docs/windsurf-setup.md | `docs/windsurf-setup.md` | Guide | Windsurf setup |
| docs/antigravity-setup.md | `docs/antigravity-setup.md` | Guide | Antigravity setup |
| docs/commandcode-setup.md | `docs/commandcode-setup.md` | Guide | Command Code setup |
| docs/other-hosts.md | `docs/other-hosts.md` | Guide | Other hosts setup |
| docs/developer-onboarding.md | `docs/developer-onboarding.md` | Guide | Developer onboarding |
| evals/README.md | `evals/README.md` | Guide | Evals documentation |
| evals/cases/*.json | `evals/cases/` | JSON | 20+ eval case files |

---

## 📋 Key Differentiators

- **26 skills**: Full lifecycle (DEFINE→SHIP) coverage
- **5 specialist personas**: Accessibility, code review, security, testing, web perf
- **7 reference checklists**: Anti-rationalization tables
- **10 platform setups**: Cursor, Claude Code, Gemini, OpenCode, Copilot, Codex, Windsurf, Antigravity, Command Code, Other hosts
- **Per-agent configuration**: Advanced per-agent config documentation

---

*See [Master Index](../index/INDEX.md) for cross-repo navigation.*
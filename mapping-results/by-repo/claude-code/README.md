# claude-code — Detailed Mapping

**Repository:** `temp_repos/claude-code`  
**Size:** 46M  
**Category:** AI Coding Workflow  
**Total Items Mapped:** ~50+

---

## 🛠️ CLI Tools (1)

| Tool | Path | Purpose |
|------|------|---------|
| claude CLI | `(binary)` | Anthropic's official AI coding CLI |

---

## 📜 CLI Scripts (2)

| Script | Path | Language | Purpose |
|--------|------|----------|---------|
| check_workflow_hardening.py | `.github/scripts/check_workflow_hardening.py` | Python | Workflow security check |
| run_devcontainer_claude_code.ps1 | `Script/run_devcontainer_claude_code.ps1` | PowerShell | Devcontainer setup |

---

## ⚙️ Config Files (10+)

| File | Path | Type | Purpose |
|------|------|------|---------|
| .claude-plugin/marketplace.json | `.claude-plugin/marketplace.json` | JSON | Claude marketplace config |
| .devcontainer/devcontainer.json | `.devcontainer/devcontainer.json` | JSON | Dev container config |
| .github/egress-firewall.yaml | `.github/egress-firewall.yaml` | YAML | Egress firewall config |
| .vscode/extensions.json | `.vscode/extensions.json` | JSON | VS Code extensions |
| .claude/commands/*.md | `.claude/commands/` | Markdown | Claude commands (commit-push-pr, dedupe, triage-issue) |
| examples/gateway/aws/terraform/*.tf | `examples/gateway/aws/terraform/` | HCL | AWS infrastructure |
| examples/gateway/gcp/terraform/*.tf | `examples/gateway/gcp/terraform/` | HCL | GCP infrastructure |

---

## 📄 Documents (10+)

README.md, CLAUDE.md, LICENSE.md, SECURITY.md, CHANGELOG.md

---

## 🔌 MCP Plugins (1)

| Plugin | Path | Platform |
|--------|------|----------|
| .claude-plugin/marketplace.json | `.claude-plugin/marketplace.json` | Claude Code |

---

*Key: Anthropic's official AI coding CLI, 8,723 nodes in graph*
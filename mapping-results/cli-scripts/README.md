# CLI Scripts — Complete Catalog

**Category:** Command-Line Interface Scripts  
**Total Count:** ~20+ scripts across multiple repositories  
**Description:** Shell scripts, Python scripts, and other executable scripts found across all analyzed repositories.

---

## 📜 CLI Scripts by Repository

### superpowers (obra)

| Script | What | Purpose | Use | Why | How | When | Where |
|--------|------|---------|-----|-----|-----|------|-------|
| `scripts/bump-version.sh` | Version bump script | Bump version numbers | Run `./scripts/bump-version.sh` | Automate versioning | Shell script | When releasing | `superpowers/scripts/bump-version.sh` |
| `scripts/lint-shell.sh` | Shell lint script | Lint shell scripts | Run `./scripts/lint-shell.sh` | Ensure shell code quality | Shell script | During CI | `superpowers/scripts/lint-shell.sh` |
| `scripts/package-codex-plugin.sh` | Package Codex plugin | Package Codex plugin | Run to package plugin | Distribute Codex plugin | Shell script | When packaging | `superpowers/scripts/package-codex-plugin.sh` |
| `scripts/render-antigravity-logo.sh` | Render logo script | Render antigravity logo | Run to generate logo | Generate brand assets | Shell script | When updating logo | `superpowers/scripts/render-antigravity-logo.sh` |
| `scripts/sync-to-codex-plugin.sh` | Sync to Codex script | Sync to Codex plugin | Run to sync | Keep Codex plugin updated | Shell script | When syncing | `superpowers/scripts/sync-to-codex-plugin.sh` |
| `hooks/session-start` | Session start hook | Initialize session | Run at session start | Setup session environment | Shell script | At session start | `superpowers/hooks/session-start` |
| `hooks/run-hook.cmd` | Run hook (Windows) | Windows hook execution | Run on Windows | Cross-platform hook support | Batch script | At hook trigger | `superpowers/hooks/run-hook.cmd` |
| `hooks/hooks-cursor.json` | Cursor hooks config | Cursor hook definitions | Loaded by Cursor | Configure Cursor hooks | JSON config | When Cursor starts | `superpowers/hooks/hooks-cursor.json` |
| `hooks/hooks.json` | Hooks config | General hook definitions | Loaded by hooks system | Configure hooks globally | JSON config | When hooks system starts | `superpowers/hooks/hooks.json` |

### gpt-pilot

| Script | What | Purpose | Use | Why | How | When | Where |
|--------|------|---------|-----|-----|-----|------|-------|
| `cloud/setup-dependencies.sh` | Setup dependencies | Install cloud dependencies | Run in cloud env | Setup cloud environment | Shell script | At container start | `gpt-pilot/cloud/setup-dependencies.sh` |
| `cloud/on-event-extension-install.sh` | Extension install | Install extensions on event | Run on extension event | Install extensions dynamically | Shell script | On extension event | `gpt-pilot/cloud/on-event-extension-install.sh` |

### claude-code

| Script | What | Purpose | Use | Why | How | When | Where |
|--------|------|---------|-----|-----|-----|------|-------|
| `.github/scripts/check_workflow_hardening.py` | Workflow hardening check | Check workflow security | Run as CI check | Ensure workflow security | Python script | During CI | `claude-code/.github/scripts/check_workflow_hardening.py` |

### elephant-goldfish-model

| Script | What | Purpose | Use | Why | How | When | Where |
|--------|------|---------|-----|-----|-----|------|-------|
| `.github/scripts/review_pr.py` | PR review script | Review pull requests | Run as CI check | Automate PR review | Python script | During CI | `elephant-goldfish-model/.github/scripts/review_pr.py` |
| `.github/scripts/unsigned_cla_report.cjs` | CLA report script | Generate unsigned CLA report | Run to generate report | Track CLA compliance | Node.js script | During CI | `elephant-goldfish-model/.github/scripts/unsigned_cla_report.cjs` |
| `tests/pr_triage_post.cjs` | PR triage post | Post PR triage results | Run after triage | Communicate triage results | Node.js script | After triage | `elephant-goldfish-model/tests/pr_triage_post.cjs` |
| `tests/scope_advisory.cjs` | Scope advisory | Generate scope advisory | Run to generate advisory | Advise on scope | Node.js script | During scope review | `elephant-goldfish-model/tests/scope_advisory.cjs` |
| `tests/unsigned_cla_report.cjs` | Unsigned CLA report | Report unsigned CLAs | Run to check CLAs | Track CLA signatures | Node.js script | During CI | `elephant-goldfish-model/tests/unsigned_cla_report.cjs` |

### claude-code (additional)

| Script | What | Purpose | Use | Why | How | When | Where |
|--------|------|---------|-----|-----|-----|------|-------|
| `Script/run_devcontainer_claude_code.ps1` | Devcontainer script | Run devcontainer for Claude Code | Run in PowerShell | Setup dev environment | PowerShell script | When starting devcontainer | `claude-code/Script/run_devcontainer_claude_code.ps1` |

---

## 📜 CLI Scripts Summary Table

| Repo | Script Count | Primary Languages | Primary Use Cases |
|------|-------------|-------------------|-------------------|
| superpowers | 9+ | Shell, JavaScript, JSON | Versioning, linting, packaging, hooks, syncing |
| gpt-pilot | 2+ | Shell | Cloud setup, dependency installation |
| claude-code | 2 | Python, PowerShell | Workflow checks, devcontainer setup |
| elephant-goldfish-model | 5 | Python, JavaScript | PR review, CLA reporting, triage, scope advisory |

---

*Next: See [Config Files](./config-files/README.md)*
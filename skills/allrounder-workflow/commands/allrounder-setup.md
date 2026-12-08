---
description: "Setup Allrounder Skill Pack: Install, link, or verify all modular Allrounder skills and slash commands across Antigravity, Claude, Codex, Cursor, Gemini, OpenCode, or Windsurf"
---

Invoke the `allrounder-setup` skill (`skills/allrounder-setup/SKILL.md`).

### Plain-English Purpose
Install or link the entire **Allrounder Modular Skill Pack** (all 9 phase skills, setup skill, token-economy skill, and all `allrounder-*` slash commands) into your AI coding tool in one command.

### Step-by-Step Instructions
1. **Inspect what is included:**
   ```bash
   python3 skills/allrounder-setup/scripts/install-allrounder.py --list
   ```
2. **Preview installation safely with `--dry-run`:**
   ```bash
   python3 skills/allrounder-setup/scripts/install-allrounder.py --target <antigravity|claude|codex|cursor|gemini|opencode|windsurf|all> --dry-run
   ```
3. **Install or link (User scope or Project scope):**
   - User-level symlink install (stays synced with this repo):
     ```bash
     python3 skills/allrounder-setup/scripts/install-allrounder.py --target <target>
     ```
   - Project-level install (inside a specific repo):
     ```bash
     python3 skills/allrounder-setup/scripts/install-allrounder.py --target <target> --scope project --project-dir <path>
     ```
4. **Verify installation:** Run `python3 scripts/stub-audit.py --all --check-links` and `python3 workflows/allrounder/bin/allrounder.py doctor --root .`.
5. **Next step — Initialize your project directory:** Run `/allrounder-init` (or `python3 skills/allrounder-setup/scripts/init-project.py --project-dir <path>`) to create/update `AGENTS.md`, `CLAUDE.md`, `CONTEXT_LEDGER.md`, `.out-of-scope/`, and ignore files inside the target repo.

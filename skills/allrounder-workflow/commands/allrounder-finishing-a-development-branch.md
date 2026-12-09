---
description: "Finishing a Development Branch (from obra/superpowers): Verify all tests, wrap up branch/PR, and clean up worktrees"
---

Invoke the `allrounder-workflow` skill using **`finishing-a-development-branch`** (from `obra/superpowers`, Phase 9).

### Plain-English Purpose
Complete a feature branch cleanly with zero leftover temporary worktrees, failing tests, or untracked junk.

### Step-by-Step Instructions
1. Run the full test suite and any repo check script if present after the final edit (`Verification Iron Law`).
2. Confirm `git status` and `.gitignore` shields (`temp_repos/`, `**/graphify-out/`, secrets).
3. Present clean options (merge, open PR, keep branch, or clean up temporary worktrees) and update `CONTEXT_LEDGER.md`.

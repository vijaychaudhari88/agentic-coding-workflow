# Superpowers slash commands (project-local)

Installed from `obra/superpowers` v7.0.2 (SHA `22f0b463`), vendored at
`vendor/upstream/obra__superpowers/`.

These commands load the corresponding project-local skill and follow it exactly.
The skills themselves live in `skills/superpowers/`.

## Commands

| Slash command | Skill | Purpose |
|---|---|---|
| `/superpowers-brainstorming` | `brainstorming` | You MUST use this before any creative work - creating features, building components, adding funct... |
| `/superpowers-diagnosing-superpowers` | `diagnosing-superpowers` | Use when a superpowers session went wrong and your human partner wants to know why — repeated wor... |
| `/superpowers-dispatching-parallel-agents` | `dispatching-parallel-agents` | Use when facing 2+ independent tasks that can be worked on without shared state or sequential dep... |
| `/superpowers-executing-plans` | `executing-plans` | Use when executing an implementation plan in the current session as the implementer yourself — yo... |
| `/superpowers-finishing-a-development-branch` | `finishing-a-development-branch` | Use when implementation is complete, all tests pass, and you need to decide how to integrate the ... |
| `/superpowers-receiving-code-review` | `receiving-code-review` | Use when receiving code review feedback, before implementing suggestions, especially if feedback ... |
| `/superpowers-requesting-code-review` | `requesting-code-review` | Use when completing tasks, implementing major features, or before merging to verify work meets re... |
| `/superpowers-subagent-driven-development` | `subagent-driven-development` | Use when executing implementation plans with independent tasks in the current session |
| `/superpowers-systematic-debugging` | `systematic-debugging` | Use when encountering any bug, test failure, or unexpected behavior, before proposing fixes |
| `/superpowers-test-driven-development` | `test-driven-development` | Use when implementing any feature or bugfix, before writing implementation code |
| `/superpowers-using-git-worktrees` | `using-git-worktrees` | Use when starting feature work that needs isolation from current workspace or before executing im... |
| `/superpowers-using-superpowers` | `using-superpowers` | Use when starting any conversation - establishes how to find and use skills, requiring skill invo... |
| `/superpowers-verification-before-completion` | `verification-before-completion` | Use when about to claim work is complete, fixed, or passing, before committing or creating PRs - ... |
| `/superpowers-writing-plans` | `writing-plans` | Use when you have a spec or requirements for a multi-step task, before touching code |
| `/superpowers-writing-skills` | `writing-skills` | Use when creating new skills, editing existing skills, or verifying skills work before deployment |

## Reinstall / update

```bash
python3 scripts/install_superpowers_local.py
```

The command files are written to three locations so they are visible in
Claude Code / DeepSeek Harness (`.claude/commands/`), OpenCode
(`.opencode/command/`), and as canonical sources (`commands/superpowers/`).

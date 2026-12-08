# Skill Packs — Category Analysis

## What
Skill packs are collections of pre-defined skills, prompts, and workflows that agents can invoke. Each skill encapsulates a best-practice pattern for a specific task (code review, testing, planning, documentation, etc.).

## Purpose
Skills are the "standard library" of agentic engineering. They let teams reuse proven patterns rather than reinventing prompts for every task.

## Why Important
- **Consistency:** All team members use the same proven patterns
- **Efficiency:** No need to write prompts from scratch for common tasks
- **Quality:** Skills encode best practices that individual developers might miss
- **Extensibility:** Teams can add custom skills for domain-specific needs

## When to Use
- Adding structured capabilities to agents without writing prompts from scratch
- Enforcing consistent workflows across teams
- Sharing reusable agent behaviors
- Building on proven patterns rather than starting from scratch

## Where Found in This Analysis
| Repo | Size | Nodes | Communities | Philosophy | Key Differentiator |
|------|------|-------|-------------|------------|-------------------|
| agent-skills | 3.5M | 550 | 41 | Full lifecycle enforcement | 26 skills, 10 slash commands, team-centric |
| skills | 2.3M | 409 | 55 | Composable primitives | Engineer-centric, GLOSSARY.md, `/automate-me` |
| superpowers | 3.2M | 733 | 76 | TDD-first, auto-trigger | Mandatory auto-triggering, subagent-driven |
| elephant-goldfish-model | 6.6M | 1348 | 96 | Design-review separation | Elephant creates, Goldfish reviews (fresh context) |
| plugins (pstack) | 13M | 1286 | 82 | Rigor over throughput | 40+ skills, 22 playbooks, TLA+/Lean 4 verification |

## Key Tools & Skills
- Skill authoring and management
- Slash-command routing
- Subagent delegation for task isolation
- Context management across skill invocations
- Design-review separation (EGM pattern)
- Formal verification (TLA+, Lean 4)
- Multi-model routing
- Session continuity and handoff

## Category Graph Summary
- **Total repos in category:** 5
- **All repos extracted:** ✅ Yes
- **Total nodes extracted:** 3,926
- **Total edges extracted:** 6,318
- **Most communities:** skills (mattpocock) — 55 communities (highly modular)
- **Most nodes:** superpowers (obra) — 733 nodes

## Philosophy Spectrum
```
ENFORCEMENT ←─────────────────────────→ CONTROL
superpowers    agent-skills    EGM    mattpocock    pstack
(mandatory)    (lifecycle)     (review)  (composable)  (rigorous)
auto-trigger   26 skills       8 skills  ~25 skills    40+ skills
TDD baked in   Production-grade Elephant/ Composable   Rigorous
               grade            Goldfish   primitives   playbooks
```

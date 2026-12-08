---
description: "Interview Me (from addyosmani/agent-skills): Clarify requirements 1 focused question at a time with a hypothesis"
---

Invoke the `allrounder-workflow` skill using **`interview-me`** (from `addyosmani/agent-skills`, Phase 3).

### Plain-English Purpose
Clarify ambiguous requirements quickly without overwhelming the user—ask one sharp question at a time with a concrete hypothesis.

### Step-by-Step Instructions
1. Formulate a concrete hypothesis about what the user needs.
2. Ask **1 focused question** (or a single short `ask_question` call) to confirm or refine the highest-risk assumption.
3. Stop cleanly if running non-interactively, or lock the confirmed answer into `SPEC.md`.

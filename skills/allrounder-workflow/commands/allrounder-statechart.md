---
description: "Statechart (from pstack): Model complex state machines, transitions, and invariants formally before coding"
---

Invoke the `allrounder-workflow` skill using the **`statechart`** pattern (from `plugins/pstack`, Phase 3 & 4).

### Plain-English Purpose
Prevent race conditions, stuck states, and illegal transitions in stateful workflows (auth flows, payments, multi-step UIs, job runners).

### Step-by-Step Instructions
1. Enumerate every legal **State**, **Event**, **Guard**, and **Transition** (plus error/timeout/rollback states).
2. Check for unreachable states, deadlocks, or missing failure transitions (optionally formalize in TLA+/Lean 4 for critical paths).
3. Implement state transitions via explicit transition tables/enums rather than scattered boolean flags.

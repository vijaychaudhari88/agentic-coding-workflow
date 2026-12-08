# skills (mattpocock) — Graphify Analysis

**Repository:** `temp_repos/skills`  
**Original Size:** 2.3M  
**Extraction:** 409 nodes, 385 edges, 55 communities  
**Status:** ✅ Complete

---

## What
mattpocock/skills is a collection of composable agent skill primitives. Each skill is a focused, reusable prompt/workflow for a specific task (code review, implementation, testing, etc.).

## Use
- Adding structured capabilities to agents via skill invocation
- Composing multiple skills for complex workflows
- Sharing reusable agent behaviors across teams

## Purpose
To provide engineer-centric, composable skill primitives that give developers control over agent behavior without rigid enforcement.

## Why Important
Unlike enforced lifecycle systems, mattpocock/skills lets engineers pick and choose which skills to use, when, and how — maximum flexibility.

## How It Works (from graph analysis)
- 58 code files extracted (409 nodes, 385 edges)
- 55 communities — highly modular, each skill is its own community
- Low edge-to-node ratio — skills are largely independent with minimal coupling

## When to Use
- When you want control over which skills agents use
- Building custom agent workflows from primitives
- Engineer-centric teams that resist enforced processes

## Where
- **Local path:** `temp_repos/skills`
- **Graph results:** `graphify-results/small-repos/skills/`

---

## Graph Structure

| Metric | Value |
|--------|-------|
| Nodes | 409 |
| Edges | 385 |
| Communities | 55 |
| Graph Density | 0.005 |

*Highly modular — many small, independent skill communities with loose coupling.*
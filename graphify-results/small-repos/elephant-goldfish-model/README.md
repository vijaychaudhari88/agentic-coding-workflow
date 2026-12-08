# elephant-goldfish-model — Graphify Analysis

**Repository:** `temp_repos/elephant-goldfish-model`  
**Original Size:** 6.6M  
**Extraction:** 1348 nodes, 2045 edges, 96 communities  
**Status:** ✅ Complete

---

## What
Elephant-Goldfish Model (EGM) is a design-review separation pattern. "Elephant" agents create drafts/specifications, and "Goldfish" agents (fresh subagents with no context) review them without bias.

## Use
- Unbiased design and code review
- Architectural decision validation
- Separation of creation and review concerns

## Purpose
To ensure high-quality design decisions by having fresh-context reviewers evaluate work without the bias of the creation process.

## Why Important
Reviewers who participated in creation are biased toward their own decisions. Fresh-context goldfish reviewers provide objective, unbiased feedback.

## How It Works (from graph analysis)
- 119 code files extracted (1348 nodes, 2045 edges)
- 96 communities — fine-grained separation of concerns
- Design-review separation pattern with distinct elephant/goldfish roles
- Site/documentation component (astro-based docs site)

## When to Use
- Architectural decisions requiring unbiased review
- Code quality assurance with fresh perspective
- Design review processes where bias is a concern

## Where
- **Local path:** `temp_repos/elephant-goldfish-model`
- **Graph results:** `graphify-results/small-repos/elephant-goldfish-model/`

---

## Graph Structure

| Metric | Value |
|--------|-------|
| Nodes | 1348 |
| Edges | 2045 |
| Communities | 96 |
| Graph Density | 0.001 |

*Fine-grained separation — many communities reflecting the elephant/goldfish role separation.*
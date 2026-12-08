# code-review-graph — Graphify Analysis

**Repository:** `temp_repos/code-review-graph`  
**Original Size:** 25M  
**Extraction:** 20138 nodes, 51292 edges, 649 communities  
**Status:** ✅ Complete

---

## What
code-review-graph is a graph-based code review system that analyzes code changes and dependencies to provide intelligent review insights.

## Use
- Graph-based code review analysis
- Dependency-aware code review
- Change impact analysis for PRs

## Purpose
To improve code review quality by understanding code structure and dependencies through graph analysis.

## Why Important
Traditional code review misses dependency relationships. Graph-based review reveals how changes affect the broader codebase.

## How It Works (from graph analysis)
- 519 code files extracted (20138 nodes, 51292 edges)
- 649 communities — very fine-grained code structure analysis
- Very high edge density — deep dependency mapping
- Some unsupported file types (R, SQL, Solidity, Terraform)

## When to Use
- Teams wanting dependency-aware code review
- Large codebases where change impact is hard to track
- Organizations wanting to improve PR review quality

## Where
- **Local path:** `temp_repos/code-review-graph`
- **Graph results:** `graphify-results/medium-repos/code-review-graph/`

---

## Graph Structure

| Metric | Value |
|--------|-------|
| Nodes | 20138 |
| Edges | 51292 |
| Communities | 649 |
| Graph Density | 0.0003 |

*Highly connected — deep dependency mapping with many communities.*
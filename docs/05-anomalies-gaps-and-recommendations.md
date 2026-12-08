# 05 · Observed Anomalies, Gaps & Recommendations

Following a strictly read-only audit posture (zero edits to existing directories, studies, or indexes), this catalog records every structural inconsistency, broken link, stale figure, and missing coverage observed directly across the repository.

---

## 1. Empty Literal Brace-Expanded Directories (4 Directories)

Four empty directories carry unexpanded shell brace-list literals (likely created when quoted or run under a shell without brace expansion during scaffolding):
- `mapping-results/{documents,cli-tools,cli-scripts,config-files,agents,sub-agents,mcp-tools,skills,workflows,by-repo,index}/` (`0` entries)
- `graphify-results/{small,medium,large,project-level,summary}/` (`0` entries)
- `graphify-results/{small-repos,medium-repos,large-repos,project-level,categories,index}/` (`0` entries)
- `graphify-results/categories/{agent-frameworks,skill-packs,observability,visual-builders,autonomous-coding,curated-lists,ai-coding-workflow}/` (`0` entries)

**Impact:** Harmless to git (empty directories aren't tracked), but visually noisy in directory listings.

---

## 2. Broken Relative Markdown Links in Legacy Catalogs (56 Broken Links)

Automated link verification across every markdown subtree revealed a stark split between older generated catalogs and the newer study/control files:

| Directory / File Set | Checked Links | Broken Links | Root Cause |
|---|---|---|---|
| `mapping-results/**/*.md` | `57` | **`54`** | Bottom footers and [`../mapping-results/index/INDEX.md`](../mapping-results/index/INDEX.md) use `./documents/README.md`, `./sub-agents/README.md`, or `../index/INDEX.md` as if every file sat one level higher (missing `../` or `../../`). |
| `graphify-results/**/*.md` | `10` | **`2`** | `graphify-results/index/INDEX.md:154` links to `./small-repos/README.md` and `./medium-repos/README.md` instead of `../small-repos/README.md` and `../medium-repos/README.md`. |
| `research-study/universal-agentic-sdlc-workflows/**/*.md` | `48` | **`0`** | Clean. |
| `AGENTS.md`, `CONTEXT_LEDGER.md`, `skills/`, `research-study/README.md`, `research-study/token-economy-optimization/**/*.md` | Validated by `stub-audit.py --check-links` | **`0`** | Enforced by [`../scripts/stub-audit.py`](../scripts/stub-audit.py). |

*Note:* [`../scripts/stub-audit.py`](../scripts/stub-audit.py) intentionally limits `--check-links` to `AGENTS.md`, `CONTEXT_LEDGER.md`, `skills/`, `research-study/README.md`, and `research-study/token-economy-optimization/` so pre-existing legacy broken links in `mapping-results/` and `graphify-results/` do not block `./scripts/check-workspace.sh`. New `docs/` links and root `README.md` should also be kept `0`-broken (and can optionally be added to `link_roots` if desired later).

---

## 3. Split, Misplaced & Orphaned Graphify Artifacts

Inspection of `graphify-out/` and `graphify-results/` revealed four layout irregularities accounting for **~3.82 GiB** of disk usage:

1. **Orphaned nested root cache (`1,315.65 MB`, `33,333` files):** `graphify-out/graphify-out/` contains `.graphify_build.json` (`{"code_only": true}`) and `33,332` AST cache JSONs with **zero** root `graph.json` or `GRAPH_REPORT.md` (and `graphify-out/` wraps another `graphify-out/`).
2. **Parallel `small`/`small-repos` and `medium`/`medium-repos` split — plus 2 misplaced dumps:**
   - Raw `graph.json` dumps mostly live under `graphify-results/small/*/graphify-out/` (`9` files) and `graphify-results/medium/*/graphify-out/` (`18` files), while human `README.md` files live separately under `small-repos/` and `medium-repos/`.
   - **Exception:** `dify` (`393.87 MB`) and `langfuse` (`84.68 MB`) put their `graphify-out/graph.json` inside `medium-repos/`, leaving `medium/langfuse/` completely empty (`0` files) and `medium/dify/` holding `8,509` AST cache files with `graph.json=False`!
   - Meanwhile, the command example in [`../AGENTS.md`](../AGENTS.md) (`graphify-results/<tier>/<repo>/graphify-out/graph.json`) assumes a single `<tier>` layout, meaning `<tier>` varies between `small`, `medium`, and `medium-repos` (`dify`, `langfuse`).
3. **Residual cache dumps for removed repos:** `graphify-results/medium/open-interpreter/` (`5,728` files) and `graphify-results/medium/prime-agent/` (`1,611` files) still contain AST cache directories (without `graph.json`) even though both repos were deleted from `temp_repos/`.
4. **Missing `GRAPH_REPORT.md` outputs:** `graphify-results/index/INDEX.md` claims each repository directory contains `GRAPH_REPORT.md`, yet `find graphify-results -name 'GRAPH_REPORT.md'` returns **`0`**.

---

## 4. Stale Counts, Missing Index Entries & Content Mismatches

| Artifact | Documented Claim | Observed Ground Truth |
|---|---|---|
| [`../graphify-results/index/INDEX.md`](../graphify-results/index/INDEX.md) | Executive Summary says `Total Repos Successfully Extracted: 28`; structure lists `categories/` as having 6 subfolders | Actually **29** `graph.json` files exist on disk (`9` small + `18` medium + `2` medium-repos; `INDEX.md`'s own tables contain `9 + 20 = 29` non-empty rows because `agno` was added without updating the `28` header). `categories/` has **7** category folders (plus `README.md` + brace folder). |
| [`../graphify-results/project-level/PROJECT-GRAPH.md`](../graphify-results/project-level/PROJECT-GRAPH.md) | Lists `gstack` (`40,996` nodes) as `#1` Top-10 repo by node count; header says `28` extracted | Written before `dify` (`255,283`), `agno` (`119,209`), `ruflo` (`79,654`), and `langfuse` (`64,439`) were added (`SUMMARY.md` was updated later, `PROJECT-GRAPH.md` was not). |
| [`../graphify-results/project-level/CROSS-REPO-ANALYSIS.md`](../graphify-results/project-level/CROSS-REPO-ANALYSIS.md) | Superlatives table credits `ruflo` (`2,388`) with `Most Communities` | `dify` has `3,820` communities (`SUMMARY.md` correctly lists `dify`). |
| [`../mapping-results/index/INDEX.md`](../mapping-results/index/INDEX.md) | Claims category dirs (`documents/`, `agents/`, etc.) contain `by-repo/` and `by-type/` subfolders; lists 28 repos | Every category directory contains **only a single `README.md`**; **5** repos present in `temp_repos/` (`AgentVerse`, `agno`, `awesome-ai-agents`, `awesome-ai-agents-2026`, `awesome-llm-apps`) have no `by-repo/` mapping; `19` of the `28` `by-repo/` files are minimal `22–55`-line stubs that miss core subsystems (`aider`, `code-review-graph`, `gstack`, `ponytail`, `MemGPT`, `claude-code`, `OpenHands`, `guidance`). |
| [`../AI_CODING_WORKFLOW_TOP10.md`](../AI_CODING_WORKFLOW_TOP10.md) | Lines `222–236` (`Local Clone Status`) show only `n8n` cloned (`✅`) and `claude-code`, `ruflo`, `gstack`, `ponytail`, `Claude-Code-Game-Studios`, `code-review-graph` uncloned (`❌`) | Snapshot from Step 6 before Step 7/Pruning: `n8n` was subsequently removed (`>350 MB`), while those 6 repos **are** currently cloned in `temp_repos/` (only `orca`, `ToolJet`, and `prime-agent` remain absent). |
| [`../CONVERSATION_LOG.md`](../CONVERSATION_LOG.md) | Reflects initial 2026-12-07 state (`44`/`43` cloned repos, `3` docs) | Predates Day 2 pruning (`33` clones), `mapping-results/`, `graphify-results/`, both `research-study/` suites, workspace hardening, and `docs/`. |

---

## 5. Git, Hooks & Missing Research Tooling Gaps

- **Uncommitted Working Tree:** `HEAD` (`2a400d5`) tracks only `README.md`. All `mapping-results/`, `graphify-results/**/*.md`, `research-study/`, `docs/`, `scripts/`, `skills/`, `.githooks/`, ignore files, `AGENTS.md`, `CONTEXT_LEDGER.md`, and older root `.md` reports are untracked locally.
- **Hook Activation Caveat:** `git config --local --get core.hooksPath` is unset; pre-commit enforcement depends on `.git/hooks/pre-commit` remaining synced with [`.githooks/pre-commit`](../.githooks/pre-commit).
- **Corpus Coverage Gap (Identified in SDLC Study `15`):** `temp_repos/` covers agent frameworks, skill packs, observability, and coding loops well, but lacks **spec-driven development (SDD) tools** (`OpenSpec`, `GitHub Spec Kit`) and neutral CLI clients (`Goose`, `OpenCode`) highlighted by the SDLC deep study.
- **Root `~/graphify-out/graph.json` Scope:** The user-level home graph (`~/graphify-out/graph.json`, `385` nodes) indexes `second-brain-vault`, not this repository.

---

## 6. Prioritized Recommendations (When Ready to Act)

1. **Before Pushing to GitHub:** Inspect `git status` carefully, verify `.gitignore` still excludes `temp_repos/`, `graphify-out/`, and `graphify-results/**/graphify-out/`, ensure `python3 scripts/stub-audit.py --staged` passes after `git add`, and commit cleanly without `.gitmodules`/nested gitlinks (`160000`). Note that [`../research-study/`](../research-study/README.md) currently includes `_extract/` artifacts (`full.txt` and two `page-*.png` renders up to `295.8 KB`, excluded from search by `.ignore`/`.agentignore` but allowed by `.gitignore` unless added).
2. **Optional Disk Reclamation (`~1.5+ GiB` Zero-Loss):** After verifying whether raw per-repo AST caches are needed, removing the orphaned nested `graphify-out/` (`1.28 GiB`, no `graph.json`) and residual caches in `graphify-results/medium/{open-interpreter,prime-agent,dify}/` reclaims well over `1.3 GiB` without losing a single `graph.json` or `.md` summary.
3. **Catalog Cleanup & Link Fixes:** Delete the 4 empty `{...}` brace directories, fix the 56 relative footer links in `mapping-results/` & `graphify-results/index/INDEX.md`, add `agno` + `AgentVerse` to `mapping-results/by-repo/`, and optionally fold `docs/` + `README.md` into `link_roots` inside [`../scripts/stub-audit.py`](../scripts/stub-audit.py).
4. **High-Value Corpus Additions:** Clone `OpenSpec`, `Spec Kit`, `Goose`, and `OpenCode` into `temp_repos/` (git-ignored) and run the private 20-ticket eval and AST/skill linting experiments proposed in [`../research-study/universal-agentic-sdlc-workflows/12-critical-analysis.md`](../research-study/universal-agentic-sdlc-workflows/12-critical-analysis.md).

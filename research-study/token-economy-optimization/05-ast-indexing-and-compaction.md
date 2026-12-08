# 05 · AST Indexing, Graph Retrieval & Anchored Compaction

**Pillars covered:** Pillar 3 (*Surgical Codebase Exploration & AST Indexing*) + Pillar 4 (*Context Compaction, Observation Masking & Anchored Summarization*).

---

## 1. Surgical Codebase Exploration: AST Maps & Symbol Graphs

The report contrasts four navigation strategies:

| Strategy | Context Footprint | Strengths | Weaknesses | Verified Local Implementation |
|---|---|---|---|---|
| **Full-file ingestion** | 100k–1M+ tokens | Complete visibility on tiny repos (`<50k` LOC) | Triggers RoPE middle decay and saturates 5m caches | Anti-pattern for large repos/corpora |
| **AST Repo Map (Tree-sitter + PageRank)** | Bounded (`1k–4k` tokens) | Structural signatures with zero body bloat | Elides function bodies; must still read target ranges before editing | `temp_repos/aider/aider/repomap.py` (`RepoMap`) |
| **Persistent Code Graph + MCP** | Bounded per query | Blast-radius (`CALLS`/`IMPORTS_FROM`) + incremental SHA-256 updates | Exposing too many MCP tools incurs `~8k` turn tax; `chars/4` estimators vary | `temp_repos/code-review-graph/`, `graphify`, `jcodemunch` |
| **Semantic Search (RAG / Embeddings)** | Moderate | Intent matching across docs/legacy code | Weak exact structural dependency edges | Optional in `code-review-graph` (`semantic_search_nodes_tool`) |

### Verified Mechanics in `temp_repos/aider` (`aider/repomap.py`)
1. **Extraction (`get_tags_raw`, L279–363):** parses files with `tree_sitter` via `grep_ast` (`{lang}-tags.scm`), extracting `"def"` and `"ref"` tags (falling back to Pygments `Token.Name` when defs have zero refs) and caching by `mtime` in `.aider.tags.cache.v{3|4}`.
2. **Personalized PageRank (`get_ranked_tags`, L365–574):** builds `nx.MultiDiGraph()`, biases `personalization = 100 / len(fnames)` toward open chat files, explicitly mentioned files, and identifier-matching filenames, and scales edge weights by `10×` for mentioned/long identifiers and `50×` when referenced from active chat files.
3. **Binary-Search Budget Fitting (`get_ranked_tags_map_uncached`, L629–706):** fits ranked tags into `max_map_tokens` within `ok_err = 0.15` (`1024` class default; `clamp(max_input_tokens / 8, 1024, 4096)` via `Model.get_repo_map_tokens()`), rendering elided code (`⋮`) via `grep_ast.TreeContext`.
4. **Cache-aware flag (`aider/main.py:954`):** `--cache-prompts` shifts `--map-refresh` from `"auto"` to `"files"` to stabilize the prefix.

### Verified Mechanics in `temp_repos/code-review-graph` & `graphify`
- `code-review-graph` indexes **82 extensions** via `tree-sitter>=0.26.0` into SQLite (`GraphStore`), runs Leiden community clustering (`communities.py`), updates incrementally on `git diff` + SHA-256 hash mismatches (`incremental.py`), and caps responses (`MAX_IMPACT_NODES=500`, `get_review_context` defaults `max_files=25, max_lines_per_file=200`).
- **Crucial nuance:** its headline **`~63x`** saving compares 5 query replies against **reading the whole repository**; against a realistic `grep + top-3 files` baseline (`agent_baseline.py`), median reduction drops to **`6.65x`**, and falls **below `1x`** on small single-file commits (`token_efficiency.py`, `README.md:347`).
- **Workspace takeaway:** `graphify-results/` already holds ~800k extracted AST nodes across 28 repos (`dify` `graph.json` = 394 MB, `agno` = 156 MB). Shielding raw `graph.json` in [`.ignore`](../../.ignore) while querying via `graphify query` or `GRAPH_REPORT.md` preserves graph intelligence without context explosion.

---

## 2. Compaction Triggers, Observation Masking & `CONTEXT_LEDGER.md`

### Why Trigger Compaction at 50%–60%
- Waiting until **90%+** context saturation pushes early architectural constraints into the 40%–60% RoPE attention trough and leaves little headroom before hard truncation triggers "ghost reverts."
- Real harnesses encode explicit compaction buffers: `temp_repos/claude-code/mods/types/claude-code.d.ts` reserves dedicated `autocompact_buffer` / `compact_buffer` slots (`ContextCategoryId`, L2902) and exposes `PreCompactHookInput` / `PostCompactHookInput` (`L12458–12551`); `temp_repos/OpenHands` defines `LLMSummarizingCondenser` (`max_size: 100, keep_first: 6` for planning, `condenser_max_size: 240` default) and `CondensationEvent` (`forgotten_event_ids`).
- **Local audit correction:** `temp_repos/MemGPT` in this workspace is a stripped 9-file `letta` landing-page checkout (`AGENTS.md:3–7`), containing **no** verifiable memory-tiering source code.

### Observation Masking + Recoverable Compression
Instead of keeping raw multi-kilobyte `git diff` or DOM dumps inside conversation history across turns:
1. Replace resolved raw tool outputs with compact status markers (`[Observation Masked: Step verification PASSED, 553 tests ok, 0 errors]`).
2. Local parallel verified in `temp_repos/agent-skills/hooks/simplify-ignore.sh`: `PreToolUse Read` masks fenced `simplify-ignore-start/end` blocks into content-hashed `BLOCK_<8hex>` placeholders cached under `.claude/.simplify-ignore-cache/`, and `Stop` expands them back — preventing lossy drift.

### Anchored Iterative Summarization (`CONTEXT_LEDGER.md`)
Lossy prose summaries drop file paths, signatures, and constraints. Maintaining [`CONTEXT_LEDGER.md`](../../CONTEXT_LEDGER.md) outside volatile chat history protects all six non-negotiable invariants across every `/compact` cycle:
1. Exact modified/created file paths
2. Active module/function signatures
3. Active unresolved errors and stack traces
4. Architectural & domain invariants
5. Pending tasks
6. Stated operational constraints (zero-stub policy, oracle rules)

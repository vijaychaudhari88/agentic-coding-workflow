# 02 · Offline Evidence & Citation Audit

**Purpose:** test the PDF's assertions offline against local tools (`rtk`, `OmniRoute`, `graphify`, `jcodemunch`, `browser_mcp`) and workspace repositories (`temp_repos/`), flag document defects, and grade load-bearing claims `[A]`/`[B]`/`[C]`/`[X]`.

---

## 1. Document Integrity & Comparison of the Two Attached PDFs

| Property | `Agentic Token Optimization Prompt Research.pdf` | `Agentic Token Optimization Prompt Research (1).pdf` |
|---|---|---|
| **Pages / Bytes** | 9 pp. · 225,239 bytes | 11 pp. · 247,739 bytes |
| **Renderer** | Skia/PDF m159 Google Docs Renderer | Skia/PDF m159 Google Docs Renderer |
| **Body text** | Pages 1–9 (ends at Deliverables) | Identical body text (`diff -u` confirms zero difference prior to `Works cited`) |
| **Bibliography** | Omitted | Pages 9–11: `Works cited` (52 numbered entries) |

### Source Defects Observed in [`_extract/full.txt`](_extract/full.txt)
1. **Inline Google Docs citation/span leakage:** `[Observation Mas[span_24](start_span)[span_24](end_span)ked: Step verification PASSED, 553 tests ok, 0 errors]` and `CONTEXT_[span_52](start_span)[span_52](end_span)[span_59](start_span)[span_59](end_span)LEDGER.md` (lines 170–175).
2. **List-numbering collapse:** All 7 core pillars in `Required Deliverable: Deep Research Prompt` export as `1.` repeatedly (Google Docs list export defect).
3. **Environment-tailored bleed-through:** Despite reading like a generic industry survey, the PDF embeds local environment specifics (`AntiGem`, `Google Antigravity (agy)`, `Android/Termux`, `OmniRoute` `40–60 MB`, `WCAG AAA contrast targets`, `IndexedDB/Dexie.js`, `Nemotron 3.5 Lightning`, and `17` browser MCP tools matching `browser_open_url`, `browser_eval_js`, `browser_upload_file`), plus `Works cited #1: Agentic coding , uploaded:Agentic coding`.

---

## 2. Claim Verification Register (Offline Audit)

| ID | Report Claim | Local / Offline Check | Grade | Notes |
|---|---|---|---|---|
| **T1** | Target **50%–90% reduction** in total tokens-per-completed-task with zero quality degradation | Partially supported by mechanism stacking, **not** validated end-to-end as a combined number | **[C]** | Individual steps vary sharply by workload; see `rtk` and `code-review-graph` caveats below |
| **T2** | **RoPE U-shaped curve** (up to 30% middle retrieval drop; 50%–65% reliable utilization) | Aligns with long-context literature (Liu et al. / RULER methodology); exact 30% figure unverified offline | **[B]** direction / **[C]** exact % | Justifies early compaction (50%–60%) |
| **T3** | **Prompt cache 2026 TTL shift:** 5m write `1.25×` (>=1 read), 1h write `2.0×` (>=2 reads), read `0.10×` (`0.025×` select) | Algebraic break-even checks out (`1.25 + 0.10k <= 1 + k` -> `k >= 1`; `2.0 + 0.10k <= 1 + k` -> `k >= 2`); cross-checked with Bito cache-thrash experiment in `08-model-routing-cost.md` | **[B]** math / **[C]** rates | Exact provider pricing evolves; verify vendor schedule before budgeting |
| **T4** | **`rtk` cuts bash output tokens by 60%–90%** (`<25ms`, ARM64 Rust, fails closed) | **Tested on local `rtk 1.3.0` (`rtk gain`):** across **1,432** commands, saved **144.4K / 364.8K = 39.6%** (avg 289ms). `ls -R`/`find`/`git commit` hit **91.3%–99.1%**, while 339 `rtk grep` runs averaged **38.4%** | **[A]** local telemetry / **[C]** 60–90% blanket | Real mixed workloads land near **~40%**, not 60%–90% |
| **T5** | **Aider RepoMap:** Tree-sitter AST + Personalized PageRank + binary-search budget (`1,024`–`2,048` tokens, `⋮` elision) | **Verified in `temp_repos/aider/aider/repomap.py`:** `nx.MultiDiGraph()`, `nx.pagerank`, binary search (`ok_err = 0.15`), `1024` base (`clamp(max_input/8, 1024, 4096)` via `models.py`). **Mismatch found:** CLI `--map-multiplier-no-files` defaults to `2` (`args.py:263`), overriding `8` in `repomap.py:56`; `⋮` is emitted by `grep_ast.TreeContext` | **[A]** mechanism / **[B]** budget caveat | `--cache-prompts` also switches `--map-refresh` from `"auto"` to `"files"` (`main.py:954`) |
| **T6** | **Code-graph MCP cuts codebase exploration** (`code-review-graph`, `jCodeMunch`, `Gortex`) | **Verified in `temp_repos/code-review-graph`:** `README.md` headlines **`~63x`** vs full-repo corpus, but `agent_baseline.py` vs grep+top-3-files drops median to **`6.65x`**, and `token_efficiency.py` drops **below `1x`** on small single-file commits. `main.py:1576` warns 30 MCP tools cost **`~8k tokens/turn`** unless filtered (`serve --tools`) | **[A]** local repo / **[B]** vs naive baselines | Exposes why tool gating and corpus size matter |
| **T7** | **Browser MCP imposes ~17-tool tax; A11y tree cuts 90%–95% vs 45k–200k raw DOM** | **Verified locally:** `~/.gemini/antigravity-cli/mcp/browser_mcp/` contains **18** JSON schemas (lazy-loaded behind `call_mcp_tool`). `temp_repos/gstack/browse/src/snapshot.ts` implements `ariaSnapshot()` refs + `--diff`; token % unmeasured locally | **[A]** tool tax / **[B]** mechanism | Visual checks still need `browser_eval_js` or targeted screenshots |
| **T8** | **OmniRoute (40–60 MB RAM, circuit breakers, key pool) + `Nemotron 3.5 Lightning`** | **Verified locally:** `~/.omniroute/README.md` runs `omniroute@3.8.54` on `localhost:20128` with dual NVIDIA NIM keys and live `nvidia/nvidia/nemotron-3.5-lightning-30b-a3b` | **[A]** local presence | Exact `40–60 MB` RAM and `9Router` integrating `rtk`+Caveman unverified offline (**[C]**) |
| **T9** | **Open-weight benchmark table** (`DeepSeek V4.1 Flash` 90.6% Terminal-Bench, `GLM-5.3-Flash` 84.3%, `Nemotron 3.5 Super VL` 81.2% BFCL, `Qwen 2.5 Coder 32B` 41.2%, `DeepSeek-R1` 49.2%) | Not verifiable offline; `Claude 3.7 Sonnet` mention in §Subagent clashes with late-2026 model framing; `9Router` + multiple arXiv IDs (`2604.21816`, `2610.29057`, `2606.22417v1`, `2602.18764v2`, `2603.20313`) unchecked | **[C]** / **[X]** | Treat model rankings as perishable snapshots; run private evals |
| **T10** | **Local `mapping-results/` accuracy for token/context repos** | Found major omissions in `mapping-results/by-repo/` for `MemGPT` (stripped 9-doc landing page, zero compaction code!), `superpowers` (no `Stop` hook, `SessionStart` only), `claude-code` (omits `mods/`), `OpenHands` (Canvas frontend, no Python condenser core), `ponytail`, `gstack`, `agent-skills` | **[A]** direct inspection | Documented in `10-cross-reference-local-repos.md` |

---

## 3. Summary Verdict on the Report's Evidentiary Quality

The **architectural prescriptions** (ignore hygiene, static prompt-cache prefixes, locate-before-reading, bounded lossless CLI filtering, `CONTEXT_LEDGER.md` anchoring, lazy MCP schemas, clean orchestrator / isolated subagents, deterministic pre-commit gates) hold up strongly under offline verification (**[A]**/**[B]**). By contrast, **blanket reduction percentages (`60%–90%`) and open-weight leaderboard cells** are consistently overstated or unverified relative to real mixed telemetry (`39.6%` local `rtk gain`; `6.65x` vs `63x` in `code-review-graph`). Adopt the **architecture and deterministic checks**; calibrate all savings forecasts with local measurement.

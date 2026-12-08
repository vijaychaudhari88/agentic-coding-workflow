# 11 · Critical Analysis & Source Register

**Purpose:** separate what holds architecturally from marketing/unverified claims, reconcile tensions with [`../universal-agentic-sdlc-workflows/`](../universal-agentic-sdlc-workflows/README.md), and inventory all 52 `Works cited` entries from the canonical PDF.

---

## 1. Critical Assessment of the Report

### What Holds Strongly
1. **Systems architecture over prompt golf:** Moving token savings into ignore rules, static prompt-cache prefixes, CLI output filters, AST indexes, subagent isolation, and zero-token hooks works reliably and compounds across turns.
2. **Naming the "Local Metric Trap":** Stripping critical stack traces or types to save a few hundred input tokens triggers expensive multi-turn failure loops.
3. **Cache TTL awareness:** Modeling 5-minute (`1.25×`) vs 1-hour (`2.0×`) writes exposes why paused human-in-the-loop loops and per-turn model switching lose money.
4. **Slop-debt defense:** Anticipating that token-constrained or smaller models emit stubs and delete tests — and blocking that deterministically outside the LLM — is essential.

### Weaknesses, Overclaims & Tensions Found
1. **Headline % savings outrun real mixed workloads:** The PDF claims 50%–90% total task reduction and 60%–90% for `rtk`; locally, `rtk gain` measured **39.6%** across 1,432 commands (`rtk grep` = 38.4%), and `code-review-graph`'s `~63x` drops to **`6.65x`** against grep+top-3 files (and `<1x` on small single-file commits).
2. **Dynamic MCP loading vs prefix-cache stability:** Section "Model Context Protocol" advocates loading schemas dynamically on demand, while Section "Prompt Caching Topology" warns that altering tool schemas mid-session invalidates the prefix cache. The resolution (observed in `jcodemunch` and `agy-fast`/`call_mcp_tool`) is keeping top-level tool definitions **fixed** and placing discovered schemas into ephemeral tool outputs.
3. **Model-table anachronisms & unverifiable scores:** Mixing `Claude 3.7 Sonnet` alongside late-2026 models (`DeepSeek V4.1 Flash`, `GLM-5.3-Flash`, `Nemotron 3.5`) and quoting benchmark percentages from Reddit/blog/unverified arXiv URLs (`[C]`/`[X]`) should not drive model selection without a private evaluation.
4. **Prompt vs code gaps in local tools:** Auditing `temp_repos/` shows several celebrated guardrails (`superpowers`, `ponytail` prose) are prompt-level unless paired with real executable hooks (`gstack`, `agent-skills/references/floor-guard.md`, or our [`scripts/stub-audit.py`](../../scripts/stub-audit.py)).
5. **Alignment with `universal-agentic-sdlc-workflows`:** Combining both studies gives a coherent two-axis design: **gates + portability** (SDLC study) + **cache stability + noise pruning + context ledger** (Token Optimization study), resolving the tension in SDLC `08-model-routing-cost.md` by enforcing **per-thread/subagent** routing rather than per-turn routing.

---

## 2. Source Register (All 52 `Works cited` from Canonical PDF)

*Note: Offline audit mode (**A3**) — URLs were classified by source domain/type and NOT fetched online. Tier definitions match `research-study/universal-agentic-sdlc-workflows/14-source-register.md`: **A** primary docs/repos/standards, **B** preprints/reputable technical analyses, **C** blogs/SEO/vendor comparisons, **D** forums/anecdotes, **X** internal upload reference or unverifiable.*

### Primary Docs, Official Repositories & Model Cards (13)
| # | Citation | Domain / Host | Tier |
|---|---|---|---|
| 9 | Repository map - Aider | `aider.chat/docs/repomap.html` | **A** (verified against `temp_repos/aider`) |
| 15 | `rtk-ai/rtk`: CLI proxy | `github.com/rtk-ai/rtk` | **A** (verified via local `rtk 1.3.0`) |
| 18 | Prompt caching \| OpenAI API | `developers.openai.com` | **A** |
| 19 | Prompt caching - Claude Platform Docs | `platform.claude.com` | **A** |
| 23 | Four Amazon Bedrock inference choices that affect cost | `aws.amazon.com/blogs` | **A** |
| 26 | Building a better repository map with tree sitter | `aider.chat/2023/10/22/repomap.html` | **A** (verified against `temp_repos/aider`) |
| 27 | `mackenney/repo-mapper` | `github.com/mackenney/repo-mapper` | **A** |
| 30 | PageRank Repo Map — `NousResearch/hermes-agent#535` | `github.com` | **B** |
| 36 | `rtk` installation docs | `github.com/rtk-ai/rtk` | **A** |
| 37 | `rtk/CLAUDE.md` | `github.com/rtk-ai/rtk` | **A** |
| 50 | GLM-5.3: Frontier Coding with Emergent Cyber Capabilities | `z.ai/blog/glm-5.3` | **A** / **C** (vendor release post; unchecked) |
| 51 | `deepseek-ai/DeepSeek-V4.1-Flash` | `huggingface.co` | **A** / **C** (model card; unchecked) |
| 1 | `Agentic coding` (`uploaded:Agentic coding`) | Internal upload artifact | **X** (non-reproducible external reference) |

### arXiv Preprints (5 — Unverified Offline)
| # | Citation | Identifier | Tier |
|---|---|---|---|
| 10 | Tool Attention Is All You Need: Dynamic Tool Gating and Lazy | `arxiv.org/abs/2604.21816` | **B** (unchecked offline) |
| 12 | Does Every Instance Count Equally? Order Effects in LLM Multi | `arxiv.org/pdf/2610.29057` | **B** (unchecked offline) |
| 31 | Code Isn't Memory: A Structural Codebase Index Inside a ... | `arxiv.org/html/2606.22417v1` | **B** (unchecked offline) |
| 44 | The Convergence of Schema-Guided Dialogue Systems and ... | `arxiv.org/html/2602.18764v2` | **B** (unchecked offline) |
| 45 | Semantic Tool Discovery for Large Language Models | `arxiv.org/abs/2603.20313` | **B** (unchecked offline) |

### Technical Blogs, Vendor Comparisons, Wikis & Directories (32)
| # | Topic Group | Citations (# and host) | Tier |
|---|---|---|---|
| 2–8 | Long-context & coding comparisons | #2 (`codegen.com`), #3 (`vanja.io`), #4 (`prompt20.com`), #5 (`niello.ai`), #6 (`understandingdata.com`), #7 (`hexaware.com`), #8 (`local-ai-zone.github.io`) | **C** |
| 11, 13–14, 16–17, 20–22 | Prompt caching, compaction, RTK/Caveman | #11 (`futureagi.com`), #13 (`ai-tldr.dev`), #14 (`compresr.ai`), #16 (`caveman.so`), #17 (`ai.miraheze.org`), #20 (`dev.to`), #21 (`tensormesh.ai`), #22 (`technspire.com`) | **C** |
| 24–25, 28–29, 32–35 | Repo mapping, Gortex, cost reduction | #24 (`fast.io`), #25 (`jcodemunch.com`), #28 (`mcpservers.org`), #29 (`anishgandhi.com`), #32 (`aiflowlearn.net`), #33 (`dev.to`), #34 (`qaskills.sh`), #35 (`notdiamond.ai`) | **C** |
| 38–43 | Token compression, MCP dynamic loading | #38 (`aridanemartin.dev`), #39 (`ilo-lang.ai`), #40 (`ai-chain.tw`), #41 (`harpaljadeja.com`), #42 (`techcommunity.microsoft.com`), #43 (`mcpgate.de`) | **C** |
| 46–47, 52 | Browser A11y vs Playwright & OpenCode free tiers | #46 (`iotdigitaltwinplm.com`), #47 (`playwright.aims-ai.com`), #52 (`sharkly.ai`) | **C** |

### Forums (2)
| # | Citation | Host | Tier |
|---|---|---|---|
| 48 | GLM 5.3 Flash free over Deepseek 4.1 Flash free? | `reddit.com/r/opencode` | **D** |
| 49 | Deepseek V4.1 Flash Free VS GLM 5.3 Free VS Muse Spark 1.3 Free | `reddit.com/r/opencode` | **D** |

**Bibliography mix:** Out of 52 entries, **11** are primary docs/repos/model cards (**9** pure **A** + **2** vendor release/HF entries `#50`–`#51`), **6** are arXiv/technical discussions (**B**, 5 unchecked online), **32** are practitioner/vendor blogs/directories (**C**), **2** are Reddit threads (**D**), and **1** (`#1`) is an unresolvable upload reference (**X**). **35 of 52 (67%)** are Tier C/D/X — reinforcing why local tool verification (`rtk gain`, `OmniRoute`, `temp_repos/`) was essential before adopting any quantitative claim.

# 04 · Research Studies Synthesis

The [`../research-study/`](../research-study/README.md) directory turns two late-2026 PDF research reports into **evidence-graded engineering references**. Rather than accepting vendor headlines or citation counts at face value, both studies extract source text verbatim to `_extract/full.txt`, separate cited assertions from author critique, and tag claims `[A]`/`[B]`/`[C]`/`[X]`.

---

## 1. Study Inventory

| Study Directory | Source Document(s) | Files & Volume | Verification Scope | Core Focus |
|---|---|---|---|---|
| [`universal-agentic-sdlc-workflows/`](../research-study/universal-agentic-sdlc-workflows/README.md) | `Universal Agentic SDLC Workflows.pdf` (`17` pp., `73` refs) | `16` files (`~30,000` words) + `_extract/` | Offline audit of claims (`34`-row evidence register), `7` critical experiments, cross-ref to 28 local repos | **Macro delivery engineering:** 4-layer portability architecture, 8-phase SDLC gate chain, verification vs reward hacking, security sandboxing, DORA-5 + durability measurement, 90-day adoption |
| [`token-economy-optimization/`](../research-study/token-economy-optimization/README.md) | `Agentic Token Optimization Prompt Research (1).pdf` (`11` pp., `52` refs) + `(0)` (`9` pp.) | `12` files (`~8,500` words) + `_extract/full.txt` | **Live offline telemetry & code checks:** `rtk gain` (`1,432` cmds), `OmniRoute 3.8.54`, `browser_mcp` (`18` schemas), `temp_repos/` code inspection + workspace implementation | **Micro runtime & context economics:** Local Metric Trap, prompt-cache topology & TTL math, AST indexing, 50%–60% compaction + `CONTEXT_LEDGER.md`, lazy MCP, A11y browser QA, deterministic zero-stub gates |

---

## 2. Core Findings From Study 1 · Universal Agentic SDLC Workflows

### Core Thesis
1. **AI is an amplifier, not a substitute for platform health:** Adoption lifts throughput and instability together unless tests, CI speed, version control, and review capacity keep up.
2. **Verification — not code generation — is the bottleneck:** Agent PRs are larger (`3×–6×` cited in Popescu et al. **[C]**), review load jumped (`+91%` Faros AI **[C]**), structural debt climbs (GitClear `623M` changes **[B]**: `+81%` duplication, `-70%` refactoring, `+47%` error masking), and developer intuition misreads speedups (METR RCT Jul 2025 **[A]**: measured `+19%` task time while developers believed they were `20%` faster — a `~40`-percentage-point perception gap).
3. **Public benchmarks fail as procurement evidence:** Contamination prompted OpenAI to stop reporting SWE-bench Verified (Feb 2026 **[B]**), and ~`30%` of SWE-bench Pro's public split was found broken (**[B]**). Organizations should build a **private 20-ticket eval** on pinned commits with blind review (`10-measurement.md`).

### Architectural Prescription (Four Portable Layers + Eight Gates)
- **Four-layer AAIF separation (`03-core-architecture.md`):**
  1. **Rules:** `AGENTS.md` (`<200` lines, invariants only) aligned/symlinked with `CLAUDE.md`; personal overrides in git-ignored `CLAUDE.local.md`.
  2. **Procedures:** `SKILL.md` Agent Skills (`<500` lines, progressive disclosure, `name == directory`, space-separated `allowed-tools`, 1-level paths).
  3. **Capabilities:** MCP servers (`Resources`, `Tools`, `Prompts`, plus SEP-2640 `skill://` — noting unresolved skill-vs-policy precedence **[B]**).
  4. **Access:** POSIX shell + `git` + `tmux` + SSH/Tailscale + isolated per-task `git worktrees` so client devices become interchangeable.
- **Eight-phase gate chain (`04-sdlc-eight-phases.md`):** Readiness → Triage & Tiered Spec → Plan → Test-First Implementation (two-strike reset) → 5-Layer Verification → Independent Review (`reviewer model ≠ author model`) → DevSecOps/Sandbox (`read-only` rootfs, egress allowlist, AI-BOM) → Canary & Bounded Agentic SRE.
- **Selective Spec Tiering (`05-spec-driven-development.md`):** Endorses **spec-anchored** specs reconciled via PR deltas (rejecting **spec-as-source**). Even Uvik's single consultancy test (**[C]**, `n=50`, `claude-sonnet-5`) showed OpenSpec helped multi-component features (`42/50` vs `36/50`), while cleanly written prompts beat spec ceremony on bug fixes, refactors, and isolated tests.

### Critical Guardrail (`12-critical-analysis.md`)
- **The Inference Gap:** No study in the report validates the full 8-phase pipeline end-to-end (`Prescription validation = D` on the author's scorecard, vs `A-` for diagnostic accuracy and actionability). Treat the pipeline as a **menu of testable gates** (via experiments `E-1..E-7`) rather than mandatory ceremony.

---

## 3. Core Findings From Study 2 · Token Economy & Context Optimization

### Seven Optimization Pillars & Empirical Calibration
| Pillar | Core Principle | Report Claim | Local Offline Reality / Workspace Verification |
|---|---|---|---|
| **1. Local Metric Trap & CLI Pruning** | Optimize `total_tokens_per_completed_task`, not single-turn brevity; RoPE attention shows middle-context decay (`40%–60%`), favoring lossless noise pruning (`rtk` / head+tail) over destructive `head` cuts. | `rtk` cuts bash tokens `60%–90%` (`<25ms`) | **Verified (`rtk 1.3.0`):** `1,432` commands averaged **`39.6%`** saved (`364.8K → 221.2K`), `289ms` avg; `ls`/`find`/`git commit` hit `91%–99%`, while `339` `rtk grep` calls averaged `38.4%` (**[A]** local). [`scripts/bounded-exec.sh`](../scripts/bounded-exec.sh) preserves `25` head + `60` tail + `$TMPDIR` log. |
| **2. Prompt-Cache Topology** | Keep byte-0 prefixes static (`System Prompt → Tool Schemas → Static Repo Context → Append History → Ephemeral Tails`); 5m writes cost `1.25×` (break-even `>= 1` hit) vs 1h `2.00×` (`>= 2` hits). | Static prefixes save `75%–90%` input prefix cost | Verified via [`../AGENTS.md`](../AGENTS.md) (`<200L` static) vs mutable [`../CONTEXT_LEDGER.md`](../CONTEXT_LEDGER.md). Cross-checked with Bito routing failure (**[C]**). |
| **3. AST Maps & Graph Retrieval** | Replace whole-repo dumps with Tree-sitter symbol maps (`aider`), dependency graphs (`code-review-graph`, `graphify`), and locate-before-reading. | `~63x` graph reduction; `1k–2k` maps | Verified in `temp_repos/aider/aider/repomap.py`; `code-review-graph` drops to **`6.65x`** vs `grep + top-3` (`<1x` on small 1-file commits) and warns `30` tools cost `~8k tokens/turn` (**[A]**). |
| **4. Early Compaction & Ledger** | Compact around **`50%–60%`** utilization; pair observation masking with an anchored 6-invariant ledger (`CONTEXT_LEDGER.md`) to prevent ghost reverts. | `40%–70%` session savings | Deployed at [`../CONTEXT_LEDGER.md`](../CONTEXT_LEDGER.md) and checked deterministically by [`../scripts/stub-audit.py`](../scripts/stub-audit.py). Recoverable `BLOCK_<8hex>` masking verified in `temp_repos/agent-skills`. |
| **5. Lazy MCP & A11y QA** | Avoid injecting dozens of tool schemas per turn; use CDP Accessibility trees + mathematical `browser_eval_js` before screenshots (and delegate bulk PNGs to avoid TTFT cliffs). | `17` browser tools; `90%–95%` A11y cut vs `45k–200k` DOM | Local `~/.gemini/antigravity-cli/mcp/browser_mcp/` holds **`18`** schemas behind `call_mcp_tool`; `jcodemunch` uses static `route`/`menu`/`order` facade (**[A]**). `temp_repos/gstack/browse/` uses `ariaSnapshot()` refs. |
| **6. Subagent Isolation & Routing** | **Clean Orchestrator / Dirty Subagent:** delegate noisy repo exploration/log triage/bulk QA to isolated ephemeral models instead of polluting the main prefix. | `OmniRoute` `40–60 MB`, open-weight tables | `omniroute@3.8.54` (`localhost:20128`) & `Nemotron 3.5 Lightning` verified running locally (**[A]**); open-weight benchmark table (`DeepSeek V4.1 Flash`, `GLM-5.3-Flash`) unverified offline (**[C]/[X]**). |
| **7. Zero-Token Slop Guardrails** | Token scarcity drives stubbing (`TODO`, deleted assertions); move lint/stub/AST/test verification out of prompts into deterministic pre-commit hooks. | Zero-stub + AST + pre-commit enforcement | Active in [`../scripts/stub-audit.py`](../scripts/stub-audit.py), [`.githooks/pre-commit`](../.githooks/pre-commit), and [`../scripts/check-workspace.sh`](../scripts/check-workspace.sh). |

---

## 4. How Both Studies Reconcile Into One Operating Blueprint

Together, the two studies form a clean **macro + micro control system**:

1. **Macro (SDLC Study) provides the *what and when to trust*:** independent verification oracles, worktree isolation, tiered specs, security boundaries, and durability metrics (`DORA-5` rework + `30`-day survival).
2. **Micro (Token Economy Study) provides the *how to run it affordably without degrading reasoning*:** `.ignore` search shields, static byte-0 prompt prefixes, lossless CLI output bounding, anchored `CONTEXT_LEDGER.md` compaction at `50%–60%`, lazy/facade MCP schemas, and deterministic local hooks.
3. **Critical Conflict Resolved (`08-model-routing-cost.md` × `04-prompt-caching-and-routing.md`):** Naive **per-turn** routing breaks prefix caches (`435k` vs `197k` Opus rewrites for a net `9%` cost dip and `-6.2` quality points in Bito's experiment). Reconciling both studies yields one invariant law: **the routing unit must be at least as large as the cache unit** — pin one model per orchestrator thread/phase and route noisy work only to **isolated subagents** (`Clean Orchestrator / Dirty Subagent`).

# 04 · Prompt Caching Topology & Tiered Model Routing

**Pillars covered:** Pillar 2 (*Prompt Caching Topology & Payload Architecture*) + Pillar 6 (*Subagent Isolation & Multi-Model Tiered Routing*).

---

## 1. Static-to-Ephemeral Payload Topology

Prefix caches match byte-identical token prefixes from byte zero onward. Any mutation near the start of the prompt invalidates every downstream token for that turn. Optimal ordering:

```text
[1. System Prompt]           -- Static: core rules, AGENTS.md invariants, zero timestamps
[2. Tool Definitions]        -- Static: fixed JSON schema order (never sort/toggle mid-session)
[3. Static Codebase Context] -- Semi-static: AST repo maps, SPEC.md, architecture invariants
[4. Conversation History]    -- Append-only turns + anchored CONTEXT_LEDGER.md after /compact
[5. Ephemeral Tool Outputs]  -- Mutable: active diffs, bounded terminal output, current query
```

### Hidden Cache-Invalidation Anti-Patterns
1. **Dynamic timestamps or session counters in system instructions** — forces a fresh cache write on every single turn.
2. **Reordering or lazily toggling MCP schemas inside the static prefix** — if dynamic tool schemas are inserted *before* history, they bust the prefix cache; keep a small static front-door router (like `jcodemunch`'s `route`/`menu`/`order`) or inject fetched schemas only into the ephemeral tail.
3. **Editing earlier messages instead of appending** (e.g., naive sliding-window truncation that drops turn 2 from the top) — shifts all token offsets and triggers a full prefix rewrite.
4. **Mid-thread model switching** — the cache key includes the model ID (see §3).

## 2. Prompt-Cache TTL Economics (2026 Pricing Mechanics)

The report notes major providers lowered default ephemeral cache TTLs from 60 minutes to **5 minutes**, shifting break-even math:

| Cache Operation | Cost Multiplier | TTL | Algebraic Break-Even vs Uncached (`1.00×`) |
|---|---|---|---|
| **5-Minute Write** | `1.25×` base input | 5 min | `1.25 + 0.10k <= 1 + k` -> `k >= 0.28` -> **>= 1 read** within 5 min (**[B]** math, **[C]** rates) |
| **1-Hour Write** | `2.00×` base input | 1 hour | `2.00 + 0.10k <= 1 + k` -> `k >= 1.11` -> **>= 2 reads** within 1 hour (3 total calls) |
| **Cache Read (Hit)** | `0.10×` (or `0.025×` on select models) | Refreshes TTL | ~90%–97.5% discount on static prefix tokens per hit |

**When caching loses money:** on a 20,000-token prefix, if a human review pause or local build exceeds 5 minutes, the 5-minute cache expires (`0` reads) and the next turn pays `1.25×` again — **25% more expensive than disabling caching**. Mitigations:
1. **Keep-Alive Ping Pattern:** lightweight ping every ~4 minutes during long builds or human gates (must verify provider does not bill high minimum output tokens).
2. **Explicit 1-Hour TTL:** pay `2.00×` upfront when a task has >= 3 turns spread across 5–60 minutes.
3. **Batch Processing Alignment:** run parallel workers sharing identical prefix blocks simultaneously.

## 3. Clean Orchestrator / Dirty Subagent & Routing Reconciliation

Cross-checking this report with [`../universal-agentic-sdlc-workflows/08-model-routing-cost.md`](../universal-agentic-sdlc-workflows/08-model-routing-cost.md) yields one governing law:
> **The routing unit must be at least as large as the cache unit.**

- **Naive per-turn routing loses:** Bito's Nov 2026 experiment (cited in the sibling study **[C]**) routed turns between Opus and DeepSeek V4.1 Flash, yielding only **9% cost savings** (`$16.68` vs `$18.38`) while losing **6.2 quality points** (`80.7%` vs `86.9%`) and **more than doubling cache rewrites** (`435k` vs `197k`).
- **Correct topology — Clean Orchestrator / Dirty Subagent:** the Orchestrator stays pinned to one model with a clean, cached prefix and `CONTEXT_LEDGER.md`. Noisy sub-tasks (20-file searches, raw log triage, image/PDF audits) run in **ephemeral subagents** backed by fast/low-cost models, returning only structured `path:line` summaries.

## 4. Local Gateways & Open-Weight Models (Offline Check)

| Component | Report Description | Offline Verification in This Environment | Grade |
|---|---|---|---|
| **OmniRoute** | 40–60 MB RAM, single-port, Closed/Open/Half-Open circuit breakers, key pooling, Termux-friendly | **Verified locally:** `omniroute@3.8.54` at `~/.omniroute/` on `http://localhost:20128/v1`, SQLite + Android Termux patches, dual NVIDIA NIM key pool (`main`, `main-2`), autostart via `~/.zshenv` | **[A]** local |
| **9Router** | Integrates `rtk` + Caveman into routing pipeline; drains expiring paid quota before free tiers | Not present locally; claim of built-in `rtk` + Caveman pipeline integration unverified offline | **[C]** |
| **FreeLLMAPI** | Multi-factor scoring (`auto:smart`, `auto:fast`), heavier dual-port Node architecture | Not present locally | **[C]** |
| **Nemotron 3.5 Lightning** | 262k context, `<22%` SWE-bench, ephemeral subagent for diffs/lint/test triage | Model ID **verified live** in `~/.omniroute/README.md` (`nvidia/nvidia/nemotron-3.5-lightning-30b-a3b`); benchmark % unverified offline | **[B]** existence / **[C]** score |
| **DeepSeek V4.1 Flash / GLM-5.3-Flash / Nemotron 3.5 Super VL / Qwen 2.5 Coder 32B / DeepSeek-R1** | 90.6% Terminal-Bench (`V4.1 Flash`), 84.3% Terminal-Bench (`GLM-5.3`), 81.2% BFCL (`Super VL`), 41.2%/49.2% SWE-bench | `DeepSeek V4.1 Flash` and `GLM 5.x` appear in sibling late-2026 study; exact benchmark percentages & free-tier 403 notes not independently verified offline (`Claude 3.7 Sonnet` mention in §Subagent is dated relative to late-2026 framing) | **[C]** / **[X]** |

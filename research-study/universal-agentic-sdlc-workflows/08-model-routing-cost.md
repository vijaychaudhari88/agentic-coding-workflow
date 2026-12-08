# 08 · Model Routing, Prompt Caches, and Cost

**Source pages:** 9–10
**Purpose:** explain the report's most counter-intuitive finding — that naive model routing can lose
money and quality at the same time — and derive a routing policy that respects cache architecture.

---

## 1. The mechanism in one paragraph

Frontier model providers cache the **processed prefix** of a conversation. On the next request, if
the prefix is byte-identical and the cache has not expired, the provider reuses the stored attention
state instead of re-reading the tokens. Cache **reads** are cheap; cache **writes** cost more than
ordinary input tokens; the cache has a short TTL (minutes). The consequence for routing is brutal:
**the cache key includes the model.** Switch models mid-thread and the new model must prefill the
entire conversation from scratch. Switch back and the original cache may already have expired. A
router that alternates models per turn therefore pays the prefill cost repeatedly — the exact cost
it was trying to avoid.

## 2. The experiment

**Bito, November 2026** [E34]. A standard per-request **LiteLLM classifier** routed "hard" turns to
**Claude Opus 5.5** and "easy" turns to **DeepSeek V4.1 Flash**.

| Metric | Result |
|---|---|
| Session cost | **$16.68 vs $18.38** — a **9%** saving |
| Quality | **80.7% vs 86.9%** — a **6.2-point** loss |
| Cache tokens rewritten by Opus | **435,000** vs **197,000** in the unrouted baseline |

**Reading it:** every time the router sent a turn back to Opus, Opus had to re-prefill a context it
had already processed. The cache writes more than doubled. The 9% saving is what survived after that
penalty — and it was bought with a quality drop, presumably because some hard turns were
misclassified as easy.

**The generalisable lesson:** *the routing unit must be at least as large as the cache unit.* If the
cache is per-thread, routing must be per-thread.

## 3. Three routing patterns

| Pattern | Assignment | Reported economics | Escalation trigger | Verdict |
|---|---|---|---|---|
| **Naive per-turn gateway** | Classifier splits turns between a frontier and a cheap model | **9% saving, −6.2 quality**, cache thrashing | — | **Avoid** in multi-turn threads |
| **Cache-aware / phase-based** | One model per SDLC phase or per thread; switch only at a clean boundary | Vendor reports **44–93% saving**, **78.5–84.2%** quality (not independently verified) [E35] | Repeated edit loops, failed test reproduction, security paths, budget exhaustion | **Preferred** |
| **Hybrid local-to-cloud** | 14B–24B local models for ~**80%** of routine edits; frontier cloud via MCP for the hardest **10–20%** | Zero marginal API cost, low latency (practitioner reports) [E36] | Multi-file bugs, architecture, security | **Good for cost-sensitive teams with hardware** |

The 44–93% range is suspiciously wide. A range that broad usually means "it depends on the workload,
and we picked the best and worst cases" — treat it as evidence that the *approach* can save money,
not as a forecast.

## 4. What local hardware buys

| Configuration | Models | VRAM | Role |
|---|---|---|---|
| Entry | Codestral 22B | 12 GB | Inline edits, single-file generation |
| Mid | Qwen2.5-Coder 14B (coder) + DeepSeek-R1 14B (critic) | 16 GB | Generate-and-critique loop on routine work |
| Upper | Devstral Small 2 24B | 24 GB | Agentic edits across a few files |

**The honest trade-off:** local models are free per token but cost engineering time. They are worth
it when (a) the work is routine, (b) data cannot leave the building, or (c) API quotas are the
binding constraint. They are not worth it for architecture, security review, or debugging a novel
failure — which is exactly where the 10–20% escalation budget goes.

## 5. A phase-aware routing policy (my synthesis)

The report gives patterns; it does not give a per-phase policy. This is the one I would run:

| Phase | Model tier | Why | Cache behaviour |
|---|---|---|---|
| 1 Readiness | None / cheap | Documentation and file curation | — |
| 2 Triage | Cheap or local | Classification, dedupe, summarisation | Stateless, routing is free |
| 2 Spec interview | **Frontier** | Elicitation quality determines everything downstream | One thread, one model |
| 3 Plan | **Frontier** | Architecture is where errors are most expensive | One thread, one model |
| 4 Implement | Mid-tier or local | Bulk code generation against tests | **Pin one model per thread** |
| 5 Verify | Deterministic first; cheap model only to triage failures | The oracle is code, not a model | — |
| 6 Review | **Frontier, different family from author** | Independence + strongest reasoning | Separate short thread |
| 7 Security triage | Frontier for exploitability; cheap for dedupe | Reachability reasoning is hard | — |
| 8 SRE | Frontier, gated | Causal reasoning over telemetry | One thread per incident |

**Rules that follow from the cache mechanics:**

1. **One model per thread.** If you must switch, switch at a phase boundary and start a fresh
   session — you were going to `/clear` anyway.
2. **Never alternate mid-thread.** This is the specific failure Bito measured.
3. **Batch by model, not by turn.** Queue all the cheap work, then all the frontier work.
4. **Keep the prefix stable.** A system prompt that changes every turn invalidates the cache; so does
   editing earlier messages instead of appending.
5. **Measure cache hit rate**, not just tokens. A 90% hit rate is the difference between a $17
   session and a $40 one.

## 6. Cost per durable outcome

Token cost is the wrong unit. The report's measurement section implies the right one:

```
cost per durable outcome =
    (model + infra + tooling costs
     + reviewer hours × loaded rate
     + rework hours × loaded rate)
    ─────────────────────────────────────────
    merged PRs still present at 30 days
```

Why the denominator matters: a cheap model that produces code which is rewritten within a month is
more expensive than an expensive model that does not. Larridin's turnover numbers (12–18% vs 4–6%
at 30 days) [E12] mean the denominator can differ by 2–3× between workflows.

**Worked illustration** (hypothetical, to show the shape):

| | Cheap routing | Frontier + review |
|---|---|---|
| Model cost per ticket | $2 | $6 |
| Review hours per ticket | 3.0 | 1.5 |
| Rework share | 30% | 10% |
| Durable outcome cost | high | **lower** |

The numbers are invented; the structure is the point. Optimising the numerator alone is how teams
conclude that AI is cheap while their review queue grows.

## 7. What I take from this section

1. **Cache architecture is a first-class constraint on routing**, not an implementation detail. This
   is the most useful technical insight in the report.
2. **Routing granularity should match work granularity.** Phase-level routing is natural because
   phases already have context boundaries.
3. **Quality loss from misrouting is asymmetric.** A cheap model on a hard turn doesn't just produce
   worse code; it produces code that consumes review time and may pass weak tests.
4. **Cross-family review is a routing decision with a quality payoff.** Sending the diff to a
   different vendor's model is both an independence control and a cache-friendly boundary.
5. **Vendor routing benchmarks are unverified.** The report says so explicitly about its own source
   [E35]. Run a private evaluation before believing a savings claim.
6. **Local models are a data-residency tool as much as a cost tool.** That framing survives model
   price changes better than "cheaper inference".

## 8. Open questions

- Does the cache penalty apply equally across providers, or do some cache by content hash rather than
  prefix (which would make routing cheaper)?
- What is the real quality delta of phase-level routing versus a single frontier model, measured on a
  private eval?
- How much does a mid-thread `/clear` cost in lost context versus a model switch in lost cache?
- Do local 24B models close the gap on test-first edits within a year, making the 80/20 split
  obsolete?
- Can a router be made cache-aware by construction — i.e. route only at token boundaries where the
  prefix is shared?

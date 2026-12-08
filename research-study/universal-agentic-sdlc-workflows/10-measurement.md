# 10 · Measurement Stack

**Source pages:** 14–15
**Purpose:** replace vanity metrics with a three-layer instrument that detects instability before it
reaches customers — and design the private evaluation that makes tool decisions defensible.

---

## 1. Why the obvious metrics are wrong

| Vanity metric | What it rewards | What it hides | Failure it causes |
|---|---|---|---|
| Lines generated | Verbosity | Duplication (+81%) | Bloat, review load |
| PRs opened | Throughput | Merge quality | Queue growth, rubber-stamping |
| Agents launched | Activity | Useful output | Parallel thrash |
| Tokens consumed | Spend | Cost per outcome | Budget without value |
| "Tests passing" | Green dashboards | Weak assertions | Reward hacking |
| Self-reported speedup | Enthusiasm | Measured slowdown (METR +19%) | Misallocated investment |

The report's instruction is blunt: measuring these *"rewards code bloat and clogs review queues."*
Goodhart's law applies with unusual force because the agent optimises whatever signal is visible.

## 2. Layer 1 — DORA five (delivery baseline)

| Metric | Definition | What it detects | Cadence |
|---|---|---|---|
| **Change lead time** | Commit → production | Queueing, review delay | Weekly |
| **Deployment frequency** | Deploys per period | Batch size, flow | Weekly |
| **Failed deployment recovery time** | Incident → restored | Rollback readiness | Per incident |
| **Change fail rate** | Deploys causing impairment | Quality of change | Weekly |
| **Deployment rework rate** ★ | Share of unplanned deploys caused by production incidents | **AI-induced instability** | Weekly |

★ New in DORA's March 2026 analysis [E6]. The report calls it *"the primary early-warning indicator
of unchecked AI instability."* The logic: rework rises before change-fail rate does, because teams
patch forward instead of declaring an incident. It is a leading indicator wearing a lagging
indicator's clothes.

**How to instrument it:** tag every deploy with its cause (`planned`, `hotfix`, `rollback`,
`rework`). Without that tag, rework rate is uncomputable. Most teams discover they cannot measure it
on day one — which is itself the finding.

## 3. Layer 2 — SPACE + durability (the human and codebase view)

| Signal | Metric | Source | Why |
|---|---|---|---|
| **Review latency** | p50/p95 time to first review | VCS | The binding constraint on throughput |
| **Developer trust** | % who trust only when they can verify | Survey | 48% baseline [E8] |
| **Sustained attention** | Out-of-hours commits | VCS | **+19.6%** reported [E9]; burnout proxy |
| **PR outcome** | Landed / dropped / reverted ratio | VCS | Quality of agent output |
| **Duplication** | 5+ line repeated blocks per M lines | Code analysis | **+81%** trend [E10] |
| **Refactoring** | % changed lines that are moves/extractions | Code analysis | **3.8%** baseline [E11] |
| **Error masking** | Catch-without-handling count | Static analysis | **+47%** [E11] |
| **Code turnover** | Lines rewritten/removed within 30 and 90 days | Code analysis | 12–18% vs 4–6% [E12] |

### Code turnover: the metric worth arguing about

Larridin's vendor framework sets targets [E12]:

| Target | Threshold |
|---|---|
| 30-day AI code turnover | **< 15%** |
| 90-day AI code turnover | **< 22%** |
| AI-to-human turnover ratio | **< 1.5×** |

**Why it works:** it measures durability directly. Code that survives 30 days was probably right;
code rewritten within a week was probably generated to satisfy a test.

**How it can be gamed:** don't touch old code and turnover falls. Pair it with the **refactoring
share** and **long-term update rate** (which fell 74% [E11]) so that neglect is visible. A codebase
that is never updated has low turnover and high risk.

## 4. Layer 3 — Cost per durable outcome

```
cost per durable outcome =
    (model + infra + tooling
     + review hours × loaded rate
     + rework hours × loaded rate)
    ─────────────────────────────────────
    merged PRs still present at 30 days
```

This is the only metric that compares routing strategies fairly, because it forces the review and
rework costs into the numerator and the durability into the denominator. See `08` §6 for the worked
shape.

## 5. The private 20-ticket evaluation

The report's answer to contaminated public benchmarks: build your own.

**Design requirements**

| Element | Specification | Why |
|---|---|---|
| **Size** | 20 tickets | Small enough to run quarterly, large enough to see a signal |
| **Composition** | Closed bugs, features, refactors, **vague tickets** | Mirrors real work; the vague ones test elicitation |
| **Fixed starting commits** | Each ticket pinned to a commit | Reproducibility across tools and time |
| **Blind review** | Reviewer does not know which tool produced the diff | Removes allegiance bias |
| **Explicit checklist** | Correctness, tests, scope, security, maintainability | Turns taste into a score |
| **Senior merge verdict** | Would you merge this? | The outcome that matters |
| **Co-primary metrics** | Merge verdict **and** review minutes | Prevents "merged but cost 3 hours of review" |

**Scoring sheet (my template)**

| Ticket | Tool | Merged? (Y/N) | Review min | Tests added | Scope creep | Security flags | Maintainability (1–5) | Notes |
|---|---|---|---|---|---|---|---|---|

**Minimum detectable effect:** with 20 paired tickets, only large differences are detectable. That is
acceptable for *eliminating* tools, not for crowning winners. Run it to find the tool that is clearly
worse, then choose among the survivors on portability and cost.

## 6. Dashboard specification

| Panel | Metrics | Audience | Cadence | Owner |
|---|---|---|---|---|
| **Flow** | Lead time, deploy freq, PR size, review latency | Eng leadership | Weekly | Platform |
| **Stability** | Change fail rate, recovery time, **rework rate** | SRE + leadership | Weekly | SRE |
| **Durability** | Turnover 30/90d, duplication, refactor share, error masking | Tech leads | Monthly | Platform |
| **Trust** | Survey: trust, verification burden, out-of-hours | Leadership | Quarterly | Eng manager |
| **Economics** | Cost per durable outcome, cache hit rate, tokens/ticket | Finance + platform | Monthly | Platform |
| **Quality of agent work** | Landed/dropped/reverted, hack detections, mutation score | Tech leads | Monthly | QA / security |

**Design rules**

1. **Every panel has an owner and a decision it informs.** Otherwise it is decoration.
2. **Never rank individuals on these.** Ranking on review latency produces superficial reviews.
3. **Show trends, not snapshots.** A single week is noise.
4. **Pair every efficiency metric with a quality metric.** Lead time with rework rate; PRs with
   turnover.

## 7. Targets and thresholds (starter set)

| Metric | Green | Amber | Red |
|---|---|---|---|
| Deployment rework rate | < 5% | 5–10% | > 10% |
| 30-day AI code turnover | < 15% | 15–22% | > 22% |
| AI:human turnover ratio | < 1.5× | 1.5–2.0× | > 2.0× |
| Review latency p95 | < 1 business day | 1–2 days | > 2 days |
| Agent PR size (p90) | < 400 lines | 400–800 | > 800 |
| Mutation score (changed files) | > 70% | 50–70% | < 50% |
| Trust "verify easily" | > 60% | 40–60% | < 40% |

These are **starting points**, not benchmarks. The report gives thresholds only for turnover (from a
vendor); the rest are engineering judgment and should be calibrated against your own baseline before
they are used to judge anyone.

## 8. What I take from this section

1. **Measure the denominator.** Anyone can generate code; the question is what survives 30 days.
2. **Rework rate is the sleeper metric.** It is the earliest observable sign that AI velocity is
   borrowed rather than earned.
3. **Review latency is a leading indicator of quality collapse.** When it rises, reviewers skim, and
   when they skim, the five-layer defence degrades to layer 1.
4. **The private eval is a governance instrument, not a benchmark.** Its value is that it is yours,
   reproducible, and immune to contamination.
5. **Pair every speed metric with a durability metric** or the dashboard will optimise you into the
   exact failure the report documents.

## 9. Open questions

- What is the measurement error on code turnover for small teams? (A few large PRs can dominate.)
- Does rework rate actually lead change-fail rate, or are they the same signal with different lags?
- How do you attribute a turnover increase to AI when the team also changed process?
- What sample size is needed for the 20-ticket eval to detect a 10-point merge-rate difference?
- Can trust be measured behaviourally (e.g., edit rate after accepting a suggestion) instead of by
  survey?

# 05 · Spec-Driven Development, Decoded

**Source pages:** 8–9
**Purpose:** work out what the report actually recommends about specifications — and why the
recommendation is narrower than the phrase "spec-driven" suggests.

---

## 1. The claim being made

The report's position is not "always write a spec". It is:

> Specifications pay off on **multi-component features and data pipelines**, and **do not pay off**
> on bug-fix, refactor, or test-writing tickets, where clean ticket prompts outperformed ceremony.
> [E18]

That is a claim about **where uncertainty lives**. A bug fix has a known failure and a known
surface; the uncertainty is small and local. A multi-component feature has unknown interfaces,
unknown data shapes, and unknown interactions; the uncertainty is large and structural. A spec is a
device for converting structural uncertainty into checkable statements — so it pays exactly where
that uncertainty exists.

The report also endorses a specific *kind* of spec: **spec-anchored**, not spec-as-source.

## 2. Böckeler's three tiers

| Tier | What it means | Source of truth | Evidence in the report | Verdict |
|---|---|---|---|---|
| **Spec-first** | Write a spec before coding, then let it go | Code | Not directly evaluated | Acceptable, low discipline |
| **Spec-anchored** | A **living spec** is reconciled with code through **PR deltas**; code remains authoritative | Code, with spec as constraint | **OpenSpec: 42/50 merges** — best overall [E17] | **Recommended** |
| **Spec-as-source** | Spec is the source; manual code edits are forbidden; code is generated | Spec | "Proven brittle enough that early pioneer **Tessl pivoted** toward skill and context enablement" [E20] | Rejected |

**Why spec-as-source fails.** Two artefacts claim to be authoritative. Every change must be
expressed twice — once in the spec, once in the generated code — and any divergence becomes a
reconciliation problem with no ground truth. The report's Tessl anecdote is weak evidence (one
company, one pivot), but the mechanism is sound: **code is the highest-fidelity description of
behaviour that exists**, because it is the thing that runs.

**Why spec-anchored works.** The spec is an *oracle and a constraint*, not a second implementation.
It states intent and acceptance; the code states mechanism. PR deltas keep them from drifting apart
without demanding that anyone write code by hand in a spec language.

## 3. The benchmark, in full

**Design (as reported):** Uvik Software, 2026, 50 production Python tickets, five workflows, one
model (`claude-sonnet-5`), blind senior review.

| Workflow | Result | Cost | Best fit | Main risk |
|---|---|---|---|---|
| **OpenSpec** (Fission AI, MIT, ~72.7k stars) | **42/50 merged** (highest) | — | Brownfield codebases; conflict-free parallel changes | Learning the `specs/` vs `changes/` split |
| **GitHub Spec Kit** (MIT, ~142k stars, 30+ agents) | "Tested; heavier multi-step flow slower on small tickets" | — | Greenfield multi-feature apps; regulated traceability | Sequential IDs collide in parallel work |
| **AWS Kiro** (VS Code IDE + CLI 3.0, Claude/Bedrock) | "Lowest cost per merged ticket" | **$2.35** | AWS-native teams wanting built-in requirements trace | IDE lock-in; higher credit burn |
| **BMAD** (open-source multi-agent, ~54.4k stars) | "Tested in full 5-arm comparison" | — | Teams wanting structured multi-persona orchestration | Highest coordination overhead |
| **No-spec control** | **36/50 merged** | — | Clear bug fixes, isolated refactors, test additions | Drift on cross-cutting features |

**What the table does not tell you** — and this matters:

- Only **two** of the five arms have published outcome counts (42 and 36). Spec Kit, Kiro, and BMAD
  are described qualitatively. The "5-arm comparison" is not fully reported.
- **n = 50**, one language, one model, one codebase family, one review panel. Confidence intervals
  are not given; with 50 tickets, a 42-vs-36 difference (84% vs 72%) is suggestive but not
  decisive.
- "Merged" is a proxy for success. It does not capture review time, defect escape, or 30-day
  turnover — the metrics the report itself says matter most.
- Blinding of the senior reviewers is not described.

So: the benchmark is **directional evidence for tiering**, not proof that OpenSpec is the best tool.

## 4. Writing criteria that can fail

Two notations are endorsed:

**Given/When/Then**

```
Given a user with an expired session
When they request /api/orders
Then the response is 401 with code SESSION_EXPIRED
And no order data appears in the body
```

**EARS** (Easy Approach to Requirements Syntax, used by Kiro) [E19]:

```
WHEN [condition] THE SYSTEM SHALL [behavior]
```

Example: `WHEN a payment webhook arrives twice with the same idempotency key THE SYSTEM SHALL
return 200 and SHALL NOT create a second charge.`

**Why notation matters at all:** a criterion in EARS or GWT maps almost mechanically to a test case.
That is the whole point — the spec's job is to **generate the oracle**. If a criterion cannot be
converted into an assertion, it is decoration.

**My rubric for a usable criterion:**

| Test | Question | Fail example |
|---|---|---|
| **Falsifiable** | Can I name the observation that would prove it false? | "should be robust" |
| **Observable** | Is the evidence external to the implementation? | "internally consistent" |
| **Bounded** | Is the scope one component or one interaction? | "the system handles payments" |
| **Deterministic** | Same input → same verdict? | "feels fast" |
| **Traceable** | Does it have an ID a test can reference? | Prose paragraph |

## 5. The Interviewer Pattern

For complex features, the report recommends Anthropic's pattern: **the agent interviews the
developer until requirements are unambiguous**, then drafts a spec readable in one sitting.

Why it works: the developer holds tacit context that the ticket does not. An agent that *asks* can
extract it; an agent that *assumes* invents it. The output constraint — "readable in one sitting" —
is a quality gate disguised as a formatting rule: if the spec cannot be read in one pass, the
requirements are not yet understood.

**Practical shape:**

1. Agent asks one question at a time, prioritising questions whose answers change the design.
2. Agent restates answers as criteria and asks for confirmation.
3. Agent drafts the spec with explicit **open questions** and **non-goals**.
4. Human approves or sends back to step 1.

**Failure mode:** the interviewer becomes an interrogation (40 questions, no progress). Cap it —
the report's own guidance implies a compact artefact, so if it takes more than a couple of rounds,
the feature probably needs a design spike instead.

## 6. Spec drift and reconciliation

The living-spec discipline is the part teams skip. OpenSpec's structure encodes it:

```
openspec/
├── specs/            # current agreed behaviour — the contract
└── changes/          # proposals in flight
    └── add-idempotency/
        ├── proposal.md
        ├── tasks.md
        └── specs/    # delta specs
```

- A change starts as a **proposal** plus **delta specs** (what changes relative to `specs/`).
- Implementation follows `tasks.md`.
- On merge, the delta is **archived into `specs/`** — the contract is updated in the same PR.

**Why PR deltas rather than a separate spec repository:** the spec update travels with the code
change and is reviewed by the same people at the same time. A separate repo guarantees drift,
because nothing forces the two to move together.

**The metric nobody tracks:** *spec drift rate* — the share of merged PRs whose behavioural change
is not reflected in a spec delta. If it is not measured, the living spec dies quietly within a
quarter.

## 7. Decision matrix (my synthesis)

Use three questions, in order:

| Question | If yes | If no |
|---|---|---|
| **1. Does the work cross more than one component or data boundary?** | Spec it (OpenSpec for brownfield, Spec Kit for greenfield) | Continue |
| **2. Is the requirement ambiguous enough that two engineers would build different things?** | Interview first, then a short spec | Continue |
| **3. Is the blast radius high (payments, auth, data migration, public API)?** | Spec it regardless of size | No spec — ticket + failing test |

| Work type | Spec? | Why |
|---|---|---|
| Multi-component feature | **Yes** | Interface and data-shape uncertainty |
| Data pipeline / migration | **Yes** | Schema and ordering uncertainty; hard to reverse |
| Auth / payments / permissions | **Yes** | Blast radius |
| Public API change | **Yes** | Contract with external consumers |
| Single-component feature | Maybe (short) | Depends on ambiguity |
| Bug fix with reproduction | **No** | Uncertainty is already resolved |
| Refactor with green tests | **No** | Tests are the spec |
| Test-writing task | **No** | The output *is* the oracle |
| Dependency bump | **No** | Mechanical |

## 8. The ceremony tax

A simple model, useful for arguing with process enthusiasts:

```
net value of a spec  =  (rework avoided + review time saved)  −  (spec authoring + review + drift maintenance)
```

- For a **bug fix**: rework avoided ≈ 0 (the bug is already specified by its reproduction), so net
  value is negative. This is exactly what the benchmark found.
- For a **multi-component feature**: rework avoided is large (wrong interface discovered late is the
  most expensive kind of rework), so net value is positive.
- For a **regulated domain**: add audit value, which is real but is not a productivity gain.

The report's phrase for the failure mode is **"ceremony"** — process performed for its own
legitimacy. The tiering rule is the antidote.

## 9. What I take from this section

1. **The spec's product is the test oracle, not the document.** Judge a spec by how many assertions
   it generates, not by how thorough it reads.
2. **Spec-anchored is the only stable configuration** given that code must run. Spec-as-source
   fights the fact that behaviour is defined by execution.
3. **Tiering is the actual recommendation.** A team that specs everything has misread the report;
   so has a team that specs nothing.
4. **Drift is the silent failure.** Without delta specs in the PR and a drift metric, the spec
   becomes fiction within a quarter.
5. **The benchmark is a hypothesis generator.** Its most useful output is not "OpenSpec wins" but
   "the payoff is conditional on work type" — which is testable in your own repo with 20 tickets.

## 10. Open questions

- Does the 42-vs-36 gap survive a second model family, or is it an artefact of how OpenSpec's
  prompts interact with one model?
- What is the review-time cost of spec PRs? (The report measures merges, not reviewer hours.)
- Does spec-anchored development reduce 30-day turnover, or merely shift effort earlier?
- How small can a spec get and still generate a useful oracle? (A one-page template might capture
  80% of the value.)
- Who owns the spec when the author leaves? An unowned living spec drifts faster than no spec.

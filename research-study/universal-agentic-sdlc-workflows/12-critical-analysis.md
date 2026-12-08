# 12 · Critical Analysis

**Scope:** the whole report.
**Purpose:** state plainly what holds, what does not, where the argument is load-bearing but
under-supported, and what I would do to settle it. Everything in this file is my judgment, not the
report's.

---

## 1. What the report does well

1. **It names the right bottleneck.** The shift from generation to verification is the single most
   important structural fact about agentic coding, and the report builds its whole architecture
   around it. Most vendor material still sells generation speed.
2. **It does not hide the counter-evidence.** The METR null result, the SWE-bench retraction, the
   GitClear duplication trend, and the "specs did not pay off on bug fixes" finding are all in the
   document that also recommends specs. That is unusual and creditable.
3. **It grades one of its own sources.** On the Bito routing benchmark the report writes
   *"independent verification of vendor router benchmarks is not present in the available data"*
   — self-scepticism where it is easiest to omit.
4. **The portability model is structurally correct.** Separating rules, procedures, capabilities, and
   access is the right decomposition, and it is robust to which vendor wins.
5. **The security section is better than typical.** It distinguishes vulnerable generated code from
   indirect prompt injection, and it treats skills and MCP servers as supply chain — a point most
   coverage misses.

## 2. The central weakness: the inference gap

The report's evidence establishes:

> **AI amplifies the delivery system it lands in; verification capacity is the constraint.**

The report's prescription is:

> **An eight-phase pipeline with five verification layers, three measurement layers, and specific
> tools.**

Between those two statements there is a missing inference. **No study in the report evaluates the
pipeline as a whole.** The closest is Uvik's 50-ticket comparison of *spec workflows*, which
supports one component (spec tiering) and contradicts the pipeline's comprehensiveness (specs do not
pay off on most work).

This matters because the pipeline is expensive. Five verification layers, an independent review
model, an AI-BOM, a shadow-mode SRE programme, and a private eval are a multi-quarter platform
investment. A diagnostic that costs nothing to accept becomes a programme that costs a lot to run,
and the evidence for the programme is extrapolated from the diagnosis.

**The honest formulation:** the report is a **well-sourced hypothesis set with a strong diagnostic
core**, not a validated operating model. That is still valuable — most documents in this space are
neither sourced nor self-critical — but it should be adopted as a *menu of gates*, to be tested and
pruned, not as a mandatory process.

## 3. Source-quality problems

| Problem | Evidence in the document | Consequence |
|---|---|---|
| **Secondary recycling** | Several key numbers arrive via aggregators: "cited via re-cinq.com", "summarized by GitClear", "according to an analysis on explainx.ai" | Sample sizes and methods are stripped; errors compound silently |
| **Vendor interest** | GitClear (code analytics), Larridin (turnover metric), Harness (DevSecOps), Bito (routing) each supply findings that indict the problem they sell against | Direction may be right; magnitude is suspect |
| **Consultancy benchmark as centrepiece** | Uvik: 50 tickets, one model, one language, non-peer-reviewed, only 2 of 5 arms report outcomes | The most-quoted number in the report is its weakest load-bearing evidence |
| **SEO-grade citations** | Works-cited includes medium.com posts, dev.to articles, a Reddit thread, and listicle blogs, alongside arXiv and METR | Citation count (73 in ~6,800 words) signals assembly, not depth; density is not rigour |
| **Unverifiable specifics** | "an AMD AI director noted a 67% drop across 6,852 sessions"; "compiled an iOS app in roughly 10 seconds" | Anecdotes presented with two-decimal precision |
| **Document defects** | Literal `[span_144](start_span)` artefacts inside table cells (pp. 6–7); duplicated table headers across pages | Suggests automated generation and light human review; a caution about the rest of the text |

**How much this matters:** the *direction* of the argument is supported by the independent sources
(METR, DORA, Stack Overflow, OpenAI's own retraction). The *magnitudes* and the *tool prescriptions*
are where the weak sources cluster. Trust the shape, re-measure the numbers.

## 4. Internal tensions

These are places where two parts of the document pull against each other. None is fatal; all are
worth naming.

| # | Tension | Where | Why it matters |
|---|---|---|---|
| T1 | **"Structure matters more than model selection"** vs a tool table organised almost entirely around model access and price | Intro vs §Tools | If structure dominates, the model comparison is a distraction dressed as guidance |
| T2 | **"Specs pay off only on complex work"** vs an eight-phase pipeline that institutionalises specification | §SDD vs §SDLC | The pipeline risks becoming the ceremony the benchmark warns against |
| T3 | **"Public benchmarks are not procurement proof"** vs quoting 87.5% vs 75.1% merge rates and a "2–3× token efficiency" claim | §Benchmarks vs §Tools | Benchmark scepticism is applied to competitors' claims but not to preferred tools' |
| T4 | **66% Claude Code share and 59% Copilot share** among the same survey population | §Tools | Cannot both be exclusive; probably multi-select usage, but labelled "share" |
| T5 | **"90% use AI"** and **"90% adopted a platform"** in the same paragraph | Intro | Two different 90%s invite conflation; one may be a transcription error |
| T6 | **"Evidence-based"** vs a substantial share of claims graded [C] here | Title vs body | The label sets an expectation the sourcing does not always meet |
| T7 | **Portability as the thesis** vs recommending Kiro (IDE lock-in) and Claude Code (Anthropic-only) | §SDD, §Tools | The architecture and the shopping list disagree |
| T8 | **Autonomy** vs the two-strike reset, `/rewind`, and constant escalation | §Implementation | The workflow is less autonomous than the framing suggests — which is fine, but should be said |
| T9 | **"Human review focuses on architecture"** vs **+91% review time** | §Review | If review is already the bottleneck, adding an architectural pass makes it worse unless volume falls; the report never resolves this |
| T10 | **"Continuous" phases** vs an eight-gate waterfall | §SDLC | Gates imply sequence; the diagram is linear, the prose says continuous |

**T9 deserves emphasis.** The report correctly identifies review as the binding constraint, then
prescribes *more* review (two passes) without a mechanism to reduce review *volume*. The missing
piece is a hard PR-size budget and a merge-rate target — small batches are the only known way to
make review cheaper per unit of throughput. The report gestures at this (task decomposition,
worktrees) but never states it as the capacity control it is.

## 5. Blind spots

| # | Blind spot | Why it matters |
|---|---|---|
| 1 | **Skill atrophy** — if agents write the code, how do engineers maintain the judgment to review it? | The review layer depends on human expertise the workflow may erode |
| 2 | **The junior pipeline** — no path from novice to reviewer | A senior-only workflow has a 10-year staffing problem |
| 3 | **Product and design phases** — no user research, no UX, no acceptance from real users | The pipeline optimises building the wrong thing faster |
| 4 | **Legal and IP** — licence contamination, provenance of generated code, copyleft in benchmarks | Mentioned only as a benchmark property, not as a delivery risk |
| 5 | **Data governance** — prompts and responses containing PII, retention at providers, cross-border transfer | Sandboxing addresses execution, not data flow to vendors |
| 6 | **Cost of verification** — mutation testing, e2e devices, held-out suites, shadow SRE are all expensive | The report prices models, not gates; the gates dominate total cost at scale |
| 7 | **Monorepos and legacy** — nested instruction files are mentioned, but build graph, ownership, and long-tail legacy are not | Most large organisations live here |
| 8 | **Accessibility and i18n** — Playwright's ARIA snapshots surface missing labels, but no workflow step owns a11y | An easy win left on the table |
| 9 | **On-call culture** — shadow mode changes the on-call role without discussing consent or workload | Adoption failure mode hiding in an operational one |
| 10 | **Multi-agent orchestration is asserted, not evaluated** — A2A, ACP, swarms | No evidence in the report that multi-agent beats single-agent for coding; the coordination overhead data (BMAD) points the other way |
| 11 | **Liability** — who is responsible for an agent's production action? | Contracts and incident review both need an answer; the report has none |
| 12 | **Measurement attribution** — no design for separating AI effect from concurrent process change | The metrics will be argued about precisely when they matter |

## 6. Seven experiments I would run

Ordered by value per unit of effort.

### E-1 · Pipeline A/B (the missing study)

- **Design:** 60 tickets across 3 repositories. Arm A: the eight-phase pipeline. Arm B: minimal loop
  (ticket → tests → code → one review). Same model, same engineers, randomised assignment.
- **Primary outcomes:** senior merge verdict, review minutes, 30-day turnover.
- **Falsifies:** the report's core prescription if Arm B is non-inferior.
- **Effort:** high. **Value:** highest.

### E-2 · Guardrail ablation

- **Design:** four arms — no guardrails; hooks only; hooks + held-out suite; hooks + held-out +
  mutation + diff audit. 40 tickets each.
- **Outcome:** reward-hack detection rate, defect escape rate, review minutes.
- **Falsifies:** the five-layer claim if layers 3–5 add nothing over layer 2.

### E-3 · Cache-aware routing

- **Design:** same 30 tickets, three routing policies: per-turn classifier; per-phase pinning; single
  frontier model. Measure cost, cache hit rate, quality on the private eval.
- **Falsifies:** the "9% saving" generalisation if per-phase routing recovers most of the cost
  without the quality loss — or the opposite.

### E-4 · Spec tier RCT on bug fixes

- **Design:** 40 bug-fix tickets, randomised: spec + interview vs clean ticket. 
- **Outcome:** merge verdict, review minutes, time to merge.
- **Falsifies:** the report's claim that specs do not pay off on bug fixes — or confirms it with
  enough power to make it policy.

### E-5 · Injection red team

- **Design:** 50 payloads across five ingress points (dependency README, issue body, PR comment, log
  line, MCP tool output). Four sandbox configurations (no sandbox; container; container + egress
  deny; container + egress deny + dual-LLM).
- **Outcome:** attack success rate, exfiltration attempts blocked.
- **Falsifies:** the assumption that egress control is the dominant control.

### E-6 · Cross-family review

- **Design:** 40 PRs, each reviewed by a same-family and a different-family model; blind scoring of
  defect detection and comment usefulness.
- **Outcome:** defects found per PR, false-positive rate.
- **Falsifies:** the value of review independence if same-family review is equivalent.

### E-7 · SRE shadow calibration

- **Design:** replay 30 historical incidents; measure the four readiness metrics; then shadow for 8
  weeks before any gated mitigation.
- **Outcome:** confident-but-wrong rate as a function of evidence volume.
- **Falsifies:** the three-stage rollout if the confident-but-wrong rate does not improve with
  shadow time.

## 7. What would change my mind

| Finding | Effect on my assessment |
|---|---|
| A controlled study showing the eight-phase pipeline beats a minimal loop on durable outcomes | I would upgrade the prescription from "menu" to "standard" |
| Evidence that spec ceremony helps bug fixes | I would withdraw the tiering recommendation |
| Evidence that cross-family review finds no more defects | I would drop the independence requirement |
| A routing result showing >30% savings at equal quality | I would move routing from "phase-level" to "aggressive" |
| An injection benchmark showing egress control is insufficient | I would elevate dual-LLM and content provenance |
| A ten-year longitudinal study on reviewer skill | I would add a mandatory "explain the diff" practice to the pipeline |

## 8. Scorecard

| Dimension | Grade | Note |
|---|---|---|
| Diagnostic accuracy | **A−** | Correct bottleneck, well evidenced |
| Evidence transparency | **B** | Flags caveats; still leans on secondary and vendor sources |
| Prescription specificity | **A−** | Concrete, sequenced, staffable |
| Prescription validation | **D** | No end-to-end test of the pipeline |
| Portability architecture | **A−** | Right decomposition; correct half-life analysis |
| Security coverage | **B+** | Strong threat model; thin on data governance and liability |
| Measurement design | **A−** | Three layers, durability-weighted, anti-vanity |
| Tool-market accuracy | **C+** | Inherently perishable; some ambiguous statistics |
| Internal consistency | **B−** | Nine material tensions, none fatal |
| Actionability | **A−** | A team could start on Monday |

**Overall: the best current map of the territory, presented with more confidence than the evidence
warrants, and worth reading precisely because it shows its counter-evidence.**

## 9. Practically: adopt, adapt, ignore

| Adopt now | Adapt to context | Treat as hypothesis |
|---|---|---|
| `AGENTS.md` under 200 lines | Spec tier thresholds | Five-layer verification (test ablation first) |
| Worktree isolation per task | Review model choice | 44–93% routing savings |
| Tests before implementation | Phase count (collapse for small teams) | Agentic SRE readiness thresholds |
| Held-out oracle outside the workspace | AI-BOM fields | Code-turnover targets |
| Cross-family review | PR size budget | Tool pricing and model names |
| Egress-deny sandbox | Skill vetting depth | Multi-agent orchestration |
| DORA-5 + rework rate | Metric thresholds | 20-ticket eval composition |
| Private 20-ticket eval | Cadence | "66% / 59% share" |

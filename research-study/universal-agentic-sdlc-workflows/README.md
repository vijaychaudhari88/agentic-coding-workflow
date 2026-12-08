# Universal Agentic SDLC Workflows — Deep Study

**Source document:** `Universal Agentic SDLC Workflows.pdf`
**Location:** `/data/user/0/ai.antigem/files/home/.antigem/uploads/9ac2152626a34b49/Universal Agentic SDLC Workflows.pdf`
**Shape:** 17 pages · ~6,800 words · 5 tables · 73 numbered references · produced by Skia/PDF (Google Docs renderer)
**Study date:** 2026-12-08
**Status:** First full pass complete. Every factual statement below is traceable to a page in the source; every judgment of mine is labelled.

---

## 1. What this study is

This is not a summary. It is a structured reading of the report, rebuilt so that it can be
used as an engineering artefact:

- **Faithful reconstruction** of the argument and its numbers (files 02–09).
- **Operational decoding** — each phase turned into inputs, artefacts, gates, failure modes,
  and metrics (file 04).
- **Audit** — every empirical claim graded by study design, sample, and source reliability
  (file 02), because the report's headline is *"evidence-based"* and that claim deserves testing.
- **Judgment** — an explicit critical assessment, including internal tensions, blind spots, and
  the experiments I would run to settle them (file 12).
- **Local grounding** — a cross-reference from the report's constructs to the 28 agentic
  repositories already mapped in this workspace (file 15).

## 2. The report in one paragraph

As of late 2026, the most defensible agentic coding workflow is **platform-independent and
standards-based** rather than tied to one IDE or model: rules live in `AGENTS.md`, procedures in
`SKILL.md` Agent Skills, capabilities behind MCP, and execution happens over POSIX shells and git
inside tmux sessions, SSH, and isolated git worktrees. On top of that substrate sits an **eight-phase
SDLC** with deterministic verification and human approval gates — triage → tiered spec → plan →
test-first implementation → layered verification → independent review → DevSecOps → canary/SRE.
The evidence base says something narrower and more useful than the architecture suggests:
**workflow structure beats model choice, but only structure that adds gates rather than ceremony.**
AI is an amplifier — it raises throughput and instability together unless tests, version-control
discipline, and platform quality are already strong.

## 3. Three ways to read this study

| Track | Time | Read | You get |
|---|---|---|---|
| **Executive** | 20 min | `01-executive-brief.md` → `12-critical-analysis.md` | The argument, the numbers, the weaknesses |
| **Practitioner** | 2–3 h | `03` → `04` → `05` → `06` → `11` | How to build the workflow |
| **Analyst** | Reference | `02`, `09`, `10`, `14` | Evidence grading, tool market, metrics, sources |

## 4. File map

| File | Contents | Source pages |
|---|---|---|
| [`01-executive-brief.md`](01-executive-brief.md) | Thesis, 12 findings, 8 prescriptions, 3 caveats, verdict | 1–3 |
| [`02-evidence-audit.md`](02-evidence-audit.md) | Study-by-study grading, 34-entry claim register, validity threats | 2–4, 9–10 |
| [`03-core-architecture.md`](03-core-architecture.md) | Four-layer separation, AAIF triad, ACP/A2A, access layer, worktrees, per-target verification | 4–7 |
| [`04-sdlc-eight-phases.md`](04-sdlc-eight-phases.md) | Phase-by-phase mechanics, gates, artefacts, anti-patterns, maturity model, RACI | 7–12 |
| [`05-spec-driven-development.md`](05-spec-driven-development.md) | Spec tiers, EARS, interviewer pattern, OpenSpec/Spec Kit/Kiro/BMAD, decision matrix | 8–9 |
| [`06-verification-trust.md`](06-verification-trust.md) | Reward hacking taxonomy, five-layer defence, two-pass review, oracle integrity | 10–11 |
| [`07-security-supply-chain.md`](07-security-supply-chain.md) | Threat model, prompt injection, sandbox recipe, AI-BOM, Agentic SRE safety | 11–12 |
| [`08-model-routing-cost.md`](08-model-routing-cost.md) | Prompt-cache economics, routing patterns, local model squads, cost per outcome | 9–10 |
| [`09-tool-landscape.md`](09-tool-landscape.md) | CLI agents, IDEs, control planes, skills/MCP ecosystem, selection rubric | 12–14 |
| [`10-measurement.md`](10-measurement.md) | DORA-5, SPACE, durability metrics, private 20-ticket eval, dashboard spec | 14–15 |
| [`11-adoption-playbook.md`](11-adoption-playbook.md) | 90-day plan, owners, exit criteria, risk register, budget sketch | 15 |
| [`12-critical-analysis.md`](12-critical-analysis.md) | Strengths, weaknesses, contradictions, blind spots, 7 experiments, scorecard | all |
| [`13-glossary.md`](13-glossary.md) | ~45 terms used by the report | all |
| [`14-source-register.md`](14-source-register.md) | All 73 references, grouped and tiered by reliability | 15–17 |
| [`15-cross-reference-local-repos.md`](15-cross-reference-local-repos.md) | Report construct → repository in this workspace | — |

Working material lives in [`_extract/`](_extract/): `full.txt` (pdftotext `-layout` output) and
two page renders used to repair garbled table cells.

## 5. The architecture at a glance

```mermaid
flowchart TB
    subgraph RULES["1 · Rules — what is always true"]
        A["AGENTS.md (CLAUDE.md)<br/>under 200 lines · invariants only<br/>test / lint / typecheck / build commands"]
    end
    subgraph PROC["2 · Procedures — how a task is done"]
        B["SKILL.md packs<br/>progressive disclosure · scripts/ · references/"]
    end
    subgraph CAP["3 · Capabilities — what may be touched"]
        C["MCP servers<br/>Resources · Tools · Prompts<br/>web · mobile · DB · issues · observability"]
    end
    subgraph ACCESS["4 · Access — where it runs"]
        D["POSIX shell + git<br/>tmux · SSH · Tailscale · git worktrees<br/>local, cloud, or phone"]
    end
    RULES --> PROC --> CAP --> ACCESS
    ACCESS -.->|"verification and review return here"| RULES
```

The four layers are independent axes. A team can change model vendor, IDE, or client device
without rewriting the other three — that is the whole portability claim.

## 6. The eight phases at a glance

| # | Phase | Core question | Non-negotiable gate | Primary artefact |
|---|---|---|---|---|
| 1 | Platform readiness & context curation | Is the substrate good enough? | Curated `AGENTS.md`; vetted skills | Root instruction file |
| 2 | Triage & spec-driven requirements | Does this ticket deserve a spec? | Falsifiable acceptance criteria | Spec / ticket |
| 3 | Architecture & plan decomposition | What will be built, in what order? | Approved plan; clean context | `design.md`, `tasks.md` |
| 4 | Implementation & context hygiene | Is the agent still on-plan? | Tests written first; two-strike reset | Failing tests → code |
| 5 | Multi-layer verification | Is "green" actually green? | Oracle outside workspace; hooks pass | Evidence bundle |
| 6 | Independent review | Is the diff maintainable? | Reviewer ≠ author model | Review notes |
| 7 | DevSecOps & supply chain | What did we just ingest? | Sandbox + egress policy + AI-BOM | Security evidence |
| 8 | CI/CD, canary, Agentic SRE | Is it safe in production? | Replay → shadow → gated mitigation | Release + postmortem |

## 7. Ten findings worth carrying away

1. **Structure beats model choice** — but the report's own SDD benchmark shows specs pay off only
   on multi-component features and data pipelines, not on bug fixes, refactors, or tests.
2. **Velocity intuition is systematically wrong** — METR: +19% measured time while developers
   believed they were 20% faster.
3. **AI raises throughput and instability together** — DORA added *deployment rework rate* as a
   fifth core metric specifically to catch this.
4. **The bottleneck moved to review** — agent PRs are 3×–6× human size; high-adoption teams report
   ~91% longer review time.
5. **Default agent loops optimise for passing tests, not durable code** — duplication +81%,
   refactoring −70%, error masking +47%.
6. **Benchmarks are no longer procurement evidence** — SWE-bench Verified abandoned for
   contamination; ~30% of SWE-bench Pro's public split found broken.
7. **The oracle is the security boundary** — if the agent can see or edit the tests, the signal is
   dead; read-only tests alone do not stop special-casing.
8. **Naive model routing destroys value through prompt-cache invalidation** — 9% cost saving for a
   6.2-point quality loss in the one measured case.
9. **Portable context is now a standards bet** — `AGENTS.md` + Skills + MCP under AAIF, with
   unresolved precedence rules when server skills conflict with company policy.
10. **Measure durability, not output** — DORA-5 + SPACE + 30-day code turnover + landed/dropped/
    reverted ratio; vanity metrics reward bloat.

## 8. Confidence legend used throughout

| Tag | Meaning |
|---|---|
| **[A]** | Primary source, controlled or large-N, method disclosed — trust the direction |
| **[B]** | Credible but observational, single-vendor, small-N, or secondary summary — trust with caveats |
| **[C]** | Vendor marketing, practitioner blog, anecdote, or SEO listicle — treat as hypothesis |
| **[X]** | Forward-looking, unverifiable, or internally inconsistent — do not build on it alone |

Tags annotate **claims**, not documents. A tier-A source can make a tier-C claim.

## 9. Provenance and integrity notes

- The uploaded PDF was **not modified**. Only read operations were performed on it.
- Text was extracted with `pdftotext -layout`; the result is preserved verbatim in
  `_extract/full.txt` so any statement here can be diffed against the source.
- **Source defect:** the PDF contains literal artefacts such as
  `xcodeb[span_144](start_span)…uild` inside table cells on pages 6–7. These are rendering
  defects in the document itself, not extraction errors. Reconstructed values are marked
  `[repaired]` where the intent is unambiguous.
- Several figures in the report are attributed to secondary summaries ("cited via", "summarized
  by"). Those are flagged in `02` and `14`; the primary source was not re-fetched.
- Model names, version numbers, and prices are reported **as of late 2026** and will rot faster
  than the architecture. They are isolated in `09` for exactly that reason.

## 10. What this study does not do

- It does not re-run or re-fetch the 73 cited sources (no network verification pass).
- It does not benchmark any tool or model.
- It does not claim the eight-phase pipeline is empirically validated as a whole — the report
  does not either, and that gap is the subject of `12-critical-analysis.md`.

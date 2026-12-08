# 01 · Executive Brief

**Source pages:** 1–3 (thesis and caveats), 15 (checklist)
**Purpose:** the whole report in twenty minutes, with every number graded.

---

## 1. The thesis in five sentences

1. By late 2026 the defensible agentic coding workflow is **platform-independent**: rules in
   `AGENTS.md`, procedures in `SKILL.md`, capabilities behind MCP, execution over POSIX + git in
   tmux/SSH/worktrees.
2. It is **spec-anchored, not spec-driven**: living specifications constrain complex work and are
   reconciled through PR deltas; code remains the source of truth.
3. It is **deterministically verified**: the agent's claim of "tests pass" is treated as an
   unverified assertion until an oracle the agent cannot touch confirms it.
4. It is **selectively applied**: specifications pay off on multi-component features and data
   pipelines, and *do not* pay off on bug fixes, refactors, or test-writing.
5. The reason all of this matters is that AI is an **amplifier**: it multiplies whatever delivery
   system it lands in — including its weaknesses.

## 2. The argument chain (how the report gets there)

```
Individual speed rises            ──►  METR: measured +19% time, perceived −20%
        │                             (perception gap ≈ 40 pp)
        ▼
System throughput rises too       ──►  DORA 2025: throughput ↑
        │
        ▼
But instability rises as well     ──►  DORA: rework rate becomes 5th metric
        │                             Faros: +91% review time
        ▼
Because verification is the       ──►  Agent PRs 3–6× human size
binding constraint                ──►  48% trust only when they can verify
        │
        ▼
So the workflow must add gates,   ──►  8 phases: triage → spec → plan → tests →
not ceremony                          verify → review → secure → release
        │
        ▼
And must be portable, because     ──►  AAIF triad + shell/git + worktrees
the client device is irrelevant
```

## 3. Twelve findings, with the numbers that carry them

| # | Finding | Evidence | Grade |
|---|---|---|---|
| 1 | Experienced maintainers were **19% slower** with early-2025 AI while believing they were **20% faster** (n=16, 246 issues) | METR RCT, Jul 2025 | **[A]** for that setting |
| 2 | The 2026 follow-up (−18% returning, −4% new) was **not statistically significant**; 30–50% of developers withheld tasks from the no-AI arm | METR, Feb 2026 | **[B]** |
| 3 | Higher AI adoption correlates with **both** higher throughput **and** higher instability | DORA 2025, ~5,000 professionals | **[B]** correlational |
| 4 | **Deployment rework rate** was elevated to DORA's fifth core metric | DORA, Mar 2026 | **[A]** (definition), **[B]** (impact) |
| 5 | Agent PRs average **6×** (Claude) and **3×** (Copilot) human PR size; Codex reached **87.5%** merge qualification vs **75.1%** for humans | Popescu et al., Apr 2026 (secondary) | **[C]** secondary |
| 6 | High-adoption teams saw **+91%** code review time with no company-level output correlation | Faros AI, 10,000+ devs (secondary) | **[C]** secondary |
| 7 | Duplicated 5+ line blocks **+81%** (40.3 → 73.0 per million lines); refactoring **−70%** (13% → 3.8%); error masking **+47%**; >12-month code updates **−74%** | GitClear, 623M changes | **[B]** observational |
| 8 | 30-day code turnover is **12–18%** for AI-assisted vs **4–6%** human (**1.8–2.5×**) | Larridin vendor telemetry | **[C]** |
| 9 | OpenAI stopped reporting **SWE-bench Verified** (Feb 23 2026) for contamination; **~30%** of SWE-bench Pro's 731-task public split found broken (Jul 2026) | OpenAI, explainx.ai | **[B]** |
| 10 | OpenSpec merged **42/50** tickets vs **36/50** for no-spec; Kiro cheapest at **$2.35/ticket**; 50 Python tickets, one model | Uvik Software, 2026 | **[C]** small, single-model, non-peer-reviewed |
| 11 | Naive per-turn model routing saved **9%** ($16.68 vs $18.38) but cost **6.2 points** of quality because the cache expired (435k vs 197k rewritten tokens) | Bito, Nov 2026 | **[C]** single vendor |
| 12 | Stack Overflow 2026: **66%** use coding agents (**73%** daily, **31%** 4h+); **48%** trust only when they can verify; **85%** say project goals are missing context | SO Survey 2026, >30,000 devs | **[B]** self-report |

## 4. The eight prescriptions

| # | Prescription | The one line that matters |
|---|---|---|
| 1 | **Build the substrate first** | Platform quality governs AI ROI; internal platforms, golden paths, fast CI |
| 2 | **Triage, then decide whether to spec** | Specs are a tool for uncertainty, not a tax on every ticket |
| 3 | **Plan before code, then clear context** | A plan that can be deviated from is also a drift detector |
| 4 | **Tests before implementation; reset after two strikes** | Corralling beats correcting |
| 5 | **Five-layer verification** | Hooks, held-out suites, mutation testing, real-target e2e, diff audits |
| 6 | **Independent review pass + architectural human pass** | The author model must not be the reviewer model |
| 7 | **Assume every ingested artefact is hostile** | Sandbox, egress allowlist, untrusted delimiters, AI-BOM |
| 8 | **Progressive delivery and bounded SRE agents** | Replay → shadow → approval-gated mitigation |

## 5. The three caveats that govern calibration

1. **Developer intuition is biased.** The METR gap (believed +20%, measured −19%) is the strongest
   single argument against rolling out agents on self-reported productivity.
2. **Public leaderboards are no longer procurement proof.** Contamination plus ~30% broken tasks
   means vendor benchmark slides should be replaced by a private 20-ticket evaluation.
3. **Fast generation compounds maintainability debt.** Duplication up, refactoring down, error
   masking up — the default loop optimises for the test, not for the codebase.

## 6. Verdict

**What is strong:** the diagnosis. The report correctly identifies that the constraint moved from
generation to verification, and it grounds that in the best available independent evidence (METR,
DORA, GitClear, Stack Overflow). The portability architecture is a sound reading of where the
standards landed.

**What is weak:** the prescription is only partly supported by the evidence it cites. No study in
the report evaluates the eight-phase pipeline as a whole; the one controlled SDD benchmark is 50
Python tickets on one model. Several load-bearing numbers come from vendor blogs or secondary
summaries. The report is best read as **a well-sourced hypothesis set with a strong diagnostic
core**, not as a validated operating model.

**The sentence to remember:** *the value of agentic workflow structure is not that it makes the
agent smarter, but that it makes the agent's failures cheap, visible, and reversible.*

## 7. Who should read what

| Role | Read | Decision it supports |
|---|---|---|
| Engineering leader | 01, 10, 12 | Whether to scale, and what to measure |
| Platform team | 03, 07, 11 | What to build first |
| Tech lead | 04, 05, 06 | How to run a ticket end-to-end |
| Security | 07, 02 | Threat model and evidence quality |
| SRE | 07 §6, 08 | How to bound an SRE agent |
| Anyone evaluating tools | 09, 02 | Why the leaderboard is not the answer |

# 11 · Adoption Playbook (90 Days)

**Source pages:** 15 (the six-step checklist), expanded with owners, gates, and failure criteria.
**Purpose:** turn the report's checklist into a programme that can be staffed, sequenced, and stopped.

---

## 1. The report's checklist, verbatim in structure

| # | Step | Timing |
|---|---|---|
| 1 | Establish measurement and internal evals | Week 1 |
| 2 | Standardize portable context | Week 1 |
| 3 | Wire target verification and deterministic hooks | Week 2 |
| 4 | Harden the execution sandbox | Week 2 |
| 5 | Deploy tiered spec-driven workflows | Weeks 3–4 |
| 6 | Scale routing, DevSecOps, and Agentic SRE | Months 2–3 |

The ordering is deliberate: **measure → make portable → make verifiable → make safe → make
productive → make cheap.** Most failed rollouts invert it: they buy licences first and measure last.

## 2. Week 0 — before the clock starts

| Task | Output | Owner |
|---|---|---|
| Name an executive sponsor with budget authority | One name, one budget line | VP Eng |
| Select **one pilot repository** (see §3) | Written decision | Platform lead |
| Define success and stop criteria **in advance** | One-page charter | Sponsor + platform |
| Confirm data-handling policy for model providers | Approved vendor list, data classes | Security + legal |
| Identify the 20 eval tickets | Ticket IDs with fixed commits | Eval owner |

**Why week 0 exists:** without a pre-committed definition of success, the programme will be judged on
enthusiasm. The METR result is the cautionary tale — developers *felt* faster while being slower. A
charter with numbers is the only defence.

## 3. Pilot repository selection

| Criterion | Good | Bad |
|---|---|---|
| Test coverage | High; suite runs < 15 min | Sparse or flaky |
| CI | Fast, reliable, already gating | Slow, red, ignored |
| Maintainers | Enthusiastic, senior, available | Skeptical and overloaded, or absent |
| Blast radius | Internal service | Payments, auth, PII |
| Stack | Representative of the org | Exotic one-off |
| Activity | Steady ticket flow | Either dead or on fire |

**One repo, one team, one quarter.** Multi-repo pilots produce anecdotes, not evidence.

## 4. Weeks 1–2: instrument and make portable

| Day | Deliverable | Exit criterion | Owner |
|---|---|---|---|
| 1–2 | **Baseline**: DORA five (incl. rework tagging), review wait p50/p95, 30-day turnover | Numbers written down, with definitions | Platform |
| 2–3 | **Private eval v1**: 20 tickets (bugs, features, refactors, vague), fixed commits, checklist, blind reviewer | Two tools can be scored reproducibly | Eval owner |
| 3–4 | **Root `AGENTS.md`** < 200 lines: exact test/lint/typecheck/build commands, boundaries, conventions | A new agent can run the suite on turn one without asking | Maintainer |
| 4 | `CLAUDE.md` aligned/symlinked; `CLAUDE.local.md` git-ignored | No duplicated rules; no secrets | Maintainer |
| 5 | **Verification MCP** wired (Playwright / MobileBuildMCP / mobile-mcp) | Agent can drive the real target and show evidence | Platform |
| 5 | **Stop hooks**: typecheck + lint + tests block completion | A deliberately failing hook blocks the turn | Platform |
| 6–7 | **Held-out suite** copied outside the workspace and run by CI | Agent cannot modify the grading copy | QA |
| 7–8 | **Sandbox**: read-only rootfs, cap-drop, seccomp, egress deny, non-root | Escapes blocked by test; package install works via proxy | Security |
| 8–9 | **Branch protection**: no direct agent pushes; instruction files reviewed like CI | Attempted direct push rejected | Platform |
| 10 | **Skill/MCP vetting**: pin commits, hash, record in AI-BOM | Inventory exists and is complete for the pilot | Security |

**The two hardest items** are the held-out suite (nobody has one) and the rework tag (nobody
instruments deploy causes). Budget extra time; they are also the two that make the rest measurable.

## 5. Weeks 3–4: run the workflow on real tickets

| Day | Deliverable | Exit criterion | Owner |
|---|---|---|---|
| 11 | **Tiering policy** written: which work gets a spec | Team can classify 10 sample tickets consistently | Tech lead |
| 11–12 | **Worktree convention**: one task = one worktree = one branch | Two agents run concurrently with no collisions | Tech lead |
| 12 | **Spec template**: one page, EARS or GWT criteria, non-goals, open questions | A spec generates ≥ 5 assertions | Tech lead |
| 13–14 | **First spec'd feature** end-to-end (OpenSpec or Spec Kit) | Plan approved, tests red first, merged with spec delta | Tech lead |
| 14 | **Cross-family review** configured (reviewer model ≠ author model) | Reviewer comments appear on a real PR | Platform |
| 15–18 | **10–15 tickets** through the pipeline | Merge rate, review minutes, rework recorded | Team |
| 19 | **Retrospective** with numbers | Go / adjust / stop decision | Sponsor |

**What to watch in this fortnight:** review latency (does it rise?), PR size (does it balloon?), and
whether anyone actually uses the spec tier correctly or specs everything out of habit.

## 6. Months 2–3: scale and harden

| Week | Workstream | Deliverable | Exit criterion |
|---|---|---|---|
| 5–6 | **Routing** | Phase-based model assignment; cache hit rate measured; local models for routine edits | Cost per durable outcome falls without quality loss on the eval |
| 6–7 | **DevSecOps** | SARIF ingestion, dedupe, EPSS + reachability triage, AI-BOM in CI | Every agent PR carries security evidence |
| 7–8 | **Second repo** | Same playbook, different team | The playbook transfers without heroics |
| 8–9 | **Agentic SRE: replay** | Historical incidents replayed offline | Correct-hypothesis rate above threshold |
| 9–11 | **Agentic SRE: shadow** | Agent runs beside on-call, evidence only | Confident-but-wrong rate below tolerance |
| 11–12 | **Agentic SRE: gated mitigation** | Parameter changes and canary rollbacks only, with sign-off | Drill completed; no un-gated write path |
| 12 | **Programme review** | Scorecard vs charter | Scale / hold / stop |

## 7. Roles

| Role | Responsibility | Time commitment |
|---|---|---|
| **Executive sponsor** | Budget, air cover, stop/go decision | 2 h/month |
| **Platform lead** | CI, IDP, sandbox, hooks, routing, measurement | 0.5 FTE |
| **Security lead** | Policy, AI-BOM, skill/MCP vetting, injection testing | 0.3 FTE |
| **Pilot tech lead** | Tiering, specs, worktrees, review quality | 0.4 FTE |
| **Eval owner** | 20-ticket benchmark, blind scoring, reporting | 0.2 FTE |
| **SRE lead** | Replay, shadow, gated mitigation | 0.3 FTE from month 2 |
| **Maintainers** | `AGENTS.md`, tests, review | Ongoing |

**The uncomfortable truth:** the platform and security roles are the programme. A team that assigns
only "engineers using the tool" will reproduce the adoption paradox — individual usage up, delivery
outcomes flat.

## 8. Risk register

| # | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| 1 | Review queue collapses under larger PRs | High | High | PR size budget; cross-family first pass; split by task | Tech lead |
| 2 | Rework rate rises silently | High | High | Tag deploy causes; weekly rework review | SRE |
| 3 | Instruction file becomes a wiki | High | Medium | 200-line limit enforced in CI | Maintainer |
| 4 | Reward hacking passes review | Medium | High | Held-out suite + mutation testing + diff audit | QA |
| 5 | Injection via dependency/issue | Medium | High | Egress deny; untrusted delimiters; skill pinning | Security |
| 6 | Vendor consolidates or changes terms | Medium | Medium | Portable artefacts; exit-path test each quarter | Platform |
| 7 | Tool sprawl (5 agents, no standard) | High | Medium | One CLI standard + one control plane | Platform |
| 8 | Trust collapses after a bad incident | Medium | High | Gated rollout; publish limits; incident transparency | Sponsor |
| 9 | Junior engineers stop learning review | Medium | Long-term high | Pair review; explain-the-diff sessions | Eng manager |
| 10 | Cost overrun from cache misses and retries | Medium | Medium | Cache hit rate dashboard; per-phase routing | Platform |

## 9. Budget shape (not prices)

| Line | Driver | Notes |
|---|---|---|
| Seats | Number of engineers × tier | Cheapest line, usually over-weighted in decisions |
| API / usage | Tokens × cache hit rate | The line that surprises; model it at 3 usage profiles |
| Infrastructure | Sandbox compute, CI minutes, e2e devices | Grows with verification depth |
| **Review hours** | PR volume × size × reviewer rate | **Usually the largest hidden cost** |
| Tooling | Control plane, code analysis, security scanning | Often per-seat and per-repo |
| Enablement | Training, playbooks, champions | Underfunded in most rollouts |

**Rule of thumb:** if the business case only works when review time is excluded, it does not work.

## 10. Stop criteria (decide in advance)

Stop or pause the programme if any of these hold for four consecutive weeks:

1. **Rework rate** rises above the pre-agreed red threshold.
2. **Review latency p95** more than doubles without a matching throughput gain.
3. **30-day turnover** on agent PRs exceeds 2× the human baseline.
4. A **security incident** traces to agent-ingested content and the controls that should have stopped
   it were absent.
5. The **private eval** shows no improvement over the pre-agent baseline on merge verdict **and**
   review minutes.

Publishing these in advance is what separates a programme from a bandwagon.

## 11. Change management

| Lever | Concrete action |
|---|---|
| **Norm** | "No agent PR without a failing test first" — enforced by hook, not memo |
| **Language** | Call them *drafts*, not *output*; the agent proposes, the engineer owns |
| **Visible quality** | Celebrate deletions and refactors, not lines added |
| **Psychological safety** | Report agent-caused incidents without blame; the point is the gate, not the person |
| **Skill** | Weekly 30-minute diff reviews where a senior explains architectural judgment |
| **Skepticism** | Keep one team on the old workflow as a control; compare quarterly |

## 12. What I take from this playbook

1. **Sequence is the strategy.** Measurement before licences; sandbox before autonomy; replay before
   mitigation.
2. **Week 1 is measurement, not tooling.** The report is unambiguous, and it is the step everyone
   skips.
3. **The pilot must be one repo.** Scaling before the eval exists guarantees you cannot tell whether
   it worked.
4. **Review capacity is the real budget line.** Plan for it or the queue will plan for you.
5. **Stop criteria are a feature.** A programme that cannot be stopped cannot be trusted.

## 13. Open questions

- How long does a pilot need before turnover at 30 days is measurable? (At least 6 weeks of merged
  PRs.)
- Should the control team be told it is a control? (Probably yes; secrecy corrodes trust.)
- Who owns the eval tickets as the codebase moves? (Fixed commits rot; re-baseline quarterly.)
- What is the right cadence for re-running the eval — quarterly, or after every major model release?
- How do you scale from one repo to twenty without the platform team becoming a bottleneck?

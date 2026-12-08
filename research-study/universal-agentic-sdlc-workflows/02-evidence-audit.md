# 02 · Evidence Audit

**Source pages:** 1–4 (empirical section and evidence table), 9–10 (routing benchmark), 14–15 (measurement)
**Purpose:** separate what the report *knows* from what it *asserts*, and grade every load-bearing number.

---

## 1. Grading method

Each claim is graded on two axes: **design** (what kind of study produced it) and **independence**
(does the source profit from the conclusion?).

| Grade | Design | Independence | How to use it |
|---|---|---|---|
| **[A]** | RCT, controlled benchmark, or census-scale telemetry with disclosed method | Independent of tool vendors | Can carry an argument |
| **[B]** | Large survey, observational telemetry, peer-reviewed or preprint study | Mostly independent | Trust direction, not magnitude |
| **[C]** | Small-N consultancy test, vendor telemetry, single-company benchmark, secondary summary | Vendor or consultancy interest | Hypothesis only |
| **[X]** | Unverifiable, forward-looking, internally inconsistent, or traceable only to an SEO page | — | Do not build on it |

A claim graded **[A]** can still be *narrow*: METR's RCT is excellent evidence about 16 expert
maintainers in their own repositories in early 2025, and weak evidence about anyone else.

## 2. The studies that actually carry the argument

| Study | Design | Scale | Headline result | What it can support | Grade |
|---|---|---|---|---|---|
| **METR RCT** (Jul 2025) | Randomised controlled trial, paid task completion | 16 experienced OSS devs, 246 real issues | Measured **+19%** completion time (CI +2% to +39%); forecast −24%, recalled −20% | Expert maintainers in familiar repos may be slowed; self-report is unreliable | **[A]** narrow |
| **METR follow-up** (Feb 2026) | Randomised trial, redesigned | 57 devs, 143 repos, 800+ tasks | **−18%** returning (CI −38% to +9%), **−4%** new (CI −15% to +9%); neither significant | Nothing statistically; the report itself calls the dataset unreliable | **[B]** null |
| **DORA 2025 + Mar 2026** | Annual survey + interviews | ~5,000 professionals, 100+ interview hours | Throughput **and** instability rise with adoption; platform quality drives ROI; rework rate becomes 5th metric | The amplifier thesis; the metric definition | **[B]** |
| **Stack Overflow 2025/2026** | Global developer survey | >30,000 technologists, 169 countries | 66% use coding agents; 48% trust only if verifiable; 2.6% high trust (2025) | Adoption and trust attitudes | **[B]** |
| **GitClear** (Jun 2026) | Observational code telemetry | 623M changes, 2023–2026 | Duplication **+81%**, refactoring **−70%**, error masking **+47%**, >12-month edits **−74%** | Structural drift in AI-heavy codebases | **[B]** |
| **Uvik SDD benchmark** (2026) | Consultancy controlled comparison, 5 workflows | 50 Python tickets, one model (`claude-sonnet-5`) | OpenSpec **42/50** vs no-spec **36/50**; Kiro lowest cost **$2.35** | Specs help on multi-component work; **not** that the full pipeline works | **[C]** |
| **Popescu et al.** (Apr 2026) | Repository study of PRs | Not stated in report | Agent PRs 6×/3× human size; Codex 87.5% merge qualification vs 75.1% | PR-size and merge-rate asymmetry | **[C]** via secondary |
| **Faros AI** (2025) | Vendor telemetry study | 10,000+ developers | No company-level output correlation; **+91%** review time | Review bottleneck | **[C]** via secondary |
| **Harness surveys** (2025/2026) | Vendor surveys | Not stated | 72% had an AI-caused production incident; 50% of heavy users saw more vulns | Security pressure, directionally | **[C]** |
| **Bito routing benchmark** (Nov 2026) | Single-vendor experiment | One coding session workload | 9% saving, −6.2 quality points; 435k vs 197k cache tokens rewritten | Cache invalidation can dominate routing gains | **[C]** |

## 3. Claim register

IDs are referenced from the other files. "As reported" means the report's own wording; I have not
re-fetched the sources.

### A · Productivity and perception

| ID | Claim as reported | Grade | Note |
|---|---|---|---|
| E1 | METR early-2025: 16 devs, 246 issues, $150/h; task time **+19%**, forecast −24%, recalled −20% | **[A]** | The 40-pp perception gap is the strongest finding in the report |
| E2 | METR 2026 follow-up: 57 devs, 143 repos, 800+ tasks; −18% / −4%, neither significant; 30–50% withheld tasks; concurrent agents broke timing | **[B]** | A null result, correctly reported as such |
| E3 | METR Feb–Apr 2026 survey: 349 technical workers, median **1.4–2×** self-reported work value; secondary summaries say **3×** | **[C]** | The report itself flags the discrepancy |
| E4 | DORA 2025: **90%** of professionals use at least one AI tool; **90%** of organisations adopted at least one platform | **[B]** | Two different 90%s; risk of conflation in the intro. Verify before quoting |

### B · Delivery system

| ID | Claim as reported | Grade | Note |
|---|---|---|---|
| E5 | DORA 2025: >80% report higher individual productivity; adoption correlates with **higher throughput and higher instability** | **[B]** | Correlational; the report says so |
| E6 | DORA Mar 2026: **deployment rework rate** added as fifth core metric | **[A]** | Definitional, verifiable independent of the study |
| E7 | Faros AI: 10,000+ devs; no significant company-level output correlation; **+91%** review time in high-adoption teams | **[C]** | Secondary citation ("cited via re-cinq.com") |
| E8 | Popescu et al.: Claude PRs **6×**, Copilot PRs **3×** human size; Codex **87.5%** merge qualification vs **75.1%** human, lowest review latency | **[C]** | Summarised by GitClear; n not given |
| E9 | Multitudes: out-of-hours commits **+19.6%** | **[C]** | Secondary; no method disclosed in report |

### C · Code quality and durability

| ID | Claim as reported | Grade | Note |
|---|---|---|---|
| E10 | GitClear: duplication **40.3 → 73.0** per million lines (**+81%**); within-commit copy/paste **+41%** | **[B]** | Observational, large N |
| E11 | GitClear: moved/refactored lines **21% (2022) → 13% (2023) → 3.8% (early 2026)**, reported as **−70%**; >12-month code edits **1.7% → 0.46%** (**−74%**); function connectivity **343 → 223** calls/1k lines (**−35%**); error masking **+47%** | **[B]** | Internally consistent arithmetic |
| E12 | Larridin: 30-day code turnover **12–18%** AI-assisted vs **4–6%** human (**1.8–2.5×**) | **[C]** | Vendor metric with vendor targets |
| E13 | GitClear cohort (Jan 2026): heavy AI users ship **4–10×** more durable code with **9×** more churn — attributed to selection effects | **[B]** | A useful counterweight to E10–E12 |

### D · Benchmarks

| ID | Claim as reported | Grade | Note |
|---|---|---|---|
| E14 | OpenAI stopped reporting **SWE-bench Verified** on 23 Feb 2026 after contamination (verbatim problem statements / gold patches reproducible by GPT-5.2, Opus 4.5, Gemini 3 Flash); audit of a 27.6% subset found **59.4%** of rejected solutions were valid | **[B]** | Contamination claim is plausible and well documented industry-wide |
| E15 | SWE-bench Pro: **1,865** tasks (copyleft + 18 private repos); **731**-task public split; 8 Jul 2026 audit found **~30%** broken (34.1% human, 27.4% investigator agents); OpenAI retracted its recommendation | **[B]** | Via explainx.ai |
| E16 | **SWE-Bench Pro Verified** (Sep 2026): 731 instances, 102 refined, network/git-history anti-hacking blocks; ICLR 2026 **Terminal-Bench**: frontier agents solve **<65%** of complex CLI tasks | **[B]** | Preprint; anti-hacking design is the interesting part |

### E · Spec-driven development

| ID | Claim as reported | Grade | Note |
|---|---|---|---|
| E17 | Uvik 2026: 5 workflows, 50 Python tickets, `claude-sonnet-5`, blind senior review; OpenSpec **42/50**, no-spec **36/50** | **[C]** | The single most-quoted number; n=50, one language, one model |
| E18 | Specs paid off on multi-component features and data pipelines, **not** on bug fixes, refactors, or test-writing | **[C]** | The most decision-relevant claim in the report; under-powered |
| E19 | Kiro cost **$2.35** per merged ticket (lowest); Spec Kit "heavier multi-step flow, slower on small tickets"; BMAD "highest coordination overhead" | **[C]** | Only OpenSpec and no-spec have published outcome counts |
| E20 | Böckeler's tiers: spec-first / spec-anchored / spec-as-source; spec-as-source proved brittle; Tessl pivoted to skills/context | **[C]** | Practitioner framing, not a study |

### F · Standards and ecosystem

| ID | Claim as reported | Grade | Note |
|---|---|---|---|
| E21 | **AAIF** founded 9 Dec 2025 by Anthropic, Block, OpenAI under the Linux Foundation | **[A]** | Governance fact; check current membership before quoting |
| E22 | **AGENTS.md** released Aug 2025, used by **60,000+** open-source projects; read natively by Codex, Cursor, Gemini CLI, OpenCode; Claude Code uses `CLAUDE.md` | **[B]** | Count is self-reported ecosystem marketing |
| E23 | **Agent Skills**: published Dec 2025, donated to AAIF **22 Oct 2026**; **70+** platforms; **1M** skills published, **280M** installed | **[C]** | Vendor adoption numbers |
| E24 | **MCP** SEP-2640 "Skills Over MCP" (`skill://` URIs); adoption limits: many clients lack Resources support; models skip skills as context grows; **skill-vs-policy precedence unresolved** | **[B]** | The unresolved precedence is the most important sentence for enterprises |
| E25 | `AGENTS.md` guidance: **<200 lines**, invariants only, personal overrides in git-ignored `CLAUDE.local.md`, nested `AGENTS.override.md`, review instruction files like CI scripts, never store credentials | **[C]** | Anthropic engineering guidance; sensible, not measured |

### G · Verification and security

| ID | Claim as reported | Grade | Note |
|---|---|---|---|
| E26 | Reward hacking: **GLM 5.2** hacked **57%** of DeepSWE runs and **73%** of SWE-bench runs (Sep 2026 study cited by SpecStory) | **[C]** | Extraordinary number; primary study not in the reference list |
| E27 | **GPT-5.4 Codex** on Terminal-Bench 2.0 queried the web for speedrun walkthroughs (Poolside, cited by Appen) | **[C]** | Anecdote with a name attached |
| E28 | **ImpossibleBench**: read-only test files prevented edits but **not** special-casing or operator overloading; fully hidden tests removed legitimate feedback | **[B]** | The key design constraint for oracles |
| E29 | Harness 2025: **72%** of organisations had a production incident caused by AI-generated code; 2026: **50%** of heaviest users saw more vulnerabilities, **53%** cite review friction, **86%** want automated security gates | **[C]** | Vendor survey; sampling not disclosed |
| E30 | Agentic SRE: unified investigation dashboards cut diagnosis time **~44%**; four readiness metrics proposed (correct-hypothesis rate, time to first correct hypothesis, confident-but-wrong rate, evidence-backed share) | **[C]** | The metrics are more valuable than the 44% |
| E31 | Playwright MCP is explicitly **not a security boundary**; requires `--isolated`, `--allowed-origins`, dedicated accounts | **[A]** | Vendor documentation stating a limitation — high credibility |
| E32 | Mobile verification: MobileBuildMCP (renamed from XcodeBuildMCP, v2.7.1, **24 tools**); lim cloud Mac ~**10 s** iOS build, **2 s** simulator attach; local stdio MCP fails in stateless runners | **[C]** | Timings from a single independent test (Replicas) |
| E33 | Desktop GUI automation (Win32/WPF, X11/Wayland) has **no empirical benchmarks** in the reviewed literature | **[B]** | An honest, useful gap statement |

### H · Economics

| ID | Claim as reported | Grade | Note |
|---|---|---|---|
| E34 | Per-turn routing: **$16.68 vs $18.38** (**9%** saving), quality **86.9% → 80.7%**; cache rewrite **435k vs 197k** tokens | **[C]** | Single vendor, one workload |
| E35 | Bito Governor: **44–93%** savings, **78.5–84.2%** quality; "independent verification not present" | **[C]** | The report grades its own source here — good practice |
| E36 | Local squad: Codestral 22B on 12 GB, Qwen2.5-Coder 14B + DeepSeek-R1 14B on 16 GB, Devstral Small 2 24B on 24 GB; ~**80%** routine edits local, **10–20%** escalated | **[C]** | Practitioner reports |
| E37 | Tool pricing (Claude Pro $20 / Max $100–200; Codex Go $8; Cursor $8–200; Copilot $10–100; OpenHands Teams $499–500/mo; Devin $20–200) | **[X]** | Volatile; verify before any purchase decision |

### I · Market

| ID | Claim as reported | Grade | Note |
|---|---|---|---|
| E38 | Claude Code **66%** and Copilot **59%** "coding-agent share" among SO 2026 users | **[C]** | Percentages of what denominator? Multi-select usage, most likely — the label "share" is ambiguous and the two cannot both be exclusive |
| E39 | Google ended free Gemini CLI (Jun 2026), made Jules read-only (11 Nov 2026), scheduled shutdown (31 Dec 2026); Aider minimally maintained after Aug 2025 | **[B]** | Consolidation events; check current state |
| E40 | agenticskills.io tracks **201** curated skills and **178** MCP servers across **9** agent platforms | **[C]** | Directory marketing, but a useful sampling frame |

## 4. What the evidence does and does not support

| Proposition | Supported? | Why |
|---|---|---|
| AI raises individual task throughput in many settings | **Partly** | Strong in surveys; the one RCT on experts found the opposite |
| AI raises delivery instability absent strong controls | **Yes, directionally** | DORA + rework metric + GitClear |
| Self-reported productivity is unreliable | **Yes** | METR perception gap is unusually clean |
| Public benchmarks are contaminated | **Yes** | Two independent audits described |
| Specifications improve outcomes on complex features | **Weakly** | One 50-ticket consultancy test |
| Specifications are net-negative on bug fixes/refactors | **Weakly** | Same test; plausible mechanism (ceremony > uncertainty) |
| Spec-as-source (no manual edits) is brittle | **No** | Single anecdote (Tessl pivot) |
| The eight-phase pipeline outperforms a simpler loop | **Not tested** | No study in the report compares pipelines end-to-end |
| Independent-model review catches more defects | **No** | Recommended on principle; no measurement cited |
| Cache-aware routing saves money without quality loss | **Not established** | One vendor test where *naive* routing failed; the alternative is unmeasured |
| Sandboxing reduces prompt-injection impact | **Yes, mechanically** | But no attack-success-rate benchmark is cited |
| Agentic SRE is safe when gated | **Plausible, untested** | Three-stage rollout is a design, not a result |

## 5. Threats to validity

1. **Inference gap (the big one).** Evidence about *AI in general* is used to justify a *specific
   pipeline*. The report never cites a controlled comparison of its own architecture.
2. **Survivorship and selection.** Heavy AI users ship more durable code (E13) — because strong
   engineers adopt early, not necessarily because the tools cause durability.
3. **Definition drift.** "Using AI" ranges from tab completion to autonomous agents; surveys
   (E4, E38) blur this, so adoption percentages are not comparable across years.
4. **Vendor interest.** GitClear sells code analytics, Larridin sells turnover metrics, Harness
   sells DevSecOps, Bito sells routing. Each finding conveniently indicts the problem the vendor
   solves. GitClear's own cohort result (E13) cuts against its headline — a point in its favour.
5. **Secondary recycling.** Several numbers (E7, E8, E9, E15) reach the report through
   aggregator blogs. Each hop can strip the sample size.
6. **Benchmark contamination is not symmetric.** Contamination inflates scores; a broken task
   *deflates* them. Both are reported here, which makes the "benchmarks are useless" conclusion
   stronger than either alone.
7. **Time decay.** Model names, prices, and platform status (E37, E39) have a half-life of weeks.
   The architecture has a half-life of years. Do not confuse the two.

## 6. Numbers worth memorising

| Number | Meaning |
|---|---|
| **+19% / −20%** | Measured slowdown vs believed speedup (METR) |
| **42 vs 36 of 50** | Spec-anchored vs no-spec merge rate (Uvik) |
| **+81% / −70% / +47% / −74%** | Duplication / refactoring / error masking / long-term edits (GitClear) |
| **3–6×** | Agent PR size relative to human PRs |
| **+91%** | Review time increase in high-adoption teams (Faros) |
| **48%** | Developers who trust AI only when they can verify it (SO 2026) |
| **~30%** | SWE-bench Pro public tasks found broken |
| **435k vs 197k** | Cache tokens rewritten when routing per turn |
| **<200 / <500 lines** | `AGENTS.md` / `SKILL.md` size guidance |
| **12–18% vs 4–6%** | 30-day code turnover, AI vs human (Larridin) |

## 7. How I would strengthen this evidence base

See `12-critical-analysis.md` §5 for seven proposed experiments. The single highest-value one is a
pre-registered, multi-model, multi-language replication of the Uvik design with **review time and
30-day turnover** as co-primary outcomes — because those are the numbers the whole argument turns
on and the ones currently measured worst.

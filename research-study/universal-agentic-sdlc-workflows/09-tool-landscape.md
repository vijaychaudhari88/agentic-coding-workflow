# 09 · Tool Landscape, Late 2026

**Source pages:** 12–14
**Purpose:** reconstruct the market map, separate durable structure from perishable specifics, and
give a selection method that survives the next release cycle.

> **Read this file as a snapshot, not a reference.** Model names, prices, and product status in this
> market change monthly. The report itself notes three product shutdowns in six months. The
> *categories* and the *selection method* are the durable parts.

---

## 1. Three strata

| Stratum | What it is | Why it wins | Why it loses |
|---|---|---|---|
| **Terminal-first CLI agents** | `claude`, `codex`, `opencode`, `goose`, `agy` | Autonomous multi-file work, CI automation, SSH/phone access, composable with git and tmux | No visual diff; weaker inline completion; terminal literacy required |
| **AI-native IDEs** | Cursor, Copilot, Windsurf, JetBrains AI, Kiro | Low-friction editing, tab completion, visual diffs, in-editor agents | Locked to a GUI; weaker for batch/CI; request caps |
| **Multi-agent control planes** | OpenHands, Factory, Opsera, Nimbalyst | Orchestration, RBAC, audit, parallel sessions, large-codebase indexing | Integration cost; another system to operate |

The report's observation: CLI agents became **dominant for autonomous multi-file work and CI
automation**, while IDEs remain favoured for **low-friction editing**. That split is stable even as
the products change.

## 2. The core table

| Category | Tool | Models / BYOK | Pricing & licence | Best fit & caveats |
|---|---|---|---|---|
| **CLI agent (market leader)** | **Claude Code** | Anthropic only (Fable 5.2, Opus 4.8/5.5, Sonnet, Haiku) | Claude Pro $20, Max $100, Ultra $200/mo, or API; closed client | 66% coding-agent share among SO 2026 users; strongest for deep refactors, `/batch`, Stop hooks. Caveats: `/effort` settings matter (an AMD AI director reported a 67% drop across 6,852 sessions before `/effort max`), and vendor lock-in |
| **CLI + cloud agent** | **OpenAI Codex** | OpenAI only (GPT-5.4/5.6/6.x) | Free limited tier, Go $8, Plus $20, Pro $100–500/mo; CLI Apache-2.0 | Cited as 2–3× more token-efficient than Claude Code; 87.5% PR merge rate in the Apr 2026 study; strong parallel cloud sandboxes |
| **Open-source CLI / TUI** | **OpenCode** | 75+ providers, full BYOK + local models | Free, MIT (pay API or OpenCode Zen gateway) | Strongest vendor-neutral OSS choice: TUI, desktop, IDE extension, session snapshots/revert, subagents |
| **Extensible OSS agent** | **Goose** (AAIF) | Any LLM / local / MCP-native | Free, Apache-2.0 | Built for teams creating custom DevOps hooks, `goose review` pipelines, local-first enterprise agents |
| **Google agent platform** | **Antigravity** (`agy`) | Gemini 3.5 Flash, Gemini, Claude, gpt-oss | Free weekly tier; Google AI Pro/Ultra; API key; closed | Replacing Gemini CLI and Jules (Jules shut down 31 Dec 2026); up to 5 parallel agents in-editor |
| **AI-first IDE** | **Cursor** | Multi-model (Claude, GPT, Gemini, Grok) + BYOK | Free, Plus $8, Pro $20, Prem $30, Super $100, Ultra $200/mo | Best single-session GUI editing, Tab autocomplete, Composer, Live Apps, Cloud Agents; fast-request caps bite heavy use |
| **Cross-IDE standard** | **GitHub Copilot** | Multi-vendor (Claude, GPT, Gemini) + enterprise BYOK | Free, Pro $10, Pro+ $39, Max $100/mo, Business $19/seat | 59% coding-agent share among SO 2026 users; unmatched $10 entry value and reach across VS Code, JetBrains, Xcode, Neovim, Actions |
| **Multi-agent control plane** | **OpenHands** | Any LLM or external agent via **ACP** (Claude Code, Codex, Gemini) | Free MIT self-hosted; Teams $499–500/mo; Enterprise custom | Best OSS factory layer for local/VM/cloud automation, with Large Codebase SDK and Enterprise RBAC/audit |
| **Parallel session workspace** | **Nimbalyst** | Wraps Claude Code & Codex sessions | Free for individuals (MIT) | Kanban workspace managing parallel worktrees, plans, diffs, and mobile review on Mac, Windows, Linux, iOS |

**Beyond the table:** Windsurf ($15/mo Pro), Cline (open-source BYOK VS Code extension), JetBrains AI
(deep Java/Python intelligence), Devin ($20 Pro, $200 Max, Teams from $80, Cognition SWE-2 Flash
model, managed cloud sessions).

## 3. What consolidation tells you

| Event | Date | Implication |
|---|---|---|
| Google ended free consumer Gemini CLI access | Jun 2026 | Free tiers are a customer-acquisition phase, not a strategy |
| Google Jules moved to read-only | 11 Nov 2026 | A cloud agent can be de-featured while you depend on it |
| Jules scheduled for shutdown | 31 Dec 2026 | **Seven weeks from read-only to shutdown** |
| Aider maintenance minimal | after Aug 2025 | Leading OSS projects can stall; OSS is not automatically durable |
| Antigravity replaces both Gemini CLI and Jules | 2026 | Platform strategy consolidates; users migrate or lose |

**The lesson:** choose tools with an **exit path**, not tools with a roadmap. Concretely: rules in
`AGENTS.md` (portable), skills in `SKILL.md` (portable), capabilities behind MCP (portable), and a
CLI that works over SSH (portable). Then a shutdown is an inconvenience rather than a migration
project.

## 4. Skills and MCP ecosystem

**Directory scale:** agenticskills.io tracks **201** curated skills and **178** MCP servers across
**9** agent platforms [E40].

**High-leverage skills named by the report:**

| Skill | Author | Why it matters |
|---|---|---|
| **MCP Builder** | Anthropic | Build the capability layer itself |
| **Claude API** | Anthropic | Correct API usage without doc-hunting |
| **react-best-practices** | Vercel | Encodes framework conventions the model would otherwise guess |
| **deploy-to-vercel** | Vercel | Deployment as a repeatable procedure |
| **Static Analysis** | Trail of Bits | Wraps CodeQL, Semgrep, SARIF — security as a skill, not a hope |
| **systematic-debugging** | Community | A procedure for a task models do badly ad hoc |
| **webapp-testing** | Community | Browser verification as a skill |
| **Impeccable / frontend-design / ui-ux-pro-max** | Community | Design systems the agent can apply consistently |

**High-impact MCP servers:** **Context7** (live, version-accurate package documentation — directly
addresses the "model invents an old API" failure), **@playwright/mcp** (web), **MobileBuildMCP**
(Apple), **@mobilenext/mobile-mcp** / **adb-mcp** (Android), plus official servers for GitHub, Linear,
Jira, Terraform, Prometheus, Loki, Kubernetes, Supabase.

**The pattern:** the highest-value skills encode *conventions and procedures* the model cannot infer;
the highest-value MCPs provide *live ground truth* the model cannot memorise. Both attack the same
root cause — missing context.

## 5. Selection rubric (my synthesis)

Do not select on benchmark scores. Select on these seven tests, in order:

| # | Test | Pass condition | Why it ranks here |
|---|---|---|---|
| 1 | **Portability** | `AGENTS.md`, skills, and MCP config work unchanged if you switch | Avoids the shutdown scenario |
| 2 | **Access** | Runs over plain SSH in tmux; no GUI required | Enables phone/remote/CI use |
| 3 | **Verification hooks** | Stop hooks, exit codes, CI integration, headless mode (`-p`/`exec`) | Without this, phase 5 is impossible |
| 4 | **Private eval** | Beats alternatives on **your** 20-ticket set | The only benchmark that is not contaminated |
| 5 | **Cache economics** | Stable per-thread caching; no forced mid-thread model switch | Direct cost control |
| 6 | **Governance** | Sandbox story, audit logs, RBAC, data-retention terms | Security and procurement |
| 7 | **Price shape** | Predictable at your usage, not just cheap at demo scale | Request caps and overage are where budgets die |

**A note on "share" numbers.** The report says Claude Code has 66% and Copilot 59% "coding-agent
share among SO 2026 users" [E38]. Those cannot both be exclusive shares; they are almost certainly
multi-select usage percentages. Treat them as popularity signals, not market share, and never as
quality evidence.

## 6. What I take from this section

1. **The market is consolidating faster than teams can migrate.** The only defence is portable
   artefacts — which is exactly what the architecture section prescribes. The two sections are the
   same argument.
2. **CLI + control plane is the durable pairing.** CLI for the agent loop; a control plane for
   orchestration, audit, and RBAC. IDEs are for humans.
3. **Open source is not a durability guarantee.** Aider's stall and Antigravity's consolidation show
   both proprietary and OSS projects can vanish. Pin versions; keep exit paths.
4. **The skills/MCP ecosystem is where leverage now lives**, not in the model. A good static-analysis
   skill changes outcomes more than a marginal model upgrade.
5. **Benchmarks are marketing.** The report documents why (contamination, broken tasks). The private
   20-ticket eval is the only defensible procurement instrument.
6. **Pricing tables rot in weeks.** Budget on shape (per-seat + usage caps + cache behaviour), not on
   the number in a blog post.

## 7. Open questions

- Which CLI agent will still exist in 12 months, and does the answer change the architecture? (It
  should not.)
- Does Antigravity's multi-model support survive contact with Google's incentive to prefer Gemini?
- How do control planes (OpenHands, Factory, Opsera) differ in audit granularity — the feature that
  matters for regulated teams?
- Are directory-listed skills reviewed at all, or is "curated" a marketing word?
- What happens to teams that standardised on Jules or Gemini CLI in 2025?

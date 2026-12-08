# 15 · Cross-Reference: Report Constructs → Repositories in This Workspace

**Purpose:** connect the report's abstract constructs to concrete code already cloned and mapped
here, so the study can be checked against implementations rather than taken on faith.

All paths are relative to the workspace root
`/data/user/0/ai.antigem/files/home/projects/agentic coding workflow`.
Per-repo detail lives in [`mapping-results/by-repo/`](../../mapping-results/by-repo/) and the source
checkouts in `temp_repos/`.

---

## 1. Where the architecture already exists locally

| Report construct | Local repository | What to inspect | Why it matters |
|---|---|---|---|
| `AGENTS.md` / `CLAUDE.md` instruction files | [`claude-code`](../../mapping-results/by-repo/claude-code/README.md) | `CLAUDE.md`, `AGENTS.md`, config files | The reference implementation of the rules layer |
| `SKILL.md` pack format | [`superpowers`](../../mapping-results/by-repo/superpowers/README.md) (17+ skills), [`agent-skills`](../../mapping-results/by-repo/agent-skills/README.md) (26+), [`skills`](../../mapping-results/by-repo/skills/README.md) (25+), [`plugins`](../../mapping-results/by-repo/plugins/README.md) (pstack, 40+) | `skills/*/SKILL.md`, frontmatter, `scripts/` | Compare real frontmatter against the portability rules in `03` §2.2 (`allowed-tools` as a string, one-level paths) |
| Multi-platform MCP/plugin manifests | [`superpowers`](../../mapping-results/by-repo/superpowers/README.md) (13 platforms), [`elephant-goldfish-model`](../../mapping-results/by-repo/elephant-goldfish-model/README.md) (7) | `.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `gemini-extension.json`, `.opencode/plugins/` | Shows what "portable" looks like in practice — and how much per-platform glue it needs |
| Hooks / deterministic gates | [`superpowers`](../../mapping-results/by-repo/superpowers/README.md) | `hooks/session-start`, `hooks/hooks.json`, `hooks/hooks-cursor.json` | Concrete Stop/session hook patterns (report §Phase 5, layer 1) |
| CLI agent entry points | [`claude-code`](../../mapping-results/by-repo/claude-code/README.md), [`OpenHands`](../../mapping-results/by-repo/OpenHands/README.md), [`aider`](../../mapping-results/by-repo/aider/README.md) | CLI tools, `index.js`, `main.py` | Headless invocation patterns for CI |
| Control plane with ACP | [`OpenHands`](../../mapping-results/by-repo/OpenHands/README.md) | Agent server, runtime, config, Helm charts | The "multi-agent control plane" category in `09` |
| Sandboxed execution | [`OpenHands`](../../mapping-results/by-repo/OpenHands/README.md) | Runtime/container config, Helm templates | How isolation is actually wired |
| Independent review separation | [`elephant-goldfish-model`](../../mapping-results/by-repo/elephant-goldfish-model/README.md) | Agent definitions, review workflows | The Elephant/Goldfish split is a design-review independence pattern — structurally the same idea as cross-family review |
| Review tooling | [`code-review-graph`](../../mapping-results/by-repo/code-review-graph/README.md) | Graph analysis config and scripts | A diff/graph-based review pass for Phase 6 |
| CI/CD automation | [`gstack`](../../mapping-results/by-repo/gstack/README.md) | 20+ config files, CI scripts | Phase 8 delivery automation |
| Observability for agents | [`langfuse`](../../mapping-results/by-repo/langfuse/README.md), [`agentops`](../../mapping-results/by-repo/agentops/README.md) | Tracing, session logs, evals | The measurement layer's instrumentation |
| Multi-persona SOP orchestration | [`MetaGPT`](../../mapping-results/by-repo/MetaGPT/README.md) | Role definitions, SOP pipeline | The closest local analogue to BMAD |
| Multi-agent frameworks | [`autogen`](../../mapping-results/by-repo/autogen/README.md), [`langchain`](../../mapping-results/by-repo/langchain/README.md), [`ruflo`](../../mapping-results/by-repo/ruflo/README.md), [`Flowise`](../../mapping-results/by-repo/Flowise/README.md), [`dify`](../../mapping-results/by-repo/dify/README.md) | Orchestration graphs | Context for the "multi-agent is unproven" critique in `12` §5 |
| Benchmark-style agent harness | [`SWE-agent`](../../mapping-results/by-repo/SWE-agent/README.md) | Agent loop, test harness | The architecture behind benchmark scores like SWE-bench |
| Browser verification | [`browser-use`](../../mapping-results/by-repo/browser-use/README.md) | Browser control layer | Local analogue of Playwright MCP |
| Agent memory | [`MemGPT`](../../mapping-results/by-repo/MemGPT/README.md) | Memory tiering | Relevant to context hygiene (`04` §4) |
| Prompt discipline / constrained generation | [`guidance`](../../mapping-results/by-repo/guidance/README.md), [`ponytail`](../../mapping-results/by-repo/ponytail/README.md) | Templates, constraints | Deterministic prompting instead of emphasis |
| Research agent | [`gpt-researcher`](../../mapping-results/by-repo/gpt-researcher/README.md) | Retrieval pipeline | The "internal retrieval" part of Phase 1 |
| Agent catalogues | [`500-AI-Agents-Projects`](../../mapping-results/by-repo/500-AI-Agents-Projects/README.md) | Index of projects | Sampling frame for patterns |

## 2. What is missing locally (and worth cloning)

| Report tool | Licence / availability | Why clone it |
|---|---|---|
| **OpenSpec** (Fission AI) | MIT | The best-performing workflow in the only SDD benchmark the report cites |
| **GitHub Spec Kit** | MIT | Greenfield SDD reference; `specify`/`plan`/`implement`/`converge` commands |
| **BMAD Method** | Open source | Multi-persona orchestration — compare with MetaGPT's SOP |
| **Goose** (AAIF) | Apache-2.0 | MCP-native agent with `goose review`; the AAIF reference client |
| **OpenCode** | MIT | Vendor-neutral TUI; the portability benchmark |
| **Kiro** | Proprietary | Cannot clone; note only |
| **MobileBuildMCP / mobile-mcp / adb-mcp** | Open source | The verification adapters for Apple/Android targets |

**Gap statement:** the workspace has excellent coverage of *agent runtimes and skill packs*, and
**no coverage of spec-driven development tooling**. Since SDD is the report's most decision-relevant
recommendation, that is the highest-value addition.

## 3. Using the local repos to test the report's claims

| Claim | Local test | Effort |
|---|---|---|
| `AGENTS.md` portability across clients | Take `superpowers`' manifests and check whether one `SKILL.md` set genuinely loads in Claude, Codex, Cursor, and Gemini without edits | Low |
| Skills frontmatter rules (`allowed-tools` string, name match, one-level paths) | Lint every `SKILL.md` in `agent-skills`, `skills`, `pstack`, `superpowers` against the rules in `03` §2.2 | Low |
| Hook determinism | Run `superpowers`' session hook and see whether it can block completion reliably | Low |
| Worktree isolation | Run two agent sessions on separate worktrees of `temp_repos/MetaGPT` and check for collisions | Low |
| Review independence | Compare `code-review-graph` output against a same-model review on the same diff | Medium |
| Cross-family review value | Same diff, Claude vs GPT vs Gemini reviewers, blind-score defect detection | Medium |
| Injection resistance | Seed a hostile README in a test repo and run an agent with and without egress deny | Medium |
| Spec tiering | Run 10 bug fixes and 10 features through `claude-code` with and without a spec template | Medium |
| Cost per durable outcome | Instrument `langfuse`/`agentops` traces and join with 30-day git survival | High |

## 4. Mapping the eight phases to local artefacts

| Phase | Local artefact that implements part of it | Still missing |
|---|---|---|
| 1 Readiness | `claude-code` (`CLAUDE.md`), `superpowers` (skills, hooks) | IDP, golden paths, retrieval index |
| 2 Triage / spec | — | Triage agent; OpenSpec/Spec Kit |
| 3 Plan / isolate | git itself (`temp_repos/*` are worktrees-ready) | `design.md`/`tasks.md` template |
| 4 Implement | `claude-code`, `OpenHands`, `aider` | Routing policy, `/effort` discipline |
| 5 Verify | `SWE-agent` (harness), `browser-use` (browser) | Held-out suite, mutation testing, diff audit |
| 6 Review | `code-review-graph`, `elephant-goldfish-model` | Cross-family reviewer wiring |
| 7 Security | `OpenHands` (sandbox/runtime) | AI-BOM, policy-as-code, egress proxy, skill scanner |
| 8 Release / SRE | `gstack` (CI/CD), `langfuse`/`agentops` (telemetry) | Replay/shadow harness, canary analysis |

## 5. What the local corpus says about the report's market claims

The 28 mapped repositories are a biased but useful sample of the ecosystem:

- **Skills are everywhere and standardising** — four independent packs (superpowers, agent-skills,
  skills, pstack) all converged on `SKILL.md`. This supports E23's direction even if the install
  count is unverifiable.
- **Per-platform plugin glue is still required** — superpowers ships 13 platform manifests. That is
  the opposite of "write once, run anywhere": the *content* is portable, the *packaging* is not.
  This is a significant nuance the report understates.
- **MCP adoption is real but shallow** — most repos ship one or two plugins, not a deep capability
  layer. The report's MCP-centric architecture is ahead of the average repository.
- **Spec-driven tooling is absent from this sample** — consistent with the report's implication that
  SDD is a 2026 arrival, not an established default.
- **Aider's decline is visible in the corpus** — it is mapped here as a mature agent, and the report
  says its maintenance stalled after August 2025. A reminder that the tooling layer is perishable.

## 6. Recommended next actions

1. **Clone OpenSpec and Spec Kit**, map them into `mapping-results/`, and read their prompt
   structures against `05`.
2. **Lint every local `SKILL.md`** against the portability rules — a one-hour task that produces a
   concrete defect list.
3. **Build the 20-ticket eval** from `temp_repos` history (closed issues with merged fixes) — this is
   the single most reusable artefact the report recommends.
4. **Wire one verification MCP** (Playwright against `browser-use`'s test app) and confirm the
   accessibility-snapshot claim in `03` §4.
5. **Run the cross-family review experiment** (`12` E-6) using `code-review-graph` as the harness.
6. **Add a worktree convention** to the workspace (`wt/<ticket>`), so parallel agent work stops
   sharing a checkout.

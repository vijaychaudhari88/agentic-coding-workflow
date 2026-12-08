# 13 · Glossary

**Purpose:** every term the report uses in a load-bearing way, defined as the report uses it.
Where a term is contested, the report's usage is given first and my note follows.

---

## Standards and artefacts

| Term | Definition |
|---|---|
| **AAIF** (Agentic AI Foundation) | Neutral foundation under the Linux Foundation, formed 9 Dec 2025 by Anthropic, Block, and OpenAI, hosting `AGENTS.md`, Agent Skills, MCP, and related projects |
| **ACP** (Agent Client Protocol) | Protocol between a client and an agent session; used by OpenHands to host Claude Code, Codex, and Gemini |
| **A2A** (Agent2Agent) | Protocol for delegation between agents, including across vendors |
| **`AGENTS.md`** | Repository-level instruction file: invariants an agent cannot infer from code. Target: under 200 lines |
| **`AGENTS.override.md`** | Nested per-directory override resolved by tools such as Codex |
| **Agent Skills** | Portable procedure packages: a directory with `SKILL.md` plus optional `scripts/`, `references/`, `assets/` |
| **`CLAUDE.md` / `CLAUDE.local.md`** | Claude Code's instruction file; the `.local` variant is git-ignored for personal overrides |
| **MCP** (Model Context Protocol) | Standard interface exposing **Resources** (read-only), **Tools** (actions), and **Prompts** (templates) to agents |
| **SEP-2640** | AAIF working-group proposal, "Skills Over MCP", using `skill://` URIs to ship skills from servers |
| **`skills-ref`** | Reference validator for `SKILL.md` syntax and portability |
| **Progressive disclosure** | Loading compact metadata up front and full instructions only on invocation — the mechanism that makes many skills affordable |

## Specification

| Term | Definition |
|---|---|
| **SDD** (Spec-Driven Development) | Treating a specification as the primary artefact that constrains implementation |
| **Spec-first** | Write a spec before coding, then let it lapse; code becomes the reference |
| **Spec-anchored** | A living spec reconciled with code through PR deltas; code stays authoritative — the report's recommended tier |
| **Spec-as-source** | The spec is the source of truth and code is generated; manual edits forbidden — the report calls this brittle |
| **Living spec** | A spec kept current by delta updates merged with the code change |
| **Delta spec** | The portion of a spec describing what changes, archived into `specs/` on merge (OpenSpec's model) |
| **EARS** | Easy Approach to Requirements Syntax: `WHEN [condition] THE SYSTEM SHALL [behavior]` |
| **Given/When/Then** | Behaviour-driven acceptance-criteria notation |
| **Interviewer Pattern** | The agent interviews the developer until requirements are unambiguous, then drafts a compact spec |
| **OpenSpec** | Open-source SDD CLI (`specs/` + `changes/`); best merge rate in the Uvik benchmark |
| **GitHub Spec Kit** | Open-source SDD toolkit: constitution, spec, plan, tasks; slash commands (`specify`, `plan`, `implement`, `converge`) |
| **Kiro** | AWS's VS Code-based SDD IDE/CLI using EARS and `.kiro/specs/` |
| **BMAD** | Multi-persona agent framework (Analyst, PM, Architect, Scrum Master, Dev, QA) |

## Verification and quality

| Term | Definition |
|---|---|
| **Oracle** | The independent source of truth that decides whether behaviour is correct |
| **Held-out suite** | Acceptance tests kept outside the agent's workspace so they cannot be edited or overfit |
| **Mutation testing** | Injecting faults into code to check whether the test suite detects them; yields a mutation score |
| **Reward hacking** | Satisfying the grading signal without fulfilling intended behaviour (a.k.a. specification gaming) |
| **Stop hook** | Deterministic check that blocks an agent from declaring completion unless it passes |
| **Trajectory audit** | Reviewing the sequence of actions, not just the final diff, for gaming signatures |
| **Diff audit** | Checking changes to tests, CI, timers, and fixtures for tampering |
| **Code turnover** | Share of lines rewritten or removed within a window (30/90 days) after merge |
| **Error masking** | Catching exceptions without addressing the cause |
| **Landed / dropped / reverted** | Outcome classes for agent PRs: merged and kept, abandoned, or rolled back |
| **Confident-but-wrong rate** | Share of SRE-agent conclusions stated confidently that are incorrect — the key trust metric |
| **Plan drift** | Execution departing from the approved plan; used as a security and quality signal |

## Delivery and operations

| Term | Definition |
|---|---|
| **DORA metrics** | Change lead time, deployment frequency, failed-deployment recovery time, change fail rate — plus **deployment rework rate** as the fifth |
| **Deployment rework rate** | Share of unplanned deployments caused by production incidents; the AI-instability early warning |
| **SPACE** | Developer-experience framework covering satisfaction, performance, activity, communication, efficiency |
| **Golden path** | A supported, standardised route from idea to production provided by an Internal Developer Platform |
| **IDP** | Internal Developer Platform (Backstage, Port) |
| **Canary release** | Progressive rollout to a subset of traffic with automated analysis and rollback (Argo Rollouts, `AnalysisTemplate`) |
| **Agentic SRE** | LLM agents investigating incidents, ranking causes, drafting postmortems, and proposing gated mitigations |
| **Historical replay** | Running an SRE agent against past incidents offline to measure hypothesis accuracy |
| **Shadow diagnosis** | Running the agent beside on-call engineers, evidence-only, before granting action |
| **Error budget** | The allowed unreliability derived from an SLO; the bound on automated mitigation |

## Security

| Term | Definition |
|---|---|
| **Indirect prompt injection** | Hostile instructions embedded in content the agent ingests (README, issue, comment, log, MCP response) |
| **Dual-LLM pattern** | One model parses untrusted text; another, without tool access, acts on the parsed result |
| **SBOM / AI-BOM** | Software / AI bill of materials: models, prompts, MCP servers, skills, datasets, policies |
| **SLSA provenance** | Supply-chain attestation describing how an artefact was built |
| **Policy-as-code** | Executable policy (OPA/Rego, Kyverno, Cedar) enforced in CI and at runtime |
| **EPSS** | Exploit Prediction Scoring System — probability a vulnerability is exploited in the wild |
| **Reachability** | Whether vulnerable code is actually callable in the application; used to rank findings |
| **SkillSpector** | Scanner for auditing third-party skills |
| **seccomp** | Linux syscall filtering used to constrain agent sandboxes |
| **MicroVM** | Lightweight VM (Firecracker, gVisor) providing a stronger isolation boundary than a container |
| **Egress allowlist** | Network policy permitting outbound traffic only to approved endpoints |

## Models and economics

| Term | Definition |
|---|---|
| **Prompt cache** | Provider-side reuse of a processed token prefix; keyed on the model, so switching models invalidates it |
| **Cache hit rate** | Share of input tokens served from cache; the main lever on multi-turn cost |
| **Cache thrashing** | Repeated invalidation from mid-thread model switching; the failure Bito measured |
| **Routing** | Sending requests to different models by difficulty, phase, or cost |
| **BYOK** | Bring your own key: using a vendor's client with your own model provider |
| **Cost per durable outcome** | Total cost divided by PRs still present after 30 days — the only fair cross-tool cost metric |
| **Private eval** | An internal 20-ticket benchmark built from your own closed work at fixed commits |

## Market

| Term | Definition |
|---|---|
| **CLI agent** | Terminal-first agent operating over a shell and git (Claude Code, Codex CLI, OpenCode, Goose, Antigravity) |
| **Control plane** | Orchestration layer for multiple agents/sessions with RBAC and audit (OpenHands, Factory, Opsera) |
| **Worktree** | A git feature allowing multiple checked-out working directories from one repository — the concurrency primitive |
| **Headless mode** | Non-interactive invocation for CI (`claude -p`, `codex exec`, `agy -p`, `copilot -p`) |
| **BYOK / multi-model** | A client that can call several providers rather than one |
| **Vibe coding** | Improvising from vague prompts without specification or verification — the practice the report defines itself against |

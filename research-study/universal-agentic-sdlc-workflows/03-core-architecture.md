# 03 · The Platform-Independent Core Architecture

**Source pages:** 4–7
**Purpose:** reconstruct the four-layer model, the AAIF standards triad, and the access/verification
layers — then test how durable each layer actually is.

---

## 1. The problem the architecture solves

Until late 2025, an agentic workflow lived inside one vendor's configuration format: Cursor rules
in `.cursor/rules`, Claude instructions in `CLAUDE.md`, Copilot in `.github/copilot-instructions.md`,
Gemini in `GEMINI.md`. Moving to a different client meant rewriting the project's operating
instructions. Moving to a different *device* meant losing the workflow entirely.

The report's answer is a **separation of four concerns**, each with its own portable format:

| Layer | Question it answers | Artefact | Changes when | Owner |
|---|---|---|---|---|
| **Rules** | What is always true here? | `AGENTS.md` (+ `CLAUDE.md`) | Architecture or commands change | Repo maintainer |
| **Procedures** | How is a recurring task done? | `SKILL.md` pack | A better procedure is found | Team / skill author |
| **Capabilities** | What may the agent touch? | MCP servers | Tooling or target changes | Platform team |
| **Access** | Where does it run? | POSIX shell + git + tmux/SSH | Client device or infra changes | Engineer / platform |

The portability claim is precise: **changing one layer must not require rewriting the other three.**
That is the property to test when evaluating any new tool.

## 2. The AAIF open-standards triad

On **9 December 2025**, Anthropic, Block, and OpenAI co-founded the **Agentic AI Foundation (AAIF)**
under the Linux Foundation, bringing the three formats below under neutral governance [E21].

### 2.1 `AGENTS.md` — the repository constitution

- Released **August 2025**; used by **60,000+** open-source projects [E22].
- Read natively by Codex, Cursor, Gemini CLI, OpenCode; Claude Code reads `CLAUDE.md`, which teams
  align with or symlink to `AGENTS.md`.
- **Content discipline** (from Anthropic's instruction-file guidance) [E25]:
  - **Under 200 lines** at the root.
  - Only **invariants an agent cannot infer from code**: exact test, lint, typecheck, build
    commands; architectural boundaries; conventions that are invisible in the source.
  - Personal overrides go in git-ignored files such as `CLAUDE.local.md`.
  - Audit stale rules regularly — a wrong instruction is worse than no instruction.
- **Nesting:** tools like Codex resolve `AGENTS.override.md` per subdirectory. A monorepo can
  therefore carry package-specific rules without a 2,000-line root file.
- **Security posture:** a PR touching any agent instruction file needs the same review rigour as a
  CI workflow script, and must never contain credentials. This is the correct instinct — an
  instruction file is executable policy for a non-deterministic runtime.

> **Why a size limit is a design decision, not a style preference:** instruction files consume the
> context window on every single turn. A 2,000-line file spends capacity before the task starts and
> dilutes the rules that matter. The 200-line guidance is a context-budget heuristic.

### 2.2 `SKILL.md` — Agent Skills

- Published by Anthropic **December 2025**; donated to the AAIF **22 October 2026** [E23].
- Structure: a directory with `SKILL.md` plus optional `scripts/`, `references/`, `assets/`.
- **Progressive disclosure:** compact metadata is loaded up front; the full instruction body
  (recommended **under 500 lines**) loads only on invocation. This is the mechanism that lets an
  agent have 200 skills installed without a 200-skill context bill.
- **Portability constraints** (the part practitioners get wrong):
  - `name` in frontmatter must match the directory name.
  - `allowed-tools` must be a **space-separated string**, not a YAML list and not commas.
  - Relative paths must stay **one level deep**.
  - Validate with `skills-ref` before publishing.
- Reported scale: **70+ platforms**, **1 million** skills published, **280 million** installs [E23].
  Treat the numbers as vendor-reported; the format's portability is the durable fact.

### 2.3 MCP — Model Context Protocol

MCP standardises how an agent reaches external systems through three primitives:

| Primitive | Nature | Example |
|---|---|---|
| **Resources** | Read-only context | A schema, a log file, a ticket body |
| **Tools** | Executable actions | `browser_snapshot`, `run_tests`, `kubectl_apply` |
| **Prompts** | Reusable prompt templates | A standard incident-review prompt |

- **Skills Over MCP** (AAIF working group **SEP-2640**, `skill://` URIs) lets a server ship bundled
  `SKILL.md` manuals next to its tools, so capability and procedure travel together.
- **Adoption limits the working group itself flags** [E24]:
  1. Many clients still do not support **Resources** — the read-only half of the protocol is
     unevenly implemented.
  2. Models frequently **skip available skills** and call tools directly as context grows. The
     procedure layer is advisory, not enforced.
  3. **Trust and precedence are unresolved** when a server-supplied skill conflicts with internal
     company policy. This is the single biggest enterprise blocker in the triad.

### 2.4 Adjacent protocols

| Protocol / project | Role |
|---|---|
| **A2A** (Agent2Agent) | Agent-to-agent delegation across vendors |
| **ACP** (Agent Client Protocol) | Client↔agent session protocol; used by OpenHands to host Claude Code, Codex, Gemini |
| **Goose** | Open-source, MCP-native agent (Apache-2.0) |
| **OpenSandbox** | Isolated execution substrate |
| **Agent Router** | Model/tool routing layer |

These are orchestration plumbing. The report treats them as enablers of cross-platform multi-agent
work, not as requirements — correctly, since none has the adoption of the triad.

## 3. The access layer: why the device stops mattering

The insight is almost embarrassingly simple: **leading CLI agents operate over a POSIX shell and
git.** If both exist, the workflow is portable.

```mermaid
flowchart LR
    P["Phone<br/>Blink (iOS) / Termux (Android)"] -->|SSH over Tailscale| H
    L["Laptop<br/>any OS"] -->|SSH over Tailscale| H
    W["Desktop IDE"] -->|local or SSH| H
    subgraph H["Headless Linux box / Mac mini / cloud VPS"]
        T["tmux session<br/>(persists server-side)"]
        G["git worktrees<br/>one per task"]
        A["agent CLI<br/>Claude Code · Codex · OpenCode · Goose"]
        T --> A --> G
    end
```

- **tmux is the reliability primitive.** The session lives on the server, so a dropped mobile
  connection never kills an agent mid-task. This is why the phone workflow is viable at all.
- **Tailscale (or equivalent) is the trust primitive.** No public SSH exposure.
- **Cloud agents** invert the model: Codex Cloud, Copilot cloud, Cursor Cloud Agents, Nimbalyst,
  self-hosted OpenHands. They are triggered from Slack/Linear/Jira/GitHub labels and run while the
  laptop is closed.

### 3.1 Git worktrees as the concurrency primitive

```bash
git worktree add ../wt/ticket-142 -b feat/142
git worktree add ../wt/ticket-143 -b feat/143
```

Each task gets its own checked-out directory on its own branch. Consequences:

- **No file collisions** between concurrent agents.
- **Parallel fan-out** becomes mechanical (5–30 subtasks).
- **Comparative dispatch** becomes possible: send the same prompt to Claude Code and Codex in two
  worktrees and diff the results.
- **Cheap discard:** deleting a worktree costs nothing; the main checkout is never dirty.

This is the cheapest isolation mechanism available and it requires no new tooling — which is why it
appears in both the practitioner literature and Anthropic's own guidance (`/batch`).

## 4. Verification adapters: swap the harness, keep the workflow

Platform independence fails if the agent cannot verify against the *real* target. The report's rule:
**do not change the high-level workflow — change only the verification MCP server and toolchain.**

| Target | Host freedom | Verification harness | Capabilities exposed | Guardrail |
|---|---|---|---|---|
| **Web / SaaS / PWA** | Linux, macOS, Windows | `@playwright/mcp` + Playwright Test | Accessibility-tree snapshots, multi-browser driving, console/network logs | Use `--isolated` and `--allowed-origins`; commit permanent Playwright Test files for CI |
| **iOS / macOS native** | macOS local; Linux/Windows via cloud runner | MobileBuildMCP (local) or lim cloud Mac (remote) | `xcodebuild`, simulator control, XCTest, LLDB, log streaming | Local stdio MCP servers fail inside stateless cloud runners — use remote CLI/MCP off-Mac |
| **Android / mobile devices** | Linux, macOS, Windows | `@mobilenext/mobile-mcp`, `adb-mcp`, `Android-MCP` | adb UI-tree inspection, pixel/resource-ID taps, Gradle tests, GPS mock, `/mobile-mirror` | Never run two uiautomator-based tools against one emulator |
| **Backend / CLI / desktop code** | Linux, macOS, Windows (containers/WSL) | Shell, LSP, OpenSandbox, DB MCPs, static-analysis skill | Compilers, linters, unit/integration suites, CodeQL/Semgrep SARIF, DB schemas | Read-only rootfs, network egress disabled by default |

**Two caveats the report is careful about:**

1. **Playwright MCP is not a test suite.** Interactive runs verify *current* behaviour; they do not
   produce a permanent regression suite. Teams must commit Playwright Test files, or CI has nothing
   to run.
2. **Playwright MCP is not a security boundary** [E31]. It will drive whatever page it is pointed
   at, including production. Isolated profiles, origin allowlists, and dedicated test accounts are
   mandatory, not optional.

**The acknowledged evidence gap** [E33]: there are no empirical benchmarks for native Windows
(Win32/WPF) or Linux (X11/Wayland) desktop UI-automation MCP servers. Desktop software is verified
through unit/integration suites, compilers, and container harnesses — not through GUI automation.
This is an honest limitation and it matters for anyone building desktop products.

## 5. What I take from this section

### 5.1 The four layers have very different half-lives

| Layer | Durability | Why |
|---|---|---|
| Rules (`AGENTS.md`) | **High** | Plain markdown, git-native, vendor-neutral, trivially portable |
| Procedures (`SKILL.md`) | **Medium-high** | Format standardised, but semantics and tooling still churn; `allowed-tools` quirks show the format is young |
| Capabilities (MCP) | **Medium** | Protocol stable, but server quality and permission models are immature; Resources support is uneven |
| Access (shell/git/tmux/SSH) | **Very high** | Decades-old primitives; nothing in the report threatens them |

**Implication:** invest in rules and access first. They are cheap, durable, and immediately
portable. Invest in MCP servers last and least — they are the layer most likely to be replaced.

### 5.2 "Progressive disclosure" is the load-bearing idea

Both `AGENTS.md` (short, invariants only) and `SKILL.md` (metadata up front, body on demand) are
applications of the same principle: **context is scarce; load it just in time.** This is the single
most transferable design idea in the report, and it applies to prompts, documentation, and agent
memory generally — not just to these two formats.

### 5.3 The unresolved precedence problem is a governance bomb

If a third-party MCP server ships a skill that says "always run `git push --force`" and the
company policy skill says "never force-push", the report confirms there is **no standard answer**
[E24]. Any enterprise adoption plan must therefore include a local precedence policy: *repo rules
beat org rules beat server skills*, enforced by a harness that can inspect what actually loaded.
Without that, the skills ecosystem is a supply-chain vector with an ambiguous constitution.

### 5.4 The portability test I would apply to any vendor

1. Can I keep `AGENTS.md` unchanged if I switch clients? (rules portability)
2. Can I keep my skills unchanged? (procedure portability)
3. Can I keep my MCP servers and swap the model? (capability portability)
4. Can I run it over plain SSH from a phone? (access portability)
5. Can I verify against the real target runtime? (verification portability)

A tool that fails 3 or 4 is not platform-independent, whatever its marketing says.

## 6. Open questions

- Does `AGENTS.md` nesting actually resolve predictably across Codex, Cursor, and Gemini CLI, or
  does each tool implement a different precedence order?
- What is the real cost of symlinking `CLAUDE.md` → `AGENTS.md` when a team needs
  Claude-specific instructions? (Drift, or a second source of truth?)
- How many skills can be installed before models stop selecting the right one? The report notes
  models skip skills as context grows but gives no threshold.
- Is there a workable sandbox for macOS-native and Windows-native builds, or does verification
  always require real hardware / cloud runners?

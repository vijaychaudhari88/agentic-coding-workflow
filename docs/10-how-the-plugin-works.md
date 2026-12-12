# How the Allrounder Plugin Works — From Installation to Finish

**Status:** Plain-English explainer for humans and agents
**Date:** 2026-12-12
**Audience:** Anyone who wants to understand the whole system without reading the source code

---

## The Big Idea (one sentence)

**Allrounder is a set of instruction manuals for an AI coding agent.** It does not add new AI power — it forces the agent to follow a careful, step-by-step process so it does not cut corners, hallucinate success, or make a mess.

Think of it like this: a good carpenter does not just "build" — they measure twice, cut once, check the cut, and only then move on. Allrounder is that discipline, packaged as files an AI agent reads.

---

## Part 1: Before Installation — Where Everything Comes From

There are **two separate places** (called "planes"):

| Plane | What it is | Who sees it |
|---|---|---|
| **Reference plane** | 40 outside GitHub repos that were studied. A big folder (`temp_repos/`) holds copies, and a smaller verified copy (`vendor/upstream/`) holds the important files. | Only the maintainers. **You never get these.** |
| **Product plane** | The finished Allrounder files — skills, commands, templates. This is what ships to you. | Everyone who installs. |

The makers studied 40 real-world AI-agent repos, took the *good ideas* from each, and **rewrote them in their own words** into Allrounder files. They did not copy code. This is why the product can be MIT-licensed and self-contained.

A recent improvement: before shipping, the makers run a **"fidelity check"** — a build-time test that uses a special "semantic hash" (a fingerprint of the *meaning* of each file) to prove the shipped skill still matches the original source it was based on. You never see this; it is a factory quality check. See [`designs/build-time-transpiler-fidelity-verification.md`](designs/build-time-transpiler-fidelity-verification.md) for the design.

---

## Part 2: Installation — Getting It Onto Your Machine

You install from the second GitHub repo: `allrounder-workflow-plugins`. There are 4 ways:

1. **Claude Code plugin marketplace** — one command adds it.
   ```bash
   /plugin marketplace add vijaychaudhari88/allrounder-workflow-plugins
   /plugin install allrounder-workflow@allrounder-marketplace
   ```
2. **Universal skills CLI** — `npx skills add https://github.com/vijaychaudhari88/allrounder-workflow-plugins --all`
3. **Python installer** (recommended): clone the repo, then run:
   ```bash
   python3 skills/allrounder-setup/scripts/install-allrounder.py --dry-run   # preview first
   python3 skills/allrounder-setup/scripts/install-allrounder.py --target auto
   ```
   `--target auto` detects which AI tool you are using (Claude, Cursor, Gemini, Codex, etc.) and installs into the right folder. `--scope user` installs globally; `--scope project` installs into your project.
4. **`init-project.py`** inside your project — sets up the rules and ledger.

### Key details about installation

- The installer can use **symlinks** (so it stays auto-updated) or **copies**.
- It installs 12 skills, ~58 slash commands, templates, a CLI tool (`allrounder.py`), and some safety hooks.
- **Nothing external is downloaded at install time** — no need for those 40 repos. The plugin is fully self-contained.
- The plugin manifest (`.claude-plugin/plugin.json`, and equivalents for other harnesses) declares which `skills/` and `commands/` folders to load.

After installing, you run a quick check:
```bash
python3 skills/allrounder-workflow/bin/allrounder.py doctor --root .
```
This checks your workspace is ready (has the hygiene files and tools).

You also typically initialize the project with `/allrounder-init`, which creates files like `AGENTS.md` (the rules), `CONTEXT_LEDGER.md` (the state notebook), `SCOPE.md`, `GLOSSARY.md`, and scans what tools you have installed.

---

## Part 3: Using It — The Workflow Itself

When you give your agent a task, it invokes `/allrounder` or individual phase commands. Here is the heart of it.

### Step A: Classify the task (Phase 2 — triage)

The agent first asks: **"How big and risky is this?"** It assigns a **Lane** (0–3):

- **Lane 0 — tiny fix**: a typo, a small script, a change under 100 lines in fewer than 3 files. Fast path: no spec, no ceremony.
- **Lane 1 — normal task**: a clear feature or bug across a few files.
- **Lane 2 — big/complex task**: cross-component, auth, payments, schema changes, greenfield, or unclear requirements. Needs a written spec.
- **Lane 3 — AI/LLM work**: prompts, RAG, MCP, evaluations. Needs a pinned test set before tuning anything.

It also picks a **Target Profile** — which platform you are building for (web, android, macos, desktop, backend, script, ai, game, custom). This decides *how* you verify the result (e.g., browser test for web, `adb` test for Android, offline eval for AI). The 9 phases stay the same; only the verification tools change.

You can see this with:
```bash
python3 skills/allrounder-workflow/bin/allrounder.py classify --task "<describe work>" --root .
```

### Step B: The 9 Phases (the careful process)

Every task walks through some or all of these phases. Each phase has an **exit gate** — a check that must pass before moving on:

1. **Readiness** — Are the rules files in place? Is the workspace clean? (`doctor`)
2. **Triage & discovery** — Lane and profile chosen; check existing code before writing new code.
3. **Spec** *(big tasks only)* — Write a short 1-page `SPEC.md` with what you will do and — importantly — what you *won't* do (Non-Goals).
4. **Plan & isolate** *(big tasks only)* — Make an acyclic plan; give subagents their own isolated git worktrees; clear the AI's context (`/clear`) so it starts fresh.
5. **Test-first execution** — **Write a failing test first**, watch it fail, *then* write the code to make it pass. Small surgical changes only. No `TODO`/`FIXME` stubs. If two fixes fail in a row, stop and rethink.
6. **Verify on the real target** — Run the actual oracle for your platform (browser test, phone UI tree, unit tests, mutation test, offline eval). No "trust me, tests pass" — the CLI records proof (`prove-run`).
7. **Fresh review** — A brand-new AI context (with no history — a "Goldfish") reviews the work without the author's bias. Fix findings in a bounded loop (max 5 rounds).
8. **Security** — Check for secrets, destructive commands, injection risks, egress (network) rules.
9. **Release & learn** — Create a receipt tied to the exact git commit; record telemetry; convert any escaped mistake into a permanent lint rule or hook so it cannot happen again.

**Fast paths:** Lane 0 runs only 6 light phases, Lane 1 runs 7. Lanes 2 and 3 run all 9.

See [`workflows/allrounder/02-core-lifecycle-and-gates.md`](workflows/allrounder/02-core-lifecycle-and-gates.md) for the full phase contracts.

### Step C: The Deterministic Gate (the "referee")

The CLI `allrounder.py` is the ultimate referee. Commands you will hear about:

| Command | What it does |
|---|---|
| `classify` | Picks lane and profile |
| `doctor` | Checks readiness |
| `scaffold` | Creates starter rules files |
| `prove-run` | Runs a test and records a **receipt** in `.git/` (ephemeral), bound to your workspace fingerprint |
| `check-gate` | The final gate: syntax, zero stubs, no secrets, ledger integrity, receipts, artifacts |
| `verify-ledger` | Checks the state notebook |
| `check-upstream` | Maintainer-only drift watch |

The receipt system prevents false claims: if you change a file after your proof run, `check-gate` says `RECEIPT_STALE` and you must re-run the test.

---

## Part 4: The Rules That Make It Work

1. **Locate before reading** — use maps and ranged reads (≤200 lines), never dump huge files into context. Saves tokens.
2. **Preserve the prefix** — keep `AGENTS.md` under 200 lines and static (so the AI's prompt cache stays stable); put changing state in `CONTEXT_LEDGER.md`.
3. **Compact at 50–60%** — keep the AI's context lean.
4. **Self-explaining narration** — at every step the agent tells you: what phase it is in, which commands it is using, the result, and what is next.
5. **Non-interactive safety** — if the agent cannot ask a question (CI), it emits a `DECISIONS NEEDED` file and stops instead of guessing.

---

## Part 5: Updates

`/allrounder-update` does a **zero-clone delta update** — it checks SHA-256 hashes and downloads only the changed skill/command files from the plugin repo. No need to clone the whole thing.

Maintainers separately run the upstream watch to see if any of the 40 sources changed something actually adopted, and the build-time fidelity check to prove the shipped skills still match their sources.

---

## The Complete Journey (short version)

```
You install the plugin (self-contained files, no external repos)
   ↓
/init sets up your project rules and ledger
   ↓
You give the agent a task → it classifies Lane 0-3 + Target Profile
   ↓
It follows the 9 phases (skip some if small), with a gate after each
   ↓
Tests first, surgical edits, real verification, fresh-context review, security check
   ↓
check-gate runs the deterministic referee → proof receipts prevent false claims
   ↓
Ship with a commit-bound receipt; convert lessons into lint rules
   ↓
Later: /allrounder-update pulls only changed files
```

**In one line:** the plugin turns an AI agent from a fast-but-sloppy coder into a disciplined engineer that classifies the job, writes the test before the code, proves it on the real target, gets an unbiased second opinion, and shows a receipt before claiming "done."

---

## Where to read more

- [`README.md`](../README.md) — repository entry point and verification commands
- [`09-holistic-project-understanding.md`](09-holistic-project-understanding.md) — the two-plane model and four-layer stack
- [`08-upstream-source-integration.md`](08-upstream-source-integration.md) — full source-to-product pipeline
- [`06-allrounder-workflow-proposal.md`](06-allrounder-workflow-proposal.md) — why the workflow is designed this way
- [`designs/build-time-transpiler-fidelity-verification.md`](designs/build-time-transpiler-fidelity-verification.md) — the EGM-approved fidelity design
- [`../skills/allrounder-workflow/SKILL.md`](../skills/allrounder-workflow/SKILL.md) — the master skill the agent actually reads
- [`../skills/allrounder-setup/SKILL.md`](../skills/allrounder-setup/SKILL.md) — installation and setup skill

---
name: allrounder-workflow
description: Apply the universal Allrounder AI agentic coding workflow across any target (web, Android, macOS, PC desktop, backend/CLI, standalone scripts, or AI/RAG/MCP/eval tasks) using adaptive Lanes 0-3, swappable target profiles, and deterministic verification.
license: MIT
compatibility: Platform-independent AAIF Skill; supports Claude Code, Codex, OpenCode, Cursor, Gemini CLI, and Antigravity
allowed-tools: read_file edit_file write_file run_command
---

# Allrounder AI Agentic Coding Workflow

Use this workflow to handle **any software, app, script, or AI engineering task** with minimum wasted tokens and maximum deterministic verification.

## 1. Classify Lane (`0–3`) & Target Profile First
Run or follow [`workflows/allrounder/01-triage-and-lanes.md`](../../workflows/allrounder/01-triage-and-lanes.md):
- **Lane 0 · Direct / Script:** Single-file scripts, typos, `<=100`-line & `<3`-file unambiguous fixes -> 6-rung smallest-change ladder -> assertion/dry-run -> syntax/stub gate. Skip spec ceremony.
- **Lane 1 · Standard:** Clear multi-file feature/bug -> reuse check -> failing test first -> worktree/branch edit -> target oracle + diff audit.
- **Lane 2 · Spec-Anchored Architecture:** Cross-component, auth/payments, schema migration, multi-platform app, or ambiguous greenfield -> `<=2`-round interrogation -> 1-page `SPEC.md` (`EARS`/`GWT`) -> plan + reuse list -> **`/clear`** -> isolated `git worktree`(s) -> Red-Green build -> 5-layer verification -> fresh Goldfish / cross-family review + spec delta merge.
- **Lane 3 · AI / Agentic / RAG / MCP / Data:** Lock a **`>=20`-case offline eval** *before* tuning prompts/retrievers -> static `SKILL.md`/schema/prefix-cache check -> egress-safe sandbox -> paired A/B eval + transcript check.

## 2. Select Swappable Target Profile (`workflows/allrounder/03-target-profiles.md`)
Keep the **9 inclusive phases** (`workflows/allrounder/02-core-lifecycle-and-gates.md`) fixed; swap only the profile commands & Layer 4 runtime oracle:
- **Web/SaaS:** Typecheck + build + Playwright A11y tree + `browser_eval_js` bounds/contrast + console/network telemetry + permanent `.spec` tests.
- **Android:** `./gradlew` lint/unit + single-owner `adb` / UI-tree check + manifest permission diff audit.
- **macOS/Apple:** `swift test` / `xcodebuild` + `MobileBuildMCP` (or remote macOS runner from Linux/Termux) + XCTest/entitlements audit.
- **PC Desktop (Win/Linux):** Strict build + headless logic/IPC tests + Playwright WebView (Electron/Tauri) + VM/display smoke checklist.
- **Backend/CLI/Libs:** Strict compiler/types + ephemeral DB integration + held-out tests + targeted mutation testing.
- **Scripts/DevOps:** `bash -n`/`shellcheck`/`ast.parse` + `--dry-run` in `$TMPDIR` + idempotency + destructive-command safety check.
- **AI/Agents/RAG/MCP:** Static frontmatter/schema validation + fixed prompt prefix (pin 1 model per thread; delegate dirty exploration to subagents) + offline eval + injection/egress check.

## 3. Non-Negotiable Execution Invariants
1. **Locate before reading:** Use structural maps (`mapping-results/`, `graphify query`, `rg --files`) and ranged reads (`<=200` lines/call). Never load raw `node_modules/`, lockfiles, or giant AST dumps.
2. **Preserve prefix & compact early:** Keep static `AGENTS.md < 200` lines; update mutable state only in `CONTEXT_LEDGER.md` (6 sections) and `/compact` at `50%–60%`.
3. **Two-Strike Reset, Surgical Diffs & Bounded Fix Loop:** Surface assumptions before coding and keep diffs surgical (no drive-by refactors; clean up only your own diff's dead code). After 2 failed edit repairs, `/rewind` or `/clear` and rethink; cap review fix loops at 5 rounds before controller escalation.
4. **Zero-Slop Deterministic Gates:** Never leave `TODO`/`FIXME` stubs, skip security checks, or trust self-reported passes without fresh verification output (`allrounder.py check-gate` / `./scripts/check-workspace.sh`).

## 4. Modular Sub-Skills, Personas & Multi-Harness Packaging
- **Modular Skill Pack (`skills/allrounder-*/`):** Instead of one giant prompt, this workflow is packaged as modular skills: [`allrounder-setup`](../allrounder-setup/SKILL.md) plus [`allrounder-p1-substrate`](../allrounder-p1-substrate/SKILL.md) through [`allrounder-p9-release`](../allrounder-p9-release/SKILL.md) and [`token-economy`](../token-economy/SKILL.md), with full pack index at [`skills/README.md`](../README.md).
- **Modular Sub-Skills (EGM + Matt Pocock + pstack + superpowers):** Compose `bootstrap`, `brainstorm`, `draft`, `grill-with-docs`, `to-questionnaire`, `to-spec`, `to-tickets`, `architect`, `domain-modeling`, `blast-radius`, `systematic-debugging`, `diagnosing-bugs`, `dispatching-parallel-agents`, `subagent-driven-development`, `receiving-code-review`/`requesting-code-review`, `finishing-a-development-branch`, `resolve`, `unslop`, `handoff`, `ketchup`, `review-loop`, `drift-report`, `writing-skills`, `create-verification-skill`, `diagnosing-superpowers`, and `automate-me` as focused skill phases rather than one monolithic prompt, backed by composable `principle-*` micro-skills (`prove-it-works`, `boundary-discipline`, `subtract-before-you-add`, `guard-the-context-window`).
- **Shared Vocabulary & Scope:** Maintain `GLOSSARY.md` (canonical terms), `SCOPE.md` (explicit boundaries), and `writing-for-agents` conciseness rules across all skills.
- **Specialized Personas:** Fan out independent subagents (`zoom_out`, `codebase_details`, `structural`, `style`, `design_critic`, `implementation_readiness`, `inventive_catalyst`, `comprehension` Goldfish, `synthesizer`, plus `accessibility-auditor`, `web-performance-auditor`, `security-auditor`, `test-engineer`, `code-reviewer`) with `omitClaudeMd`/clean context when reviewing.
- **Anti-Rationalization & Skill Evals:** Enforce `references/` anti-rationalization checklists and verify skills with `evals/cases/*.json` (`run-evals`), `sync-shared-references`, `validate-artifact-paths`, and `staged-secret-scan`.
- **Multi-Harness Distribution & Tooling:** Package this skill with cross-platform manifests/adapters (`.antigravity-plugin/`, `.claude-plugin/`, `.codex-plugin/`, `.cursor-plugin/`, `.gemini/`, `.windsurf/`, `adapters/opencode/`, `commands/*.toml`, `docs/porting-to-a-new-harness.md`), polyglot hooks (`hooks/run-hook.cmd`), and skill-hygiene scripts (`check-frontmatter`, `link-skills`, `list-skills`, `sync-plugin-version`, `bump-version.sh`, `lint-shell.sh`) so it runs identically across harnesses.

## 5. Skill Runtime Guardrails, Receipts & Context Hygiene
- **Executable Skill CI & Isolation (`awesome-llm-apps` + `claude-code`):** Enforce 5-tier skill CI (`skill_lint`, `skill_scanner`, trigger `evals.json`, `claude plugin test`), run untrusted worker steps in `env -i` / `mktemp -d` isolation, and apply readable-ceiling privacy/egress checks.
- **Lightweight Context & Sync (`ponytail`):** Inject a `<=2KB` zero-dependency `SessionStart` symbol/capability map, verify mirrored rule/skill files with `check-rule-copies` byte-equality checks, and track intentional trade-offs using `shortcut: <ceiling>, <trigger>`.
- **Pre-Tool Guards & Cryptographic Receipts (`gstack`):** Run `check-careful` (destructive-command guard) and `check-freeze` (write-lock during review/verification), and bind completion to SHA-256 `verify-gate` and commit-bound `ship-receipt` artifacts.
- **Scoped Reads, Binary Guards & Hook Hygiene (`Claude-Code-Game-Studios` + `superpowers`):** Read large docs by single `# Heading` section (`md-section`), block edits to binary/compiled assets, and skip heavy `SessionStart` bootstrap in child subagents via `session.parentID`.

## 6. Self-Explaining Step Narration (Required at Every Step)
Never leave the user guessing where the workflow is or which command to invoke. At every active phase/step, include a concise **4-part status update** (respecting `/allrounder-focus-mode` brevity when enabled):
1. **Current Step (`Phase N/9 — <Name>` · Lane `<0–3>` · Profile `<A–H>`):** 1-sentence plain-English explanation of what this step does and why.
2. **Relevant Slash Commands & Tools (What to Use & For What):** List `1–3` `/allrounder-*` commands (plus any active `ECOSYSTEM_TOOLS.md` tool) relevant to this step with a short description of what each does.
3. **Result / Exit Gate:** Observed outcome of the step's checks or artifact.
4. **Next Step (`Next ->`):** State the exact next phase/command in the active Lane and whether user input or approval is required before continuing.

> **Standalone CLI Path Note:** When working in an external repository that does not contain `workflows/allrounder/bin/allrounder.py`, invoke the installed copy under `<skills_dir>/allrounder-workflow/bin/allrounder.py` (and rely on `check-gate --root .` where repo-local `./scripts/check-workspace.sh` is absent).

# 06 · Allrounder AI Agentic Coding Workflow Proposal

Synthesized directly from the **33 reference checkouts** (`temp_repos/`), **29 Graphify AST graphs**, and **both evidence-graded deep studies** (`universal-agentic-sdlc-workflows` and `token-economy-optimization`), this proposal defines a **single universal workflow** capable of driving **Web apps, Android apps, macOS/Apple apps, PC desktop apps (Windows/Linux), backend/CLI software, standalone scripts/DevOps, games/embedded/extensions, and AI/LLM/RAG/MCP/eval tasks** without sacrificing speed on small changes or reliability on complex builds.

---

## 1. Why Existing Single-Style Workflows Fail Across Targets

| Failure Mode Seen Across Corpus | Root Cause | Allrounder Workflow Solution |
|---|---|---|
| **Ceremony tax on scripts & simple bug fixes** | Spec-heavy pipelines (`BMAD`, rigid SDD) force specs on 20-line fixes (`05-spec-driven-development.md` [E18]) | **Adaptive Lanes `0–3`**: script/localized fixes (`<=100` lines, `<3` files) fast-path **Lane 0** with zero spec ceremony |
| **Maintenance & duplication explosion on complex features** | Vibe-coding without architecture (`+81%` duplication, `-70%` refactoring, `+91%` review time) | **Lane 2** mandates module reuse check, `1`-page `SPEC.md` (`EARS`/`GWT`), `/clear`, parallel `git worktree`s, and PR deltas |
| **Platform breakage off-web** | Workflows assume Node/browser only (`adb` lock races on Android, local stdio Mac failure off-Mac, host pollution on desktop, non-writable `/tmp` on Termux) | **Swappable Target Profiles** (`web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom`) keep all **9 Phases** unchanged while swapping build, sandbox, and Layer 4 runtime oracle |
| **False "tests pass" & validation bias** | Self-reported completion, deleted assertions, or same-model review | **5-Layer Oracle + Fresh-Context Goldfish / Cross-Family Review** + commit-bound ship receipts + deterministic `check-gate` |
| **AI/LLM/Agent self-delusion** | Tuning prompts/routers without pinned baselines (`Bito` per-turn cache thrashing `-6.2` quality, self-report evals) | **Lane 3** requires a pinned `>=20`-case offline eval first, static prefix caching, per-thread routing, and transcript-vs-claim checks |

---

## 2. Deliverable Artifacts Built in This Workspace

1. **[`../workflows/allrounder/README.md`](../workflows/allrounder/README.md)** — Architecture hub tying together the 4 orthogonal axes, 9 phases, and all 33 reference repos.
2. **[`../workflows/allrounder/01-triage-and-lanes.md`](../workflows/allrounder/01-triage-and-lanes.md)** — Complexity triage router (Lanes `0–3`), adaptive interviewer rules, Two-Strike Reset, and the 5-move context-boundary state machine.
3. **[`../workflows/allrounder/02-core-lifecycle-and-gates.md`](../workflows/allrounder/02-core-lifecycle-and-gates.md)** — Complete **9-phase** gate chain (`P1–P9`), managed harness/loop controls, bounded fix loops (`max 5`), and `/retro` rule-to-linter escalation.
4. **[`../workflows/allrounder/03-target-profiles.md`](../workflows/allrounder/03-target-profiles.md)** — Swappable Target Profiles covering **Web/SaaS/PWA**, **Android**, **macOS/Apple**, **PC Desktop (Win/Linux)**, **Backend/Systems/Libraries**, **Scripts/DevOps**, **AI/LLM/RAG/MCP/Evals**, and **Games/Embedded/Extensions**.
5. **[`../workflows/allrounder/04-verification-security-and-token-economy.md`](../workflows/allrounder/04-verification-security-and-token-economy.md)** — Five-layer oracle defense, egress/injection sandboxing, prompt-cache TTL economics, and `Clean Orchestrator / Dirty Subagent`.
6. **[`../workflows/allrounder/05-33-repo-inclusive-matrix.md`](../workflows/allrounder/05-33-repo-inclusive-matrix.md)** — Inclusive synthesis catalog taking multiple verified patterns from **every single one of the 33 cloned repos** in `temp_repos/`.
7. **[`../workflows/allrounder/templates/`](../workflows/allrounder/templates/AGENTS.template.md)** — Starter `AGENTS.template.md`, `CONTEXT_LEDGER.template.md`, `SPEC.template.md`, and `SUBAGENT_BRIEF.template.md`.
8. **[`../workflows/allrounder/bin/allrounder.py`](../workflows/allrounder/bin/allrounder.py)** + [`../workflows/allrounder/tests/test_allrounder.py`](../workflows/allrounder/tests/test_allrounder.py) — Tested zero-dependency Python CLI (`phases`, `classify`, `doctor`, `scaffold`, `check-gate`).
9. **[`../skills/allrounder-workflow/SKILL.md`](../skills/allrounder-workflow/SKILL.md)** — Portable AAIF skill for Claude Code, Codex, OpenCode, Cursor, Gemini CLI, and Antigravity.

---

## 3. Recommended Usage Loop on Any New Task

```bash
# Step 1: Route the task to its Lane (0-3) and Target Profile(s)
python3 workflows/allrounder/bin/allrounder.py classify --task "<describe work>" --root .

# Step 2: Verify host readiness & scaffold missing hygiene files (optional on new repos)
python3 workflows/allrounder/bin/allrounder.py doctor --root .

# Step 3: Implement using the active Lane rules & Target Profile Oracle

# Step 4: Run deterministic floor + syntax + secret + diff gate before claiming done
python3 workflows/allrounder/bin/allrounder.py check-gate --root . --strict-ledger --check-diff
```

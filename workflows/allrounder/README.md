# Universal Allrounder AI Agentic Coding Workflow (`v2.0`)

A single, platform-independent **9-Phase** agentic engineering workflow unifying verified mechanisms from **all 33 cloned repositories** in `temp_repos/` and both evidence-graded deep studies in [`../../research-study/`](../../research-study/README.md). It scales smoothly across **Web/SaaS/PWA**, **Android apps**, **macOS & Apple apps**, **Windows/Linux PC desktop apps**, **backend services & libraries**, **standalone scripts & DevOps**, **games/embedded/extensions**, and **AI/LLM/agent/RAG/MCP/eval tasks**.

---

## 1. Design Principle: 9 Phases, 4 Lanes, Swappable Profiles

```mermaid
flowchart TB
    IN["Incoming Task / Repo"] --> AX1["Axis 1 · Triage & Lane Router<br/>Lane 0 Script/Fix (6 phases) · Lane 1 Standard (7 phases)<br/>Lane 2 Spec-Anchored (9 phases) · Lane 3 AI/R&D (9 phases)"]
    IN --> AX2["Axis 2 · Target Profile Adapter<br/>web · android · macos · desktop<br/>backend · script · ai · game · custom"]
    AX1 --> CORE["Axis 3 · 9-Phase Inclusive Gate Chain<br/>1 Readiness → 2 Triage/Discovery → 3 Spec/Contracts<br/>→ 4 Plan/DAG/Worktree → 5 Test-First/Harness → 6 Target Oracle<br/>→ 7 Fresh Review → 8 Sandbox/Egress/AI-BOM → 9 Receipt/Telemetry/Retro"]
    AX2 --> CORE
    AX4["Axis 4 · Token Economy & Control Plane<br/>Static AGENTS.md &lt;200L · Cache-Stride Compaction · Ledger @ 50–60%<br/>Clean Orchestrator / Dirty Subagent · Deterministic Pre-Commit Floor"] --> CORE
```

1. **Right-Sized Phases by Lane (`0–3`):** **9 Phases** cover the complete lifecycle when building high-risk, multi-surface, or AI systems (`Lanes 2–3`), while **Lane 0** runs 6 lightweight steps (`P1, P2, P5, P6, P8, P9`) and **Lane 1** runs 7 steps (`P1, P2, P5–P9`) — avoiding both spec theatre on scripts and chaos on complex software.
2. **Hot-Swappable Target Profiles** (`web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom`): Phases 1–9 stay fixed when moving across Web, Android, macOS, Windows/Linux Desktop, Backend, Scripts, Games, or AI/ML/MCP — only the build command, sandbox, and Layer 4 runtime oracle swap in.
3. **All 33 Reference Repos Included:** Multiple concrete, line-verified mechanisms from every single repository in `temp_repos/` are mapped explicitly in [`05-33-repo-inclusive-matrix.md`](05-33-repo-inclusive-matrix.md).
4. **Host-Neutral Portability (AAIF Triad):** Static `<200`-line [`AGENTS.md`](../../AGENTS.md) (`CLAUDE.md` symlink), portable [`SKILL.md`](../../skills/allrounder-workflow/SKILL.md), lazy/facade MCP tools, and POSIX + `git worktree` isolation.

---

## 2. File Map & Tooling

| Artifact | Purpose |
|---|---|
| [`01-triage-and-lanes.md`](01-triage-and-lanes.md) | Intake classifier, Lanes `0–3`, adaptive interrogation, and 5-move context-boundary state machine |
| [`02-core-lifecycle-and-gates.md`](02-core-lifecycle-and-gates.md) | Complete **9-Phase** operating contract (`P1–P9`) with entry/exit gates, harness controls, bounded review loop, and `/retro` escalation |
| [`03-target-profiles.md`](03-target-profiles.md) | Swappable Target Profiles (`web`, `android`, `macos`, `desktop`, `backend`, `script`, `ai`, `game`, `custom`) for Web, Android, macOS/Apple, PC Desktop, Backend/Libraries, Scripts/DevOps, AI/ML/Agents, and Game/Custom adapters |
| [`04-verification-security-and-token-economy.md`](04-verification-security-and-token-economy.md) | 5-layer oracle integrity, prompt-injection/PII/egress containment, cache-aware routing, and token discipline |
| [`05-33-repo-inclusive-matrix.md`](05-33-repo-inclusive-matrix.md) | Explicit multi-pattern extraction matrix across **all 33 cloned repos** in `temp_repos/` mapped to `P1–P9` |
| [`templates/`](templates/AGENTS.template.md) | Copy-ready [`AGENTS.template.md`](templates/AGENTS.template.md), [`CONTEXT_LEDGER.template.md`](templates/CONTEXT_LEDGER.template.md), [`SPEC.template.md`](templates/SPEC.template.md), and [`SUBAGENT_BRIEF.template.md`](templates/SUBAGENT_BRIEF.template.md) |
| [`bin/allrounder.py`](bin/allrounder.py) | Zero-dependency Python CLI (`phases`, `classify`, `doctor`, `scaffold`, `check-gate`) tested by [`tests/test_allrounder.py`](tests/test_allrounder.py) |
| [`../../skills/allrounder-workflow/SKILL.md`](../../skills/allrounder-workflow/SKILL.md) | Portable AAIF skill enabling any compliant agent host to apply the 9-phase workflow |

---

## 3. Quick Start (CLI & Skill)

```bash
# 1. Inspect the 9 workflow phases and how Lanes 0-3 filter them
python3 workflows/allrounder/bin/allrounder.py phases

# 2. Classify any task & inspect its active phases + Target Profile(s)
python3 workflows/allrounder/bin/allrounder.py classify \
  --task "Build offline sync + push alerts across Android and Web API" \
  --targets android,web,backend --multi-component

# 3. Check workspace readiness & local toolchain (Termux/Linux/macOS/CI aware)
python3 workflows/allrounder/bin/allrounder.py doctor --root .

# 4. Scaffold minimal control-plane files into a target project directory
python3 workflows/allrounder/bin/allrounder.py scaffold --dest /path/to/repo --lane 2 --target web

# 5. Run deterministic floor + syntax + secret + diff gate before declaring done
python3 workflows/allrounder/bin/allrounder.py check-gate --root . --strict-ledger --check-diff

# 6. Run the Allrounder CLI & template self-tests
python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py'
```

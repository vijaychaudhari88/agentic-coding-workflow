# Agentic Coding Workflow

An **agentic coding workflow research corpus and engineering workbench** combining 33 shallow-cloned open-source reference repositories, ~800k-node AST code graphs, curated repository/category catalogs, two evidence-graded deep research studies, and an applied workspace control plane (ignore boundaries, static instructions, context ledger, bounded CLI execution, and deterministic quality gates).

> **Important Git & Storage Boundary:** Only the lightweight curated docs, studies, mappings, skills, scripts, and hygiene configs (~1.1 MB total; max single file `295.8 KB`) are intended for GitHub. The external cloned repositories (`temp_repos/`, ~1.91 GiB / 2.2 GB `du`) and AST graph JSONs/caches (`graphify-out/`, `graphify-results/**/graphify-out/`, ~3.8 GiB) stay strictly local and are excluded by [`.gitignore`](.gitignore) and guarded by [`.githooks/pre-commit`](.githooks/pre-commit).

---

## Start Here

- **Human Architecture & System Guide:** [`docs/README.md`](docs/README.md)
  1. [01 · Project Architecture & Lifecycle](docs/01-project-architecture-and-lifecycle.md) — Origin, 5-phase evolution, disk footprint, and 4-layer system model.
  2. [02 · Workspace Governance, Tooling & Hooks](docs/02-workspace-governance-tooling-and-hooks.md) — `AGENTS.md`, `CONTEXT_LEDGER.md`, ignore policies, `scripts/`, `skills/`, `.githooks/`.
  3. [03 · Repo Corpus, Mappings & Graphs](docs/03-repo-corpus-mappings-and-graphs.md) — Reconciliation of 33 local clones, 28 repo mappings, and 29 AST graphs (`~800k` nodes).
  4. [04 · Research Studies Synthesis](docs/04-research-studies-synthesis.md) — Integrated synthesis of both deep studies (`universal-agentic-sdlc-workflows` & `token-economy-optimization`).
  5. [05 · Anomalies, Gaps & Recommendations](docs/05-anomalies-gaps-and-recommendations.md) — Audited structural quirks, broken legacy links, stale counts, and safe next steps.
  6. [06 · Allrounder AI Agentic Coding Workflow Proposal](docs/06-allrounder-workflow-proposal.md) — Executive summary pointing to the runnable universal workflow suite.
  7. [07 · Allrounder Workflow Hardening](docs/07-workflow-hardening.md) — Cross-cutting contracts (T1–T9 tasks, CUJs, traceability matrix, verification gates), profile naming consistency (A–H → web/android/macos/desktop/backend/script/ai/game), and Recall app integration validation.
- **Universal Allrounder Workflow Suite:** [`workflows/allrounder/README.md`](workflows/allrounder/README.md) · [`skills/allrounder-workflow/SKILL.md`](skills/allrounder-workflow/SKILL.md) · [`workflows/allrounder/bin/allrounder.py`](workflows/allrounder/bin/allrounder.py) (`classify`, `doctor`, `scaffold`, `check-gate`).
- **Agent Control Plane:** Read [`AGENTS.md`](AGENTS.md) (`<200` lines, symlinked from [`CLAUDE.md`](CLAUDE.md)) and [`CONTEXT_LEDGER.md`](CONTEXT_LEDGER.md) first; follow [`skills/token-economy/SKILL.md`](skills/token-economy/SKILL.md) and [`skills/allrounder-workflow/SKILL.md`](skills/allrounder-workflow/SKILL.md).
- **Deep Research Studies:** [`research-study/README.md`](research-study/README.md)
  - [`universal-agentic-sdlc-workflows`](research-study/universal-agentic-sdlc-workflows/README.md) (16 files, ~30k words)
  - [`token-economy-optimization`](research-study/token-economy-optimization/README.md) (12 files, ~8.5k words + 3 deliverables)
- **Catalogs & Earlier Root Reports:** [`mapping-results/index/INDEX.md`](mapping-results/index/INDEX.md), [`graphify-results/index/INDEX.md`](graphify-results/index/INDEX.md), [`REPOSITORY_ANALYSIS.md`](REPOSITORY_ANALYSIS.md), [`AI_CODING_WORKFLOW_TOP10.md`](AI_CODING_WORKFLOW_TOP10.md), [`CONVERSATION_LOG.md`](CONVERSATION_LOG.md).

---

## Workspace Map & Scale

| Area | Role | Tracked/Ignored Policy | Observed Size |
|---|---|---|---|
| `docs/` & `workflows/allrounder/` | Holistic docs (`01–06`) + universal Allrounder workflow suite & CLI (`classify`, `doctor`, `scaffold`, `check-gate`) | Trackable markdown & Python | Lightweight KB |
| [`AGENTS.md`](AGENTS.md) / [`CLAUDE.md`](CLAUDE.md) / [`CONTEXT_LEDGER.md`](CONTEXT_LEDGER.md) | Static `<200`-line rules + 6-section anchored state ledger | Trackable | `~6.6 KB` |
| [`scripts/`](scripts/check-workspace.sh) / `.githooks/` / [`skills/`](skills/token-economy/SKILL.md) | Bounded CLI wrapper, zero-stub/AST/git-safety auditor, verification gate, AAIF skill | Trackable | `~18 KB` |
| [`.gitignore`](.gitignore) / [`.ignore`](.ignore) / [`.agentignore`](.agentignore) / [`.graphifyignore`](.graphifyignore) | Git, `rg`/search, agent context, and root `graphify` exclusion boundaries | Trackable | `~1.9 KB` |
| [`research-study/`](research-study/README.md) | Evidence-graded `[A]/[B]/[C]/[X]` studies (`_extract/` ignored by search) | Studies trackable; `_extract/` ignored from agent search | `0.83 MB` |
| [`mapping-results/`](mapping-results/index/INDEX.md) | Cross-repo catalogs (`by-repo/` = 28 repos, 9 category files, 3 index files) | Trackable markdown | `0.14 MB` |
| [`graphify-results/`](graphify-results/index/INDEX.md) | Human `README.md` summaries (`small-repos/`, `medium-repos/`, `categories/`, `project-level/`) + 29 raw `graph.json` dumps + AST caches | `.md` trackable; `**/graphify-out/` git & search ignored | `2.54 GiB` (`2.7 GB` `du`) |
| `graphify-out/` | Orphaned nested root AST cache (`33,332` cache files, no `graph.json`) | Strictly local & ignored | `1.28 GiB` (`1.4 GB` `du`) |
| `temp_repos/` | 33 shallow-cloned external agentic repositories | Strictly local & ignored | `1.91 GiB` (`2.2 GB` `du`) |

---

## Verification & Common Commands

```bash
# Run the full 6-stage workspace integrity, syntax, ignore-boundary, and link gate
./scripts/check-workspace.sh

# Audit all non-ignored workspace files + study/skill/root links
python3 scripts/stub-audit.py --all --check-links

# Audit only staged files before committing (blocks temp_repos/, graphify-out/, gitlinks, >95 MB blobs)
python3 scripts/stub-audit.py --staged

# Run noisy shell commands with lossless head+tail bounding and full log capture in $TMPDIR
./scripts/bounded-exec.sh run <command...>
./scripts/bounded-exec.sh test <test-command...>
./scripts/bounded-exec.sh diff-stat [git-args]

# Run Allrounder task router & completion gate
python3 workflows/allrounder/bin/allrounder.py classify --task "<describe work>" --root .
python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py'

# Verify Allrounder workflow against Recall app target project
python3 workflows/allrounder/bin/allrounder.py doctor --root /path/to/recall-app
python3 workflows/allrounder/bin/allrounder.py prove-run --root /path/to/recall-app -- node node_modules/.bin/vitest run
python3 workflows/allrounder/bin/allrounder.py check-gate --root /path/to/recall-app --artifact --legacy-ledger

# Query a per-repo AST graph without loading raw graph.json into context
graphify query "<question>" --graph graphify-results/small/aider/graphify-out/graph.json
```

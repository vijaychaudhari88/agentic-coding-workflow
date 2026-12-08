# 01 · Project Architecture & Lifecycle

This repository began as a broad survey and local mirror of open-source AI agent repositories and evolved into an **evidence-graded agentic engineering knowledge base** equipped with live **token-economy governance, deterministic audit scripts, and ignore-boundary hardening**.

---

## 1. Five-Phase Evolution (Observed From Git, Logs & File Artifacts)

Reconstructed directly from [`../CONVERSATION_LOG.md`](../CONVERSATION_LOG.md), `git log`, [`../mapping-results/index/INDEX.md`](../mapping-results/index/INDEX.md), [`../graphify-results/index/INDEX.md`](../graphify-results/index/INDEX.md), [`../research-study/README.md`](../research-study/README.md), and [`../CONTEXT_LEDGER.md`](../CONTEXT_LEDGER.md):

| Phase | Date | Key Activity | Resulting Artifacts |
|---|---|---|---|
| **1. Bootstrap & Remote Init** | 2026-12-07 | Initialized `main` branch (`2a400d5 Initial commit`), created minimal `README.md`, created public GitHub repo `vijaychaudhari88/agentic-coding-workflow`. | `.git/`, `origin` remote, `README.md` (`1` line in `HEAD`) |
| **2. Ecosystem Survey & Cloning** | 2026-12-07 | Used browser research to rank top 50 agentic repos across 7 tiers and top 10 coding workflow repos; shallow-cloned up to **44** repositories into `temp_repos/`. | [`../REPOSITORY_ANALYSIS.md`](../REPOSITORY_ANALYSIS.md), [`../AI_CODING_WORKFLOW_TOP10.md`](../AI_CODING_WORKFLOW_TOP10.md), [`../CONVERSATION_LOG.md`](../CONVERSATION_LOG.md), `temp_repos/` |
| **3. Pruning, Graphify AST & Mapping** | 2026-12-08 | Removed 7 repos `>350 MB` (`ToolJet`, `crewAI`, `pydantic-ai`, `orca`, `helicone`, `n8n`, `langflow`) and 2 by user request (`prime-agent`, `open-interpreter`); ran `graphify` `--code-only` AST extraction (~800k nodes) and wrote human catalogs across 28 repos. | [`../graphify-results/`](../graphify-results/index/INDEX.md), [`../mapping-results/`](../mapping-results/index/INDEX.md) (`temp_repos/` stabilized at **33** repos) |
| **4. Evidence-Graded Deep Studies** | 2026-12-08 | Extracted verbatim text (`_extract/full.txt`) and constructed two structured, source-audited deep studies using the `[A]/[B]/[C]/[X]` claim-grading scheme. | [`../research-study/universal-agentic-sdlc-workflows/`](../research-study/universal-agentic-sdlc-workflows/README.md) (16 files) & [`../research-study/token-economy-optimization/`](../research-study/token-economy-optimization/README.md) (12 files) |
| **5. Workspace Hardening & Token Controls** | 2026-12-08 | Applied the token-economy research directly to the repo: `.ignore`/`.agentignore`/`.graphifyignore`, `.gitignore` blocking cloned repos and huge `graph.json` dumps, `<200`-line `AGENTS.md` + `CLAUDE.md`, `CONTEXT_LEDGER.md`, `scripts/`, `.githooks/`, and `skills/token-economy/`. | [`.gitignore`](../.gitignore), [`.ignore`](../.ignore), [`../AGENTS.md`](../AGENTS.md), [`../scripts/`](../scripts/check-workspace.sh), [`../skills/token-economy/SKILL.md`](../skills/token-economy/SKILL.md) |

---

## 2. Exact Workspace Inventory & Disk Footprint

Direct file-tree measurement across the workspace root (`/data/user/0/ai.antigem/files/home/projects/agentic coding workflow`):

| Entry | Type | Files | Exact Size (`stat` sum) | Git Status | Agent Search Policy |
|---|---|---|---|---|---|
| `graphify-results/` | AST JSONs + caches + MD summaries | `41,602` | `2,599.88 MB` (`2.54 GiB`) | Mixed (`.md` untracked; `**/graphify-out/` ignored) | `.md` searchable; `graphify-out/` ignored |
| `temp_repos/` | 33 shallow-cloned external repos | `80,879` | `1,956.77 MB` (`1.91 GiB`) | Git-ignored | Ignored in `.ignore` & `.agentignore` |
| `graphify-out/` | Nested `graphify-out/cache/` + `.graphify_build.json` | `33,333` | `1,315.65 MB` (`1.28 GiB`) | Git-ignored | Ignored in `.ignore` & `.agentignore` |
| `research-study/` | 2 deep studies + 2 `_extract/` dirs | `33` | `0.83 MB` | Untracked (eligible) | Studies searchable; `_extract/` ignored |
| `mapping-results/` | 28 repo maps + 9 categories + 3 index files | `40` | `0.14 MB` | Untracked (eligible) | Searchable first |
| `scripts/` | `bounded-exec.sh`, `check-workspace.sh`, `stub-audit.py` (+ `__pycache__`) | `4` | `0.04 MB` | Untracked (except `__pycache__` ignored) | Searchable |
| `.git/` | Local Git database (`HEAD` = `2a400d5`) | `29` | `0.03 MB` | Internal | Excluded |
| Root `.md` analysis & config files | `REPOSITORY_ANALYSIS.md`, `AI_CODING_WORKFLOW_TOP10.md`, `CONVERSATION_LOG.md`, `AGENTS.md`, `CLAUDE.md`, `CONTEXT_LEDGER.md`, `README.md`, 4 ignore files, `skills/`, `.githooks/` | `15` | `~0.07 MB` | `README.md` committed; others untracked | Searchable (policy/docs) |
| **Total Workspace** | — | **`~155,935`** | **`5.74 GiB` (`5,873 MiB`)** | **`1` committed, `139` untracked eligible (+ `README.md` modified)** | **`<0.02%` exposed to agents** |

### Why That `5.74 GiB` vs `~1.1 MB` Split Matters
Without explicit boundary files (`.ignore`, `.agentignore`, `.gitignore`, and top-down pruning in `scripts/stub-audit.py`), any naive `rg`, glob, `git add`, or agent codebase scan attempts to walk **155k+ files** across `temp_repos/` and giant AST dumps (`dify` `graph.json` alone is **393.87 MB**, `agno` is **155.93 MB**, `langfuse` is **84.68 MB**, `ruflo` is **82.72 MB**). The control plane intentionally compresses the agent's working surface down to the `~1.1 MB` curated knowledge layer (`mapping-results/`, `graphify-results/**/*.md`, `research-study/*.md`, `docs/`, and `scripts/`).

---

## 3. Four-Layer System Model

1. **Layer 1 — External Reference Substrate (Local Only):** 33 cloned repos in `temp_repos/` plus extracted per-repo `graphify-out/` artifacts. Provides offline ground truth for inspecting real implementations (`aider/repomap.py`, `code-review-graph`, `gstack`, `superpowers`, etc.) instead of relying purely on marketing docs.
2. **Layer 2 — Structural Maps & Summaries:** [`../mapping-results/`](../mapping-results/index/INDEX.md) organizes artifacts by repo and functional category (documents, skills, agents, sub-agents, workflows, CLI tools/scripts, configs, MCP plugins); [`../graphify-results/`](../graphify-results/index/INDEX.md) provides scale metrics, category analyses, and god-node/cross-repo comparisons.
3. **Layer 3 — Evidence-Graded Research Studies:** [`../research-study/`](../research-study/README.md) transforms two external research PDFs into structured, critically audited multi-file references where factual claims are graded `[A]`/`[B]`/`[C]`/`[X]` and checked offline against local repos and tools.
4. **Layer 4 — Operational Control Plane:** [`../AGENTS.md`](../AGENTS.md), [`../CONTEXT_LEDGER.md`](../CONTEXT_LEDGER.md), [`../skills/token-economy/SKILL.md`](../skills/token-economy/SKILL.md), the four ignore files, [`../scripts/`](../scripts/check-workspace.sh), and [`.githooks/pre-commit`](../.githooks/pre-commit) turn the research findings into executable rules protecting prompt caching, context budgets, link integrity, and GitHub push safety.

---

## 4. Current Git Repository State

- **Branch & Remote:** `main` tracking `origin` (`https://github.com/vijaychaudhari88/agentic-coding-workflow.git`).
- **Committed (`HEAD`):** Only `2a400d5 Initial commit` containing `README.md` (`1` line originally).
- **Working Tree:** `133` untracked, git-safe files prior to adding `docs/` (verified largest eligible file = `295.8 KB`, well below GitHub's limits).
- **Hook Wiring:** `.git/hooks/pre-commit` is installed (`138` bytes, executable); `git config --local --get core.hooksPath` is unset, so the hook operates from `.git/hooks/pre-commit` copied from `.githooks/pre-commit`.

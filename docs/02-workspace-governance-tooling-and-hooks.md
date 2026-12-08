# 02 · Workspace Governance, Tooling & Hooks

The root control plane translates token-economy and SDLC-verification research into concrete files, scripts, and deterministic checks designed to run outside LLM token budgets on Android/Termux.

---

## 1. Constitution, Ledger & Portable Skill

| Artifact | Purpose | Hard Constraints / Design Rules |
|---|---|---|
| [`../AGENTS.md`](../AGENTS.md) | Repository-wide invariant constitution (`31` lines) | Kept `< 200` lines and **byte-static mid-session** to preserve LLM API prefix caches; defines read order, exact commands, and 7 token-economy rules. |
| [`../CLAUDE.md`](../CLAUDE.md) | Tool compatibility pointer | Symlink (`CLAUDE.md -> AGENTS.md`), preventing rule drift between Claude Code and multi-client agents. |
| [`../CONTEXT_LEDGER.md`](../CONTEXT_LEDGER.md) | Anchored mutable memory across `/compact` (`43` lines) | Stores changing session state outside `AGENTS.md`. Must contain all **6 sections**: `Modified Files`, `Active Modules`, `Active Errors`, `Architectural Invariants`, `Pending Tasks`, `Operational Constraints`. |
| [`../skills/token-economy/SKILL.md`](../skills/token-economy/SKILL.md) | Portable AAIF-format procedural skill (`31` lines) | Encodes the 5-step token-economy procedure. Frontmatter enforces `name == parent directory` (`token-economy`), space-separated `allowed-tools` (`read_file edit_file write_file run_command`), and `< 500` lines. |

---

## 2. Four Layered Ignore Boundaries

Each boundary targets a different consumer so search tools, git, graphify, and AI context loaders never choke on the same bloat:

| File | Primary Consumers | Excludes | Intentionally Allows |
|---|---|---|---|
| [`.gitignore`](../.gitignore) | Git CLI, GitHub pushes | `temp_repos/`, `**/temp_repos/`, `graphify-out/`, `**/graphify-out/`, `**/graphify-out/graph.json`, `**/graphify-out/cache/`, `*.local.md`, `.env*`, `*.key`/`*.pem`, `node_modules/`, `.pnpm-store/`, `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, `.venv/`, build noise | `docs/`, `research-study/`, `mapping-results/`, `graphify-results/**/*.md`, `scripts/`, `skills/`, root docs |
| [`.ignore`](../.ignore) | `rg`, `fd`, `agy-fast` searches | `temp_repos/`, `graphify-out/`, `graphify-results/**/graphify-out/`, `research-study/**/_extract/`, lockfiles (`*.lock`, `*-lock.yaml`, `package-lock.json`, `yarn.lock`, `bun.lockb`), minified assets (`*.min.*`, `*.map`), DBs (`*.sqlite*`, `*.db`), dependency/build dirs | Curated `.md`, workspace `.py`/`.sh` scripts, skill definitions |
| [`.agentignore`](../.agentignore) | Autonomous agent context loaders | Everything in `.ignore` plus binary media (`*.png`, `*.jpg`, `*.jpeg`, `*.webp`, `*.gif`, `*.pdf`, `*.mp4`) and secrets/local overrides (`CLAUDE.local.md`, `AGENTS.local.md`) | Curated text/code only |
| [`.graphifyignore`](../.graphifyignore) | `graphify extract . --code-only` at workspace root | `temp_repos/`, `graphify-out/`, `graphify-results/`, `mapping-results/`, `research-study/`, `node_modules/`, `__pycache__/`, `.venv/`, `.git/` | Root tooling only (`scripts/` & `skills/`) |

---

## 3. Deterministic Scripts & Git Hooks

### [`../scripts/bounded-exec.sh`](../scripts/bounded-exec.sh) (`112` lines, Bash)
Implements lossless CLI bounding to avoid the **"Local Metric Trap"** (where `cmd | head -n 50` hides failing exit codes or bottom stack traces):
- `strip_ansi()`: Strips ANSI CSI/OSC sequences and converts `\r` progress-bar redraws cleanly via Python.
- `run_bounded()` (`run` subcommand): Captures full output in `"${TMPDIR:-/tmp}/bounded-exec.XXXXXX.log"` (critical on Termux where `/tmp` is non-writable), cleans ANSI escapes into `bounded-clean.XXXXXX.log`, prints `head` (`BOUNDED_HEAD`, default `25`) + `tail` (`BOUNDED_TAIL`, default `60`) lines if output exceeds `head + tail + 5`, preserves exact exit code `$rc`, and prints `full_log=...` for targeted inspection.
- `test_summary()` (`test` subcommand): Emits a compact pass summary on exit `0` (deleting the temp log) or prints up to `40` matching failure/traceback lines plus the last `35` lines on failure while keeping `full_log` on disk.
- `diff_stat_first()` (`diff-stat` subcommand): Runs `git diff --stat` and reminds callers to inspect targeted files individually.

### [`../scripts/stub-audit.py`](../scripts/stub-audit.py) (`350` lines, Python 3)
Zero-token deterministic auditor supporting three mutually exclusive modes (`--staged`, `--all`, `--paths`) plus `--check-links`:
- **Fast Top-Down Walk:** `get_workspace_files()` prunes `SKIP_TOP_DIRS` (`temp_repos`, `graphify-out`, `graphify-results`, `mapping-results`, `research-study`, `.git`, `node_modules`, `__pycache__`) via `os.walk(..., topdown=True)` so full workspace audits complete in sub-second time rather than traversing 155k+ corpus files.
- **Staged Git Safety (`audit_staged_git_safety()`):** Parses `git diff --cached --raw -z` on `--staged` runs and blocks:
  - Mode `160000` nested gitlinks / submodules;
  - Any path containing `/temp_repos/` or `/graphify-out/`;
  - Any file inside a nested `.git` repository (`has_nested_git_dir()`);
  - Any staged file exceeding `MAX_STAGED_BYTES` (`95 MB` GitHub safety threshold).
- **Code Quality & Syntax (`audit_code_file()`):** Checks only `CODE_EXTS` (`.py`, `.sh`, `.js`, `.ts`, `.tsx`, `.mjs`, `.cjs`) for forbidden stub markers (`TO`+`DO`, `FIX`+`ME`, `X`+`XX`, `HA`+`CK`, `NotImplemented`+`Error`, `/* existing code remains */` — overridable per-line with `# audit:allow` / `audit:allow` comment), runs `ast.parse()` on `.py`, and runs `bash -n` on `.sh`. Markdown documentation is intentionally excluded from stub scans so studies can discuss stub anti-patterns without false positives.
- **Secret Detection (`audit_secret()`):** Scans code, config (`.json`, `.yaml`, `.yml`, `.toml`), `.md`, and ignore files for `sk-ant-`, `sk-proj-`, `ghp_`, `github_pat_`, `AKIA...`, and PEM private key headers.
- **Constitution, Ledger & Skill Validation:**
  - `audit_agents_md()`: Ensures `AGENTS.md` exists and is strictly `< 200` lines.
  - `audit_ledger_md()`: Ensures `CONTEXT_LEDGER.md` contains all 6 invariant headings.
  - `audit_skill_md()`: Enforces `< 500` lines, valid `---` YAML frontmatter, `name == parent directory`, and string-formatted `allowed-tools` (rejects YAML lists or commas).
- **Relative Link Audit (`check_markdown_links()`):** Walks `AGENTS.md`, `CONTEXT_LEDGER.md`, `skills/`, `research-study/README.md`, and `research-study/token-economy-optimization/` (ignoring fenced code blocks and inline backticks via `INLINE_CODE_RE`) and verifies every relative file target exists on disk. *(Note: `docs/`, `README.md`, `mapping-results/`, `graphify-results/`, and `universal-agentic-sdlc-workflows/` are not in `link_roots`; see [05 · Anomalies & Gaps](05-anomalies-gaps-and-recommendations.md).)*

### [`../scripts/check-workspace.sh`](../scripts/check-workspace.sh) (`68` lines, Bash)
Six-step single verification gate required after edits:
1. Confirms all **12** core hygiene files exist.
2. Runs `bash -n` across `bounded-exec.sh`, `check-workspace.sh`, and `.githooks/pre-commit`.
3. Runs `python3 scripts/stub-audit.py --all --check-links`.
4. Uses `rg --files` to verify `.ignore` leaks zero files from `temp_repos/`, `graphify-out/`, `graphify-results/.*/graphify-out/`, or `research-study/.*/_extract/`.
5. Counts markdown files in `research-study/token-economy-optimization/` (`12` `.md` files).
6. Prints installed `rtk` and `graphify` versions cleanly.

### [`.githooks/pre-commit`](../.githooks/pre-commit) (copied to `.git/hooks/pre-commit`)
Executes `python3 "$ROOT/scripts/stub-audit.py" --staged` before every commit.

---

## 4. Installed Local Tooling & Host Environment

Verified on this Android/Termux host (via local tool inspection documented in [`../research-study/token-economy-optimization/02-evidence-audit.md`](../research-study/token-economy-optimization/02-evidence-audit.md) & `10-cross-reference-local-repos.md`):
- **`rtk 1.3.0`** (`~/.local/bin/rtk`): Active CLI output condenser across Claude Code, OpenCode, and Antigravity. Local `rtk gain` telemetry measured **39.6%** total reduction (`364.8K` → `221.2K` across `1,432` commands; `ls`/`find`/`git commit` reached `91.3%–99.1%`, while `339` `rtk grep` runs averaged `38.4%`).
- **`graphify 0.9.125`**: AST extraction and query CLI (`graphify query "<question>" --graph ...`); also initialized globally at `~/graphify-out/graph.json` (`385` nodes indexing `second-brain-vault`).
- **`omniroute@3.8.54`** (`localhost:20128`): Local multi-model routing gateway compiled for Termux (`better-sqlite3` + `@img/sharp-wasm32`), configured with NVIDIA NIM key pools (`nvidia/nvidia/nemotron-3.5-lightning-30b-a3b`).
- **MCP & Harness Topology:** `agy-fast_fast` runs eagerly (`5` tools: `batch_search`, `apply_edits`, `read_slices`, `quick_outline`, `run_checks`), while `browser_mcp` (`18` tool schemas), `jcodemunch` (`3`-verb front door: `route`, `menu`, `order`), `qmd`, and `terminal_mcp` remain lazy-loaded via `call_mcp_tool` to avoid per-turn schema bloat.

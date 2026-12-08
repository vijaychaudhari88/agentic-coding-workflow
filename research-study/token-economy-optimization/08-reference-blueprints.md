# 08 · Reference Blueprints (Deliverable 2)

**Source deliverable:** Required Deliverable #2 (*Reference Blueprints*) from the Deep Research Prompt. Every blueprint below is **live and tested** in this project directory rather than merely theoretical.

---

## 1. Agent Ignore Files (`.ignore` / `.agentignore` / `.graphifyignore`)

**Live workspace files:** [`.ignore`](../../.ignore) · [`.agentignore`](../../.agentignore) · [`.gitignore`](../../.gitignore) · [`.graphifyignore`](../../.graphifyignore)

Key design separation verified on this workspace:
- **`.gitignore`** excludes external cloned repos (`temp_repos/`), scratch build caches (`graphify-out/`), secrets (`.env`), and personal overrides (`CLAUDE.local.md`, `AGENTS.local.md`), while still allowing project docs/lockfiles in normal git repos.
- **`.ignore` / `.agentignore`** additionally exclude **zero-entropy files** that belong in git or on disk but poison agent context/search: lockfiles (`*.lock`, `*-lock.yaml`, `package-lock.json`), minified JS/maps, raw PDF text dumps (`research-study/**/_extract/`), and huge generated graph JSONs (`graphify-results/**/graphify-out/`, e.g., `dify` at 394 MB).

```gitignore
# Minimal portable .ignore / .agentignore blueprint
node_modules/
.pnpm-store/
.venv/
__pycache__/
dist/
build/
*.lock
*-lock.yaml
package-lock.json
yarn.lock
*.min.js
*.min.css
*.map
*.sqlite*
*.png
*.jpg
*.webp
*.pdf
```

## 2. Bounded CLI Execution Wrapper (`scripts/bounded-exec.sh`)

**Live workspace file:** [`scripts/bounded-exec.sh`](../../scripts/bounded-exec.sh)

Instead of destructive truncation (`cmd | head -n 50`), preserve **head context + tail failure trace + exact exit code + lossless raw log in `$TMPDIR`**:

```bash
# Usage from repo root:
./scripts/bounded-exec.sh run <command...>       # ANSI-stripped, 25 head + 60 tail + raw log path
./scripts/bounded-exec.sh test <test-command...> # Concise PASS summary, or filtered failures + tail on error
./scripts/bounded-exec.sh diff-stat [git-args]   # Always inspect file-level footprint before reading hunks
```

Important Android/Termux adaptation built into the script: uses `"${TMPDIR:-/tmp}"` because `/tmp` is non-writable under Termux.

## 3. Anchored Context Ledger Schema (`CONTEXT_LEDGER.md`)

**Live workspace file:** [`CONTEXT_LEDGER.md`](../../CONTEXT_LEDGER.md)

Protected six-section schema preserved across `/compact` cycles and validated automatically by [`scripts/stub-audit.py`](../../scripts/stub-audit.py):

```markdown
# Anchored Context Ledger

## 1. Modified Files
- Exact relative paths created, modified, or staged

## 2. Active Modules
- Key file paths, function/class names, and parameter signatures under active work

## 3. Active Errors
- Exact failing commands, exit codes, and unresolved stack traces

## 4. Architectural Invariants
- Domain rules, accessibility/perf targets, environment constraints (e.g., Termux $TMPDIR)

## 5. Pending Tasks
- Ordered remaining checklist items

## 6. Operational Constraints
- Zero-stub policy, oracle rules, branch/push constraints
```

## 4. Static `<200`-Line Root Constitution (`AGENTS.md` + `CLAUDE.md`)

**Live workspace files:** [`AGENTS.md`](../../AGENTS.md) · [`CLAUDE.md`](../../CLAUDE.md) (symlink) · [`skills/token-economy/SKILL.md`](../../skills/token-economy/SKILL.md)

Design rules enforced locally:
- Keep `AGENTS.md` strictly `< 200` lines; include only repo map, exact build/test/audit commands, ignore/subagent rules, and oracle gates.
- Keep `AGENTS.md` and `SKILL.md` **immutable mid-session** (zero timestamps/counters) so API prompt prefixes stay byte-identical.
- Put `SKILL.md` procedural workflows in `skills/<name>/SKILL.md` with space-separated `allowed-tools` for progressive disclosure.

## 5. Zero-Token Slop & Quality Gate (`scripts/stub-audit.py` + `.githooks/pre-commit`)

**Live workspace files:** [`scripts/stub-audit.py`](../../scripts/stub-audit.py) · [`.githooks/pre-commit`](../../.githooks/pre-commit) · [`scripts/check-workspace.sh`](../../scripts/check-workspace.sh)

Deterministically enforces outside the LLM context window:
1. Rejects stub markers (`TODO`, `FIXME`, `XXX`, `HACK`, `NotImplementedError`, `/* existing code remains */`) in code/scripts (while intentionally skipping prose/study docs that discuss stubs to avoid false positives).
2. Validates Python AST (`ast.parse`) and shell syntax (`bash -n`).
3. Scans for accidental secret prefixes (`sk-ant-`, `sk-proj-`, `ghp_`, `AKIA`, private keys).
4. Enforces `AGENTS.md < 200` lines, all 6 `CONTEXT_LEDGER.md` sections, AAIF `SKILL.md` frontmatter rules, and relative markdown link integrity.
5. Verifies via `rg --files` that `.ignore` truly shields `temp_repos/` and raw `graph.json`.

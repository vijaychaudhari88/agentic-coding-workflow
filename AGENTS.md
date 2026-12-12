# Repository Agent Instructions

This repository is an **agentic coding workflow research corpus** (curated analyses, graph summaries, repo mappings, deep studies, and workspace tooling), backed by a local 33-repo reference checkout in `temp_repos/`.

## Workspace Map (Read Order)
1. `CONTEXT_LEDGER.md` — active state, invariants, open tasks (read on resume/compaction).
2. `mapping-results/index/INDEX.md` — catalog of 28 mapped repos (skills, agents, CLI, MCP).
3. `graphify-results/index/INDEX.md` — AST graph summaries (`GRAPH_REPORT.md`, `README.md`).
4. `research-study/README.md` — evidence-graded deep studies (`universal-agentic-sdlc-workflows/`, `token-economy-optimization/`).
5. `scripts/` & `skills/` — deterministic quality gates, bounded CLI wrappers, portable skills.

## Exact Verification & Tool Commands
- **Full workspace check (required gate):** `./scripts/check-workspace.sh`
- **Stub, AST, skill & link audit:** `python3 scripts/stub-audit.py --all --check-links`
- **Pre-commit check (staged files):** `python3 scripts/stub-audit.py --staged`
- **Bounded command wrapper:** `./scripts/bounded-exec.sh run <cmd>` or `test <cmd>` or `diff-stat`
- **Query a mapped repo graph (never read raw `graph.json` directly):**
  `graphify query "<question>" --graph graphify-results/<tier>/<repo>/graphify-out/graph.json`

## Mandatory Token-Economy Rules
1. **Locate before reading:** Search `mapping-results/`, `graphify-results/**/*.md`, or `research-study/` first; use ranged `read_file` (`<=200` lines/call). Never full-scan `temp_repos/`.
2. **Honor ignore boundaries:** `.ignore` and `.agentignore` exclude `temp_repos/`, `graphify-out/`, `graphify-results/**/graphify-out/`, `research-study/**/_extract/`, lockfiles, and binaries. Do not bypass them without a specific target.
3. **Preserve prompt-cache prefix:** Keep `AGENTS.md`, `CLAUDE.md`, and `skills/*/SKILL.md` static during active sessions (no timestamps, live counters, or mid-session tool changes). Record changing state only in `CONTEXT_LEDGER.md`.
4. **Clean Orchestrator / Dirty Subagent:** Delegate broad `temp_repos/` audits, bulk log triage, or image/PDF inspections to isolated subagents returning concise `path:line` summaries.
5. **Compaction & ledger anchoring:** Update `CONTEXT_LEDGER.md` before compacting. Trigger `/compact` around `50%–60%` effective context utilization to avoid lost-in-the-middle drift.
6. **Zero-slop & oracle discipline:** Never emit `TODO`/`FIXME`/placeholder stubs or weaken checks in `scripts/` or `.githooks/`. Run `./scripts/check-workspace.sh` after your final edit and report observed results only.
7. **Evidence & source integrity:** Never modify external source PDFs. Separate cited claims from analysis and tag claims `[A]`/`[B]`/`[C]`/`[X]`.

## Adding External Material (Mandatory)
When the user asks to adopt, integrate, import, vendor, or take in a repository, skill, command, CLI tool, or MCP server, follow `docs/11-adoption-protocol.md` (gates S0–S8) before touching any file:
1. Record intake: source URL, pinned commit SHA, one-sentence mechanism claim.
2. Screen: license on the allowlist, read-only risk scan, no repo code executed.
3. Choose a verdict (`DISTILL` / `VENDOR-ONLY` / `REFERENCE` / `REJECT`) and write the record under `docs/adoption-records/` from `workflows/allrounder/templates/ADOPTION-RECORD.template.md`.
4. Only for `DISTILL`/`VENDOR-ONLY`: snapshot, register in both `upstream-sources.json` mirrors, add vendor attribution.
5. Prove with `python3 scripts/adoption_check.py --root .`, then `bash scripts/check-workspace.sh`; report observed output only.

Never copy an upstream repo wholesale into `skills/`, never adopt without a license verdict, and never leave a registry entry, snapshot, or record out of sync.

## Vendor Source Attribution

When a distilled or derived skill references an original skill or tool from a vendored upstream repository, include a **"Sources and References (Vendor Provenance)"** section linking to the original file under `vendor/upstream/`. This applies to:

- **Distilled skills** (`allrounder-p1` through `p9`, `allrounder-setup`, `token-economy`): point to the vendor repo/files from which the phase's mechanisms were distilled.
- **Derived skills**: whenever an original skill/tool is mentioned by name, link to its source file in `vendor/upstream/`.

Example:
- `allrounder-p5-execute` mentions `test-driven-development` → `vendor/upstream/obra__superpowers/skills/test-driven-development/SKILL.md`
- `allrounder-p4-architect` mentions `domain-modeling` → `vendor/upstream/mattpocock__skills/skills/engineering/domain-modeling/SKILL.md`

## Overrides & Secrets
- Store personal overrides in git-ignored `CLAUDE.local.md` or `AGENTS.local.md`.
- Never place API keys, tokens, or `.env` values in instruction files or docs.

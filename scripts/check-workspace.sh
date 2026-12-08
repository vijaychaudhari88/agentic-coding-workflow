#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

echo "=== 1. Required workspace hygiene files ==="
required_files=(
  ".gitignore"
  ".ignore"
  ".agentignore"
  ".graphifyignore"
  ".githooks/pre-commit"
  "AGENTS.md"
  "CLAUDE.md"
  "CONTEXT_LEDGER.md"
  "scripts/bounded-exec.sh"
  "scripts/stub-audit.py"
  "scripts/check-workspace.sh"
  "skills/token-economy/SKILL.md"
)

missing=0
for f in "${required_files[@]}"; do
  if [[ ! -e "$f" ]]; then
    echo "MISSING: $f"
    missing=1
  fi
done
if [[ "$missing" -ne 0 ]]; then
  exit 1
fi
echo "OK: all ${#required_files[@]} required workspace files present."

echo "=== 2. Shell syntax checks ==="
bash -n scripts/bounded-exec.sh scripts/check-workspace.sh .githooks/pre-commit
echo "OK: shell syntax valid."

echo "=== 3. Deterministic stub, AST, ledger, skill, and link audit ==="
python3 scripts/stub-audit.py --all --check-links

echo "=== 4. Verify .ignore shields temp_repos and graph.json ==="
if command -v rg >/dev/null 2>&1; then
  leaked="$(rg --files | grep -E '^(temp_repos/|graphify-out/|graphify-results/.*/graphify-out/|research-study/.*/_extract/)' || true)"
  if [[ -n "$leaked" ]]; then
    echo "FAIL: .ignore leaked excluded paths to rg:"
    echo "$leaked" | head -n 10
    exit 1
  fi
  echo "OK: rg --files excludes temp_repos/, graphify-out/, raw graph.json, and _extract/."
else
  echo "WARN: rg not installed; skipping rg ignore probe."
fi

echo "=== 5. Research study deliverables check ==="
study_dir="research-study/token-economy-optimization"
if [[ -d "$study_dir" ]]; then
  study_count="$(find "$study_dir" -maxdepth 1 -name '*.md' | wc -l | tr -d ' ')"
  echo "OK: $study_dir contains $study_count markdown files."
else
  echo "MISSING: $study_dir"
  exit 1
fi

echo "=== 6. Local token tooling telemetry (informational) ==="
command -v rtk >/dev/null 2>&1 && rtk --version || echo "INFO: rtk not found"
command -v graphify >/dev/null 2>&1 && graphify --version || echo "INFO: graphify not found"
echo "ALL CHECKS PASSED."

#!/usr/bin/env bash
# Bounded CLI wrapper functions for token-lean, lossless-recoverable execution.
# Avoids the "Local Metric Trap" by preserving exit codes, head context, tail
# failure traces, and writing the complete unfiltered stream to a local temp log.

set -o pipefail

strip_ansi() {
  python3 -c '
import re, sys
ansi = re.compile(r"\x1b\[[0-9;?]*[ -/]*[@-~]|\x1b\][^\x07]*\x07")
for line in sys.stdin:
    line = ansi.sub("", line).replace("\r", "\n")
    sys.stdout.write(line)
'
}

run_bounded() {
  local head_lines="${BOUNDED_HEAD:-25}"
  local tail_lines="${BOUNDED_TAIL:-60}"
  while [[ $# -gt 0 ]]; do
    case "$1" in
      --head) head_lines="$2"; shift 2 ;;
      --tail) tail_lines="$2"; shift 2 ;;
      --) shift; break ;;
      *) break ;;
    esac
  done
  if [[ $# -eq 0 ]]; then
    echo "Usage: run_bounded [--head N] [--tail N] <command...>" >&2
    return 2
  fi

  local tmp_base="${TMPDIR:-/tmp}"
  local log_file
  log_file="$(mktemp "$tmp_base/bounded-exec.XXXXXX.log")"

  local rc=0
  "$@" >"$log_file" 2>&1 || rc=$?

  local clean_file
  clean_file="$(mktemp "$tmp_base/bounded-clean.XXXXXX.log")"
  strip_ansi <"$log_file" >"$clean_file"
  rm -f "$log_file"

  local total
  total="$(wc -l <"$clean_file" | tr -d ' ')"
  local max_direct=$((head_lines + tail_lines + 5))

  echo "[bounded-exec] cmd: $* | exit=$rc | lines=$total | full_log=$clean_file"
  if [[ "$total" -le "$max_direct" ]]; then
    cat "$clean_file"
  else
    head -n "$head_lines" "$clean_file"
    local omitted=$((total - head_lines - tail_lines))
    echo "... [$omitted lines omitted; inspect $clean_file for full output] ..."
    tail -n "$tail_lines" "$clean_file"
  fi
  return "$rc"
}

test_summary() {
  if [[ $# -eq 0 ]]; then
    echo "Usage: test_summary <test-command...>" >&2
    return 2
  fi
  local tmp_base="${TMPDIR:-/tmp}"
  local log_file
  log_file="$(mktemp "$tmp_base/test-summary.XXXXXX.log")"

  local rc=0
  "$@" 2>&1 | strip_ansi >"$log_file" || rc=$?
  local total
  total="$(wc -l <"$log_file" | tr -d ' ')"

  if [[ "$rc" -eq 0 ]]; then
    echo "[test-summary] PASS (exit=0, lines=$total) cmd: $*"
    grep -E '(passed|ok|PASS|tests? |assertions?)' "$log_file" | tail -n 10 || true
    rm -f "$log_file"
    return 0
  fi

  echo "[test-summary] FAIL (exit=$rc, lines=$total, full_log=$log_file) cmd: $*"
  grep -nE '(FAIL|ERROR|Error:|AssertionError|Traceback|panic:|✗)' "$log_file" | head -n 40 || true
  echo "--- tail (last 35 lines) ---"
  tail -n 35 "$log_file"
  return "$rc"
}

diff_stat_first() {
  echo "=== git diff --stat ==="
  git diff --stat "$@"
  local changed
  changed="$(git diff --name-only "$@")"
  if [[ -n "$changed" ]]; then
    echo "=== inspect targeted files with: git diff $* -- <file> ==="
  fi
}

if [[ "${BASH_SOURCE[0]}" == "${0}" ]]; then
  subcmd="${1:-}"
  shift || true
  case "$subcmd" in
    run) run_bounded "$@" ;;
    test) test_summary "$@" ;;
    diff-stat) diff_stat_first "$@" ;;
    *)
      echo "Usage: $0 {run|test|diff-stat} [args...]" >&2
      exit 2
      ;;
  esac
fi

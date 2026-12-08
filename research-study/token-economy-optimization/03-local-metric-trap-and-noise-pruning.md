# 03 · The "Local Metric Trap" & Lossless Noise Pruning

**Pillar covered:** Pillar 1 (*The "Local Metric Trap" vs Total Tokens-Per-Task*) + CLI output filtering tools.

---

## 1. The "Local Metric Trap"

Optimizing the token count of an individual prompt or tool response in isolation frequently **increases** `total_tokens_per_completed_task`:

```text
Naive token cut (truncate traceback / omit type defs to save ~500 tokens)
  -> Agent lacks invariant needed for a deterministic fix
  -> Agent hallucinates patch -> runs failing test -> re-reads files -> retries
  -> 3-5 extra turns x full cached prefix + tool outputs = net +10k to +50k tokens
```

Conversely, dumping unbounded repository text into a 1M–2M token window incurs **context rot**:
- **U-shaped RoPE attention curve:** tokens at the beginning (`0%–10%`) and end (`90%–100%`) of context retain high recall, while the middle (`40%–60%`) suffers up to **30% retrieval degradation** in long-context tests cited by the report (**[B]** direction, **[C]** exact figure).
- **Effective context utilization:** benchmarks such as RULER and position-wise perplexity tests indicate reliable retrieval over roughly **50%–65%** of advertised context capacity, not 100% (**[B]**).

## 2. Destructive Truncation vs Lossless Noise Pruning

| Dimension | Destructive Truncation | Lossless Noise Pruning |
|---|---|---|
| **What it removes** | Arbitrary tail/middle of logs, type definitions, architectural invariants, full schema slices | Zero-entropy noise: ANSI color escapes, `\r` spinner redraws, download progress bars, repetitive passing test lines, lockfiles |
| **Effect on invariants** | Breaks causality; triggers blind retries and ghost edits | Preserves exit codes, failure lines, stack traces, file paths, and signatures |
| **Recovery path** | Agent must re-run or re-read source files | Original raw stream remains on disk (e.g., `$TMPDIR` log or recoverable store) for on-demand inspection |
| **Workspace implementation** | Anti-pattern (avoid `cmd \| head -n 50`) | `rtk` hook + [`scripts/bounded-exec.sh`](../../scripts/bounded-exec.sh) + [`.ignore`](../../.ignore) |

## 3. CLI Pruning & Compression Tool Comparison

| Tool | Layer | Mechanism | Report Claim | Offline Audit / Notes | Grade |
|---|---|---|---|---|---|
| **`rtk` (Rust Token Killer)** | Shell / CLI proxy | ARM64 Rust binary (`<25ms` stated), wraps `git`, `tsc`, `pytest`, `cargo`, `pnpm`, collapses passing tests, preserves stack traces, fails closed | 60%–90% bash output reduction | **Verified locally (`rtk 1.3.0`):** `rtk gain` across **1,432** commands shows **39.6%** overall savings (`364.8K` -> `221.2K`); noisy `ls -R`/`find`/`git commit` hit **91%–99%**, while `rtk grep` (339 calls) averaged **38.4%** | **[A]** local / **[C]** 60–90% blanket |
| **`context-mode`** | MCP sandbox | Evaluates large JSON, SQLite, and HTML locally via Python/JS one-liners, returning only computed answers | Replaces raw data blobs | Not installed locally; mechanism aligns with `agy-fast`/script filtering | **[C]** |
| **Caveman Compression / Engine** | Output tokens | Enforces terse noun-verb assistant prose; Engine hashes original payload locally for `caveman_retrieve` | 50%–75% output prose reduction | Output tokens are ~3×–5× costlier per token than cached reads, but extreme terseness risks dropping explanations needed by human reviewers | **[C]** |
| **`tokenleak` / `zipai-optimizer`** | Agent loop skills | Daemonless skills suited to Android/Termux (survive background process kills); locate-before-reading + log pruning | Termux-safe behavioral pruning | Daemonless matches Termux background-kill reality; exact token claims unverified offline | **[C]** |
| **LLMLingua / Headroom** | Prompt compressor | Perplexity-based token dropping or middleware compression | General prompt compression | Can corrupt syntax/identifiers in code diffs if applied aggressively; incompatible with stable prefix caching if mid-prefix shifts | **[C]** |

## 4. Workspace Rule: Head + Tail + Raw Log Escape Hatch

[`scripts/bounded-exec.sh`](../../scripts/bounded-exec.sh) implements three invariants for commands without native `rtk` filters:
1. Strips ANSI escape codes and `\r` progress redraws losslessly.
2. Emits **both** the head (first 25 lines, capturing command context/early errors) **and** the tail (last 60 lines, capturing final failure summaries/exit traces) while keeping `exit=$rc`.
3. Writes the full cleaned stream to `$TMPDIR/bounded-clean.*.log` so the agent can inspect any omitted line via `read_file` without re-running expensive builds or tests.

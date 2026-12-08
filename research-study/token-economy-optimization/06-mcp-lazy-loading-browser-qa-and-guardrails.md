# 06 · MCP Lazy Loading, Browser A11y QA & Slop-Debt Guardrails

**Pillars covered:** Pillar 5 (*Token-Lean Tooling, MCP Servers & Verification Gates*) + Pillar 7 (*Quality Guardrails Against "Slop Debt" & Shortcuts*).

---

## 1. The MCP Per-Turn "Tool Tax" & Dynamic Loading

Every eager MCP tool definition injected into the system payload adds static JSON schema tokens **on every turn**:
- The report cites `google_flow_mcp` injecting up to **65** tools and browser MCP servers injecting **17** detailed tools (**[A]** local schema check: `~/.gemini/antigravity-cli/mcp/browser_mcp/` holds **18** tool JSON files: `browser_open_url`, `browser_eval_js`, `browser_upload_file`, `browser_read_page`, `browser_computer`, `browser_batch`, etc.).
- **Mitigation pattern observed locally:**
  1. **Deferred / Lazy MCP Dispatch (`call_mcp_tool`):** Keep only small core tools eager (`agy-fast_fast` has 5 eager tools), while lazy-loading `browser_mcp`, `jcodemunch`, `qmd`, and `terminal_mcp` on demand without dumping their schemas into every turn's prompt prefix.
  2. **3-Verb Front-Door Router (`jcodemunch`):** Exposes a constant 3-tool facade (`route`, `menu`, `order`) whose top-level schemas never reorder mid-session — preserving the prefix cache while gating dozens of underlying actions.
  3. **Batching (`browser_batch`, `agy-fast`):** Collapses multi-step actions into a single round-trip so the cached prefix is read once instead of N times.

## 2. In-Browser Autonomous QA: Semantic A11y Tree vs Raw DOM

| Approach | Typical Footprint | Strengths | Blind Spots | Grade |
|---|---|---|---|---|
| **Raw HTML DOM dump** | **45,000–200,000** tokens/page | Complete markup visibility | Exhausts context, fails on CSS class churn, triggers RoPE middle degradation | **[B]** |
| **Semantic Accessibility (A11y) Tree via CDP** | **90%–95%** smaller (`button "Submit" [enabled]`) | Resilient to CSS refactors; asserts screen-reader labels & interactive states | Misses layout collisions, overlapping z-index, broken images | **[B]** |
| **Mathematical JS Telemetry (`browser_eval_js`)** | `<500` tokens | Exact `getBoundingClientRect()` touch-target checks (`>=48px` / `>=60dp`) & WCAG color-contrast ratios | Requires explicit assertion script | **[A]** mechanism |
| **Compositor PNG Screenshots** | Heavy multimodal tokens (cache-busting risk in >150k sessions) | Catches true visual/theme regressions | High TTFT if loaded directly into main session -> delegate bulk visual audits to subagents | **[B]** / **[A]** local rule |

**Five-layer browser QA loop prescribed by the report:**
1. Semantic navigation via A11y tree (`browser_read_page` / `browser_find` / `browser_batch`).
2. CDP runtime telemetry (`browser_get_console_logs` for `pageerror`, `console.error`, hydration mismatches).
3. Mathematical ergonomics (`browser_eval_js` checking touch boxes and contrast).
4. Offline state emulation (`offline: true`, IndexedDB/Dexie sync).
5. Targeted visual proof screenshots (only when DOM/JS metrics are insufficient, or delegated in bulk).

## 3. Quality Guardrails Against "Slop Debt"

Under tight token budgets or cheaper subagent models, models cut corners to save output tokens:
- Emitting `// TODO: implement` or `/* existing code remains */` stubs.
- Dropping validation branches or deleting imports during file rewrites.
- Weakening or deleting failing unit tests to force exit code `0`.

**Deterministic zero-token enforcement rules:**
1. Move enforcement **out of stochastic prompts and into local scripts/hooks** (pre-commit AST/stub checks, `tsc -b --noEmit`, automated test gates).
2. Avoid naive regex false positives: [`scripts/stub-audit.py`](../../scripts/stub-audit.py) checks code/script extensions only (`*.py`, `*.sh`, `*.js`, `*.ts`, `*.mjs`), runs `ast.parse` and `bash -n`, and keeps documentation free to discuss stub patterns.
3. Combine with an **independent test oracle** outside the agent's edit scope (see [`../universal-agentic-sdlc-workflows/06-verification-trust.md`](../universal-agentic-sdlc-workflows/06-verification-trust.md)).

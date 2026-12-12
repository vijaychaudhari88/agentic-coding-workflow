# Goldfish Comprehension Review: Build-Time Transpiler Fidelity Verification

**Target:** `docs/designs/build-time-transpiler-fidelity-verification.md` (lines 1-245)  
**Lens:** Can a new developer understand this system? Is the mental model clear? What cognitive load does this impose?

---

## 1. What This Design Is Trying to Achieve (In My Own Words)

This design addresses a **trust gap** in a two-plane build system:

- **Reference Plane** (build-time only): Upstream source repos pinned at specific SHAs, vendored into `vendor/upstream/`, tracked in `vendor-manifest.json`, and registered in `upstream-sources.json`. This plane never ships to users.
- **Product Plane** (runtime): The `skills/` directory and `workflows/allrounder/` that get distributed to users. These contain *distilled* versions of upstream mechanisms.

The **transpiler** (`build_skills.py`) reads the Reference Plane and emits "compiled artifacts" (`build/compiled/<repo>/<component>/component.md`) that capture the *intent*, *phase mapping*, and *target files* extracted from upstream sources.

**The problem:** Nothing verifies that the transpiler actually extracted things correctly. The `SKILL.md` promises "zero external source repos needed — everything is already packaged," but agents have no way to confirm the artifact matches the pinned source. A prior design ("Cross-Plane Integration Layer") tried to fix this by making agents read *both* planes at runtime (Phase 5), but seven reviewers found fatal flaws: wrong timing (post-implementation), wrong location (users don't have the Reference Plane), unenforceable (PROMPT_ONLY guidance), product contradiction, and layering violations.

**This design's solution:** Replace runtime dual-plane reading with a **mandatory build-time gate** that compares a *semantic hash* of each artifact's extracted fields against the vendor manifest. If they diverge, the build fails. Agents then read only the self-describing artifact (which carries `source_sha`, `transpiled_at`, `semantic_hash`, `contract_version`) and trust it — zero dual-plane burden.

---

## 2. How It Works (High-Level, In My Own Words)

### Data Flow

1. **Maintainer syncs upstream** → runs `vendor_upstream.py` → fetches pinned-SHA sources into `vendor/upstream/` → writes `vendor-manifest.json` (blob SHA-1 per file)
2. **Transpiler runs** → `build_skills.py` reads `upstream-sources.json` registry + `vendor/upstream/` → for each adopted component, extracts `{mechanism, target_phases, local_files, excerpt_signatures}` → computes **semantic hash** (SHA-256 of canonical JSON of those fields) → emits `component.md` with new frontmatter fields (`source_sha`, `source_path`, `transpiled_at`, `semantic_hash`, `contract_version`, `upstream_files[]`)
3. **Vendor manifest extended** → `vendor_upstream.py` now also reads the fresh `component.md` artifacts, pulls their `semantic_hash`, and writes `transpiler_output_hash` + `last_verified_at` per component into `vendor-manifest.json`
4. **Build gate runs** → `allrounder.py check-gate --verify-transpiler-fidelity` loads manifest + all `component.md` files → compares each artifact's `semantic_hash` against manifest's `transpiler_output_hash` → on mismatch: prints field-level diff, exits non-zero; on match: exits zero
5. **Export** → `export_plugin_repo.py` ships only `skills/` (distilled artifacts) to users. The distilled files carry the same semantic hash metadata, so agents in user workspaces can verify freshness (`transpiled_at` < 7 days) without ever seeing the Reference Plane.

### Key Insight: Semantic Hash vs Blob Hash

- **Blob SHA-1** (current): Detects *any* file change (whitespace, comments) → noisy, misses semantic drift in extracted fields
- **Semantic hash** (proposed): Hash of *only the extracted fields that matter* (`mechanism`, `target_phases`, `local_files`, `excerpt_signatures`) → stable across formatting changes, catches actual intent drift

---

## 3. Findings: Confusion Points, Undefined Terms, Implicit Assumptions, Missing Context

### 3.1 Critical Undefined Terms

| Term | Where Used | Why It's a Problem |
|------|------------|-------------------|
| **"Component"** | Throughout (e.g., "per component", "component.md", "component ID") | Never defined. Is it one `adopted[]` entry in `upstream-sources.json`? One upstream repo? One mechanism? The vendor manifest has `sources[]` (repos) but the design talks about "component" as a finer grain. |
| **"Mechanism"** | Registry `adopted[].mechanism`, semantic hash input | Described as a free-text string like `"DEFINE->SHIP lifecycle, interview-me, floor-guard..."` — but how is this parsed? Is it a single string or a list? How does the transpiler extract it? |
| **"Excerpt signatures"** | Semantic hash input: "SHA-256 of each matched file's first 500 lines (stable excerpt)" | What counts as a "matched file"? All files matching `upstream_paths` patterns? Only files that actually contributed to `local_files`? What if a file is <500 lines? |
| **"Contract version"** | Frontmatter field, CLI flag `--contract-version` | What changes between versions? Is there a schema? The design mentions `.egm/transpiler-contract-v1.json` but doesn't explain its role. |
| **"Tier" / "TIER1_ONLY"** | Non-Goals #5, Alternative D | Referenced but never explained. The registry has `"tier": "tier-1-skills"` but the design says "tier field unused in code." So what *is* it? |

### 3.2 Implicit Assumptions (Not Stated, But Required for the Design to Work)

1. **One-to-one mapping between `adopted[]` entries and `component.md` artifacts** — The design assumes each `adopted` entry in `upstream-sources.json` produces exactly one `component.md`. But the registry shows one repo can have multiple `adopted` entries (though current data shows one per repo). What if a repo adopts two disjoint mechanisms?

2. **`upstream_files[]` in frontmatter mirrors `vendor-manifest.json` files** — The design says `upstream_files` includes `blob_sha1` "from vendor-manifest." But the manifest tracks files by `upstream_path` + `blob_sha1` per *repo*, not per *component*. How does the transpiler know which subset of repo files belong to which component?

3. **Semantic hash determinism across runs** — The design says "canonical JSON" but doesn't specify key ordering, whitespace handling, or how `excerpt_signatures` are ordered. Python's `json.dumps()` with `sort_keys=True` works, but this should be explicit.

4. **`export_plugin_repo.py` already propagates semantic hash to distilled `skills/` files** — Section "5. `scripts/export_plugin_repo.py` — No Change Needed" claims this, but the current export script isn't shown to do this. This is a **risky assumption** that needs verification.

5. **Agents in user workspaces have access to `build/compiled/` artifacts** — CUJ 3 says "Agent reads `build/compiled/<repo>/<component>/component.md` (or distilled `skills/` file)." But the Non-Goals say "Distributing Reference Plane artifacts: `vendor/upstream/` and `build/compiled/` remain build-time only." **Contradiction**: if `build/compiled/` isn't distributed, how does the agent read it? The design must clarify that agents read the *distilled* `skills/` files, not `build/compiled/`.

### 3.3 Missing Context That Blocks Comprehension

| Missing Piece | Why It Matters |
|---------------|----------------|
| **Example `component.md` frontmatter (before/after)** | The design lists new fields but no concrete example. A new developer can't visualize the artifact structure. |
| **Example `vendor-manifest.json` entry (before/after)** | Same — the extension schema is shown in JSON but not in context of the full manifest. |
| **What `upstream-sources.json` `adopted[]` looks like for a *single* component** | The registry shows 33 sources with complex `adopted[]` arrays. The design treats "component" as atomic but the registry structure is hierarchical (repo → adopted[]). |
| **How `excerpt_signatures` are computed in practice** | "SHA-256 of each matched file's first 500 lines" — but matched by what? The `upstream_paths` globs? What about binary files? What if the glob matches 500 files? |
| **The "field-level diff" output format** | The gate promises "specific component IDs and field-level diff" but no example. How does a maintainer debug a mismatch? |
| **Relationship to `prove-run` / `verify-ledger` receipt system** | Non-Goals #4 says "Will extend the existing `prove-run`/`verify-ledger` receipt system... with transpiler fidelity metadata" but gives no details. Is this a separate PR? |

### 3.4 Cognitive Load Risks

1. **Two different "manifests" with overlapping concerns** — `vendor-manifest.json` (per-file blob SHA-1) vs. new `transpiler_output_hash` (per-component semantic hash). A new developer must understand why both exist and how they relate.

2. **Three different hash types** — Blob SHA-1 (vendor manifest), Semantic SHA-256 (artifact frontmatter + vendor manifest extension), Contract version (schema version). The design doesn't explain the *threat model* each addresses.

3. **The "Cross-Plane Layer" rejection rationale is dense** — Seven reviewers, five fatal flaws, but the design assumes familiarity with the rejected design. A new developer hasn't read that design, so the "Design Pivot" section reads as inside baseball.

4. **CUJ 3 contradicts Non-Goal #1** — As noted above, this is a direct comprehension blocker.

5. **Open Questions 1-5 are fundamental, not details** — The semantic hash algorithm (Q1), when the gate runs (Q2), collision handling (Q3), whether distilled files carry metadata (Q4), and migration strategy (Q5) are *architectural decisions*, not implementation details. Leaving them open makes the design feel incomplete.

### 3.5 Specific Confusing Passages

| Line(s) | Passage | Why It's Confusing |
|---------|---------|-------------------|
| 11 | "A transpiler (`build_skills.py`) reads the Reference Plane and emits transpiled artifacts (`build/compiled/<repo>/<component>/component.md`) that capture intent, phase mapping, and target files from upstream sources." | `<repo>/<component>` path structure implies two-level hierarchy, but registry has `sources[]` (repos) each with `adopted[]` (mechanisms). Is `<component>` = one `adopted[]` entry? |
| 46 | "Define a semantic hash of extracted fields (intent, phase mapping, target files, mechanism) — not blob SHA-1" | "Intent" and "mechanism" seem synonymous. "Phase mapping" = `target_phases`? "Target files" = `local_files`? The terminology is inconsistent. |
| 67 | "Options: (a) SHA-256 of canonical JSON of extracted fields, (b) deterministic hash of concatenated normalized fields, (c) structural hash (e.g., simhash) for fuzzy matching." | Option (c) "fuzzy matching" contradicts the goal of exact fidelity verification. Why is it even an option? |
| 172 | "`excerpt_signatures` = SHA-256 of each matched file's first 500 lines (stable excerpt)" | "Matched file" undefined. Also, "first 500 lines" is arbitrary — why not first 500 *bytes*? What about files with long license headers? |
| 196 | "`--max-staleness-days` (default 7) checks `transpiled_at` freshness" | Why 7 days? What if the upstream repo hasn't changed in months? The staleness check seems to assume frequent re-transpilation. |
| 208-211 | Alternative A rejection: "All 7 Goldfish reviewers identified fatal structural flaws" | This is an appeal to authority, not an explanation. A new developer can't evaluate the reasoning without reading 7 separate reviews. |

---

## 4. Summary: Can a New Developer Understand This?

**No — not without significant external context.** The design assumes familiarity with:

- The Allrounder two-plane architecture (Reference vs Product Plane)
- The `upstream-sources.json` registry structure and its `adopted[]` semantics
- The current `vendor-manifest.json` schema
- The `build_skills.py` transpiler's current output format
- The rejected "Cross-Plane Integration Layer" design and its seven reviews
- The `prove-run`/`verify-ledger` receipt system
- The `export_plugin_repo.py` distillation process

**To make this self-contained**, the design needs:

1. A **glossary** defining: Component, Mechanism, Excerpt Signature, Contract Version, Tier
2. **Concrete examples** of: `component.md` frontmatter (before/after), `vendor-manifest.json` entry (before/after), field-level diff output
3. **A diagram** showing the registry → transpiler → artifact → manifest → gate → export flow with *one concrete component* traced end-to-end
4. **Resolution of the CUJ 3 vs Non-Goal #1 contradiction** — explicitly state what agents read in user workspaces
5. **Move Open Questions 1-5 to the Technical Plan** with proposed answers, or mark them as "decided in PR #X"

The core idea (build-time semantic hash gate → self-describing artifacts → zero agent burden) is sound and well-motivated. The comprehension gaps are almost entirely about *missing scaffolding*, not flawed logic.
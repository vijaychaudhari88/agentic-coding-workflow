# Stage 8: Intermediate Zoom Out Review Report

**Target Document:** `.egm/verification-proof-enforcement/verification-proof-enforcement.md` (lines 1–264)  
**Reviewer:** `zoom_out` (`e345c754-0017-4319-8969-2fa35297ddf6`)

---

## Major Findings

1. **Mirror Drift Violation on `upstream-sources.json` & Ambiguous `verify/ledger.tsv` Entry:** `Target File #10` modifies `skills/allrounder-workflow/upstream-sources.json` without `workflows/allrounder/upstream-sources.json`, failing `check-gate` `mirror_pairs`; also clarify replacing vs duplicating `workflows/allrounder/bin/allrounder.py` in `verify/ledger.tsv`.
2. **Overlap Between `prove-run` Logging & `scripts/bounded-exec.sh` + Broken Self-Containment:** `P6` references `scripts/bounded-exec.sh` (not exported to standalone repos/plugins), while `prove-run` builds a duplicate `$TMPDIR` log writer + regex scraper using buffered `capture_output=True`. Unify on one boundary and drop `bounded-exec.sh` from `skills/`.
3. **YAGNI Receipt Fields, Speculative `.allrounder/` Ignore Rule, and Unconsumed Metadata:** `check-gate`/`P7` only need `fingerprint`, `command`, and `exit_code` (not `run_id`, `duration_ms`, `output_digest`, `log_path`, regex `observed_counts`, or `.allrounder/` in `init-project.py`).
4. **`P9` `git commit` & `CONTEXT_LEDGER.md` Updates Invalidate Valid Receipts:** Hash the effective workspace tree snapshot (`HEAD^{tree}` + working-tree overlay, separating doc/ledger updates or preserving tree equivalence across clean commit) instead of invalidating on `HEAD` change.
5. **Opt-In `--lane` Flag Preserves a Prompt-Compliance Bypass in `P8`:** Leaving bare `check-gate --root . --strict-ledger` unchecked invites omitted-flag bypass; persist active lane or auto-enforce on dirty code edits with explicit `--static-only` for stateless CI/export checks.
6. **Brittle `RECEIPT_PROXY_ONLY` Denylist & Undefined Non-Git `Lane 0` Behavior:** Restrict `allrounder.py` proxy blocklist to self-referential/noop commands (`check-gate`, `true`, `echo`) rather than language-specific tools; explicitly define `--lane 0` when `vcs == "none"`.

## Nits

7. **Altitude Drops (Implementation Weeds):** Trim private helper names/signatures (`_resolve_receipt_path`, regexes) from design plan into behavioral contracts.
8. **`P8` Prompt Guidance & Stale `P6` Link Clarification:** Keep `P6`/`commands/` relative links strictly inside `skills/` and distinguish `P8` closeout checks from stateless CI hygiene.

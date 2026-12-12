# Adoption Record · <owner/repo or tool name>

**Date:** `<YYYY-MM-DD>`
**Source:** `<https URL>`
**Pinned commit:** `<40-char SHA examined>`
**Recorded by:** `<name or agent>`

## S0 Intake
- **Mechanism claim:** `<one sentence: what it does that we lack>`
- **Surface:** `<skills | commands | prompts | CLI | MCP | docs>`

## S1 Screen
- **License:** `<SPDX id>` — `<verdict: allowed | skipped | unknown>`
- **Risk scan:** `<hooks, binaries, telemetry, prompt-injection findings — or "clean">`
- **Maintenance:** `<last commit / release signal>`

## S2 Fit
- **Target phases:** `<P1..P9>`
- **Overlaps:** `<existing sources or skills covering the same ground>`
- **Why not duplicate:** `<measured difference>`

## Decision
`<DISTILL | VENDOR-ONLY | REFERENCE | REJECT>`

**Reason:** `<gap filled, or the failing criterion>`

## S4 Distill (if DISTILL)
- **Files touched:** `<paths>`
- **Attribution section added:** `<yes/no + path>`

## S5 Snapshot (if DISTILL or VENDOR-ONLY)
- **Vendor path:** `vendor/upstream/<owner>__<repo>/`
- **Snapshot SHA:** `<sha in vendor-manifest.json>`

## S6 Registry
- **Registry id / name / tier:** `<...>`
- **`local_files` updated:** `<yes/no>`

## S7 Evidence
```text
<paste command output summaries: adoption_check, stub-audit, check-gate, tests>
```

## S8 Ship and Rollback
- **Manifest rebuilt:** `<yes/no>`
- **Rollback:** `<stage-local steps>`

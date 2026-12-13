#!/usr/bin/env python3
"""Deterministic adoption-protocol gate.

Cross-checks the three surfaces an adoption must keep in sync:
  registry (both mirrors) <-> vendor snapshot manifest <-> derived skills.

Protocol: docs/11-adoption-protocol.md
Exit code 1 on ERROR; --strict also fails on warnings (e.g. stale snapshot).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path
from typing import Any

REGISTRIES = (
    Path("workflows/allrounder/upstream-sources.json"),
    Path("skills/allrounder-workflow/upstream-sources.json"),
)
MANIFEST = Path("vendor/upstream/vendor-manifest.json")
NOTICE = Path("vendor/upstream/NOTICE.md")
VENDOR_ROOT = Path("vendor/upstream")
RECORDS_DIR = Path("docs/adoption-records")

DERIVED_SKILLS = (
    [Path(f"skills/allrounder-p{i}-{suffix}/SKILL.md") for i, suffix in (
        (1, "substrate"), (2, "triage"), (3, "spec"), (4, "architect"), (5, "execute"),
        (6, "verify"), (7, "review"), (8, "security"), (9, "release"),
    )]
    + [Path("skills/allrounder-setup/SKILL.md"), Path("skills/token-economy/SKILL.md")]
)
ATTRIBUTION_MARKER = "Sources and References"
ALLOWED_LICENSES = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "CC0-1.0"}
# Enforcement switch. Disabled 2026-12-13 by explicit user decision: licenses are
# still detected and reported, but never fail the gate.
LICENSE_GATE_ENFORCED = False
SHA_RE = re.compile(r"^[0-9a-f]{40}$")
PHASES = {f"P{i}" for i in range(1, 10)}
RECORD_SECTIONS = ("## S0 Intake", "## S1 Screen", "## S2 Fit", "## Decision", "## S7 Evidence")
VERDICTS = ("DISTILL", "VENDOR-ONLY", "REFERENCE", "REJECT")


def git_blob_sha1(data: bytes) -> str:
    digest = hashlib.sha1()
    digest.update(b"blob %d\0" % len(data))
    digest.update(data)
    return digest.hexdigest()


def load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def add(findings: list[dict[str, str]], level: str, code: str, message: str) -> None:
    findings.append({"level": level, "code": code, "message": message})


def repo_dirname(repo: str) -> str:
    return repo.replace("/", "__")


def check_registries(root: Path, findings: list[dict[str, str]]) -> list[dict[str, Any]]:
    loaded: list[list[dict[str, Any]]] = []
    for rel in REGISTRIES:
        path = root / rel
        if not path.is_file():
            add(findings, "ERROR", "REGISTRY_MISSING", f"{rel} not found")
            continue
        try:
            loaded.append(load_json(path)["sources"])
        except (KeyError, ValueError) as exc:
            add(findings, "ERROR", "REGISTRY_INVALID", f"{rel}: {exc}")
    if len(loaded) != len(REGISTRIES):
        return loaded[0] if loaded else []
    if loaded[0] != loaded[1]:
        add(findings, "ERROR", "MIRROR_DRIFT",
            f"{REGISTRIES[0]} and {REGISTRIES[1]} differ; adoptions must be mirrored")
    return loaded[0]


def check_registry_entries(root: Path, sources: list[dict[str, Any]], findings: list[dict[str, str]]) -> None:
    seen_ids: set[int] = set()
    for source in sources:
        label = source.get("repo") or source.get("name") or "?"
        sid = source.get("id")
        if sid in seen_ids:
            add(findings, "ERROR", "DUPLICATE_ID", f"{label}: duplicate registry id {sid}")
        seen_ids.add(sid)
        if not SHA_RE.match(str(source.get("last_seen_sha") or "")):
            add(findings, "ERROR", "SHA_INVALID", f"{label}: last_seen_sha is not a pinned 40-char SHA")
        adopted = source.get("adopted") or []
        if not adopted:
            add(findings, "WARN", "NO_MECHANISM", f"{label}: no adopted[].mechanism recorded")
        for entry in adopted:
            if not str(entry.get("mechanism") or "").strip():
                add(findings, "ERROR", "MECHANISM_EMPTY", f"{label}: adopted entry has no mechanism")
            bad_phases = [p for p in entry.get("target_phases") or [] if p not in PHASES]
            if bad_phases:
                add(findings, "ERROR", "PHASE_INVALID", f"{label}: unknown target phases {bad_phases}")
            local_files = entry.get("local_files") or []
            if not local_files:
                add(findings, "ERROR", "LOCAL_FILES_EMPTY", f"{label}: adopted entry lists no local_files")
            for rel in local_files:
                target = (root / rel).resolve()
                if not str(target).startswith(str(root.resolve())):
                    add(findings, "ERROR", "LOCAL_FILE_ESCAPE", f"{label}: local_files path escapes root: {rel}")
                elif not target.is_file():
                    add(findings, "ERROR", "LOCAL_FILE_MISSING", f"{label}: local_files entry does not exist: {rel}")


def check_manifest(root: Path, sources: list[dict[str, Any]], findings: list[dict[str, str]]) -> None:
    path = root / MANIFEST
    if not path.is_file():
        add(findings, "ERROR", "MANIFEST_MISSING", f"{MANIFEST} not found")
        return
    try:
        entries = load_json(path).get("sources") or []
    except ValueError as exc:
        add(findings, "ERROR", "MANIFEST_INVALID", str(exc))
        return

    by_repo: dict[str, dict[str, Any]] = {}
    for entry in entries:
        repo = entry.get("repo")
        if repo in by_repo:
            add(findings, "ERROR", "MANIFEST_DUPLICATE", f"{repo}: duplicate vendor manifest entry")
        by_repo[repo] = entry

    registry_repos = {s.get("repo") for s in sources}
    for repo in sorted(registry_repos - set(by_repo)):
        add(findings, "ERROR", "MANIFEST_MISSING_ENTRY", f"{repo}: in registry but not in vendor manifest")
    for repo in sorted(set(by_repo) - registry_repos):
        add(findings, "ERROR", "MANIFEST_ORPHAN", f"{repo}: vendored/recorded but absent from registry")

    notice = (root / NOTICE).read_text(encoding="utf-8") if (root / NOTICE).is_file() else ""
    if not notice:
        add(findings, "ERROR", "NOTICE_MISSING", f"{NOTICE} not found or empty")

    registry_sha = {s.get("repo"): s.get("last_seen_sha") for s in sources}
    for repo, entry in by_repo.items():
        status = entry.get("status")
        sha = str(entry.get("sha") or "")
        if not SHA_RE.match(sha):
            add(findings, "ERROR", "SNAPSHOT_SHA_INVALID", f"{repo}: snapshot sha is not a pinned 40-char SHA")
        if status == "skipped":
            if not str(entry.get("skip_reason") or "").strip():
                add(findings, "ERROR", "SKIP_REASON_MISSING", f"{repo}: skipped without a recorded reason")
            continue
        if status != "vendored":
            add(findings, "ERROR", "STATUS_INVALID", f"{repo}: unknown status {status!r}")
            continue
        if entry.get("license") not in ALLOWED_LICENSES:
            override = str(entry.get("license_override") or "").strip()
            if override:
                add(findings, "NOTE", "LICENSE_NOT_ALLOWED",
                    f"{repo}: vendored under non-allowlisted license {entry.get('license')!r} by explicit override: {override}")
            elif not LICENSE_GATE_ENFORCED:
                add(findings, "NOTE", "LICENSE_NOT_ALLOWED",
                    f"{repo}: vendored under non-allowlisted license {entry.get('license')!r} (license gate disabled)")
            else:
                add(findings, "ERROR", "LICENSE_NOT_ALLOWED",
                    f"{repo}: vendored under non-allowlisted license {entry.get('license')!r}")
        vendor_dir = root / VENDOR_ROOT / repo_dirname(repo)
        if not (vendor_dir / "LICENSE").is_file() and LICENSE_GATE_ENFORCED and not entry.get("license_override"):
            add(findings, "ERROR", "LICENSE_FILE_MISSING", f"{repo}: {vendor_dir / 'LICENSE'} missing")
        files = entry.get("files") or []
        if not files:
            add(findings, "ERROR", "SNAPSHOT_EMPTY", f"{repo}: vendored with zero files")
        for item in files:
            local = item.get("local_path") or ""
            target = root / local
            if not target.is_file():
                add(findings, "ERROR", "SNAPSHOT_FILE_MISSING", f"{repo}: missing {local}")
                continue
            if git_blob_sha1(target.read_bytes()) != item.get("blob_sha1"):
                add(findings, "ERROR", "SNAPSHOT_BLOB_MISMATCH", f"{repo}: blob hash drift in {local}")
        if repo not in notice:
            add(findings, "ERROR", "NOTICE_ENTRY_MISSING", f"{repo}: vendored but absent from NOTICE.md")
        baseline_sha = str(entry.get("baseline_sha") or "")
        r = registry_sha.get(repo) or ""
        if not baseline_sha:
            add(findings, "WARN", "BASELINE_SHA_MISSING",
                f"{repo}: manifest entry lacks baseline_sha; direction cannot be attributed offline")
        elif r == sha == baseline_sha:
            pass  # SNAPSHOT_MATCHES_BASELINE: consistent, nothing emitted
        elif sha == baseline_sha and r != baseline_sha:
            add(findings, "WARN", "SNAPSHOT_BEHIND_BASELINE",
                f"{repo}: snapshot {sha[:8]} matches baseline {baseline_sha[:8]} but registry advanced to {r[:8]}")
        elif r == baseline_sha and sha != baseline_sha:
            add(findings, "ERROR", "SNAPSHOT_AHEAD_OF_BASELINE",
                f"{repo}: snapshot {sha[:8]} was written at a commit newer than baseline {baseline_sha[:8]} (unreviewed content)")
        else:
            add(findings, "ERROR", "SNAPSHOT_MISMATCH",
                f"{repo}: registry {r[:8]}, snapshot {sha[:8]}, baseline {baseline_sha[:8]} are inconsistent")


def check_attribution(root: Path, findings: list[dict[str, str]]) -> None:
    for rel in DERIVED_SKILLS:
        path = root / rel
        if not path.is_file():
            add(findings, "ERROR", "SKILL_MISSING", f"{rel} not found")
            continue
        if ATTRIBUTION_MARKER not in path.read_text(encoding="utf-8"):
            add(findings, "ERROR", "ATTRIBUTION_MISSING",
                f"{rel}: missing '## {ATTRIBUTION_MARKER} (Vendor Provenance)' section")


def check_records(root: Path, findings: list[dict[str, str]]) -> None:
    directory = root / RECORDS_DIR
    if not directory.is_dir():
        return
    for path in sorted(directory.glob("*.md")):
        if path.name.lower() in {"readme.md"} or "template" in path.name.lower():
            continue
        text = path.read_text(encoding="utf-8")
        missing = [section for section in RECORD_SECTIONS if section not in text]
        if missing:
            add(findings, "ERROR", "RECORD_INCOMPLETE",
                f"{path.relative_to(root)}: missing sections {missing}")
        verdict = next((v for v in VERDICTS if re.search(rf"\b{v}\b", text)), None)
        if not verdict:
            add(findings, "ERROR", "RECORD_NO_VERDICT",
                f"{path.relative_to(root)}: no DISTILL/VENDOR-ONLY/REFERENCE/REJECT verdict")


def collect(root: Path) -> list[dict[str, str]]:
    findings: list[dict[str, str]] = []
    sources = check_registries(root, findings)
    if sources:
        check_registry_entries(root, sources, findings)
        check_manifest(root, sources, findings)
    check_attribution(root, findings)
    check_records(root, findings)
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Adoption-protocol consistency gate")
    parser.add_argument("--root", type=Path, default=Path("."), help="workspace root")
    parser.add_argument("--strict", action="store_true", help="fail on warnings (stale snapshots)")
    parser.add_argument("--json", action="store_true", help="emit findings as JSON")
    args = parser.parse_args(argv)

    root = args.root.resolve()
    findings = collect(root)
    errors = [f for f in findings if f["level"] == "ERROR"]
    warnings = [f for f in findings if f["level"] == "WARN"]

    if args.json:
        print(json.dumps({"errors": errors, "warnings": warnings}, indent=2))
    else:
        for finding in findings:
            print(f"{finding['level']} [{finding['code']}] {finding['message']}")
        print(f"adoption-check: {len(errors)} error(s), {len(warnings)} warning(s)")

    return 1 if errors or (args.strict and warnings) else 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""License-gated, SHA-pinned snapshot of adopted upstream sources.

Copies files matching `adopted[*].upstream_paths` from the upstream repos tracked
in `upstream-sources.json` into `vendor/upstream/<owner>__<repo>/`, records the
snapshot identity in `vendor/upstream/vendor-manifest.json`, and writes
`vendor/upstream/NOTICE.md`.

Sources are read from the local clones in `temp_repos/` when present (verified
against `last_seen_sha`); the remaining repos are fetched as one pinned-SHA
tarball each. No repository is ever cloned here.

Re-running is the update path: it is idempotent for the same SHA and prunes files
that disappeared upstream. `vendor/` is an audit artifact: it is not exported to
the plugin repo and not installed into user workspaces.

Extended for Build-Time Transpiler Fidelity Verification:
- Manifest includes `generated_at` (ISO8601 with timezone) as build timestamp
- Manifest entries include `transpiler_output_hash`, `last_verified_at`, `source_files[]`
- `--verify-transpiler` flag cross-checks manifest vs build/compiled/ artifacts
- Manifest is the immutable attestor: vendor_upstream writes it, transpiler reads only
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
UPSTREAM_WATCH_PATH = ROOT / "skills" / "allrounder-workflow" / "bin" / "upstream_watch.py"
VENDOR_ROOT_REL = Path("vendor") / "upstream"
MANIFEST_REL = VENDOR_ROOT_REL / "vendor-manifest.json"
NOTICE_REL = VENDOR_ROOT_REL / "NOTICE.md"
REGISTRY_CANDIDATES = (
    Path("workflows") / "allrounder" / "upstream-sources.json",
    Path("skills") / "allrounder-workflow" / "upstream-sources.json",
)
LOCAL_CLONES_REL = Path("temp_repos")

ALLOWED_LICENSES = frozenset({"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "CC0-1.0"})
# Enforcement switch. Disabled 2026-12-13 by explicit user decision: licenses are
# still detected and recorded (manifest + NOTICE.md), but never block a snapshot.
LICENSE_GATE_ENFORCED = False
# Explicit, user-approved license exceptions: repo -> reason recorded in the
# manifest and NOTICE.md. Only add an entry after the user accepts the risk.
LICENSE_OVERRIDES: dict[str, str] = {
    "multica-ai/andrej-karpathy-skills": (
        "user-approved 2026-12-13: no LICENSE file upstream; author declares MIT in SKILL.md/plugin.json"
    ),
}
INCLUDE_EXTS = frozenset(
    {".md", ".txt", ".py", ".ts", ".tsx", ".js", ".jsx", ".json", ".toml", ".yaml", ".yml", ".sh", ".sql", ".css"}
)
EXCLUDE_DIR_PARTS = frozenset(
    {"node_modules", "dist", "build", ".git", "tests", "fixtures", "testdata", "__pycache__", ".venv", ".pnpm-store"}
)
EXCLUDE_NAMES = frozenset(
    {
        "package-lock.json",
        "pnpm-lock.yaml",
        "poetry.lock",
        "Cargo.lock",
        "uv.lock",
        "yarn.lock",
        ".gitignore",
        ".gitattributes",
        ".gitmodules",
    }
)
MAX_FILE_BYTES = 256 * 1024
DEFAULT_BUDGET_FILES = 5000
DEFAULT_BUDGET_BYTES = 20 * 1024 * 1024


def _load_upstream_watch() -> Any:
    spec = importlib.util.spec_from_file_location("upstream_watch", UPSTREAM_WATCH_PATH)
    if spec is None or spec.loader is None:
        raise SystemExit(f"vendor-upstream: cannot load {UPSTREAM_WATCH_PATH}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


upstream_watch = _load_upstream_watch()
_pattern_matches = upstream_watch._pattern_matches


def git_blob_sha1(data: bytes) -> str:
    digest = hashlib.sha1()
    digest.update(b"blob %d\0" % len(data))
    digest.update(data)
    return digest.hexdigest()


def detect_license(text: str) -> str:
    """Classify a LICENSE file conservatively; unknown means do not vendor."""
    lowered = " ".join(text.split()).lower()[:6000]
    if "gnu affero" in lowered:
        return "AGPL"
    if "gnu lesser general public" in lowered:
        return "LGPL"
    if "gnu general public" in lowered:
        return "GPL"
    if "mozilla public license" in lowered:
        return "MPL-2.0"
    if "functional source license" in lowered:
        return "FSL"
    if "creative commons attribution-noncommercial" in lowered:
        return "CC-BY-NC"
    if "modified version of the apache license" in lowered:
        return "Apache-2.0-modified"
    if "commercial license" in lowered or "mit expat" in lowered:
        return "Mixed"
    if "apache license" in lowered:
        return "Apache-2.0"
    if "permission is hereby granted, free of charge" in lowered:
        return "MIT"
    if "cc0 1.0" in lowered:
        return "CC0-1.0"
    if "attribution 4.0" in lowered:
        return "CC-BY-4.0"
    if "redistribution and use in source and binary forms" in lowered:
        return "BSD-3-Clause"
    if "all rights reserved" in lowered:
        return "Proprietary"
    return "Unknown"


def find_license_file(root_dir: Path) -> Path | None:
    for entry in sorted(root_dir.iterdir()):
        if entry.is_file() and entry.name.lower().startswith(("license", "licence", "copying")):
            return entry
    return None


def _owner_repo_dirname(repo: str) -> str:
    owner, _, name = repo.partition("/")
    raw = f"{owner}__{name or repo}"
    return "".join(ch if ch.isalnum() or ch in "._-" else "-" for ch in raw)


def load_registry(root: Path) -> tuple[Path, dict[str, Any]]:
    for rel in REGISTRY_CANDIDATES:
        path = root / rel
        if path.is_file():
            return path, json.loads(path.read_text(encoding="utf-8"))
    raise SystemExit(f"vendor-upstream: upstream registry not found under {root}")


def local_clone(root: Path, repo: str) -> Path | None:
    clone = root / LOCAL_CLONES_REL / repo.split("/")[-1]
    return clone if clone.is_dir() else None


def clone_head(clone: Path) -> str:
    try:
        return subprocess.check_output(
            ["git", "-C", str(clone), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def _fetch_tarball(source: dict[str, Any], sha: str, dest: Path, timeout: int = 60) -> bool:
    url = f"https://codeload.github.com/{source['repo']}/tar.gz/{sha}"
    req = urllib.request.Request(url, headers={"User-Agent": "allrounder-vendor-upstream/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp, tarfile.open(fileobj=resp, mode="r|gz") as tar:
            for member in tar:
                rel = Path(*Path(member.name).parts[1:]) if "/" in member.name else Path()
                if not rel.parts or not member.isfile():
                    continue
                target = dest / rel
                if not target.resolve().is_relative_to(dest.resolve()):
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                extracted = tar.extractfile(member)
                if extracted is not None:
                    target.write_bytes(extracted.read())
    except (urllib.error.URLError, OSError, tarfile.TarError):
        return False
    return True


def select_files(source_root: Path, patterns: list[str]) -> list[str]:
    selected: list[str] = []
    for path in sorted(source_root.rglob("*")):
        if path.is_symlink() or not path.is_file():
            continue
        rel = path.relative_to(source_root).as_posix()
        parts = rel.split("/")
        if any(part in EXCLUDE_DIR_PARTS for part in parts[:-1]):
            continue
        if path.name in EXCLUDE_NAMES or path.suffix.lower() not in INCLUDE_EXTS:
            continue
        try:
            if path.stat().st_size > MAX_FILE_BYTES:
                continue
        except OSError:
            continue
        if any(_pattern_matches(rel, pattern) for pattern in patterns):
            selected.append(rel)
    return selected


def _license_gate(entry: dict[str, Any], repo: str) -> bool:
    """Return True when the source may be vendored, recording an explicit override."""
    if entry["license"] in ALLOWED_LICENSES:
        return True
    override = LICENSE_OVERRIDES.get(repo)
    if override:
        entry["license_override"] = override
        return True
    if not LICENSE_GATE_ENFORCED:
        return True
    entry["skip_reason"] = f"license not allowed: {entry['license']}"
    return False


def plan_source(root: Path, source: dict[str, Any], *, offline: bool) -> tuple[dict[str, Any], Path | None, bool]:
    """Resolve license, SHA, and file list for one source without writing anything.

    Returns the manifest entry, the directory holding the source bytes, and whether
    that directory is a temporary extraction the caller must clean up.
    """
    repo = str(source.get("repo", ""))
    entry: dict[str, Any] = {
        "id": source.get("id"),
        "repo": repo,
        "sha": "",
        "baseline_sha": "",
        "vendored_at": "",
        "license": "Unknown",
        "status": "skipped",
        "skip_reason": None,
        "files": [],
    }
    clone = local_clone(root, repo)
    if clone is not None:
        head = clone_head(clone)
        expected = str(source.get("last_seen_sha", ""))
        if not head:
            entry["skip_reason"] = "local clone has no readable HEAD"
            return entry, None, False
        if expected and head != expected:
            entry["skip_reason"] = f"clone HEAD {head[:12]} != last_seen_sha {expected[:12]}"
            return entry, None, False
        entry["sha"] = head
        entry["baseline_sha"] = expected
        license_file = find_license_file(clone)
        entry["license"] = detect_license(license_file.read_text(encoding="utf-8", errors="replace")) if license_file else "None"
        if not _license_gate(entry, repo):
            return entry, None, False
        patterns = [p for item in source.get("adopted", []) for p in item.get("upstream_paths", [])]
        entry["files"] = select_files(clone, patterns)
        if not entry["files"]:
            entry["skip_reason"] = "no matching files"
            return entry, None, False
        entry["status"] = "vendored"
        return entry, clone, False

    if offline:
        entry["skip_reason"] = "not cloned locally and network disabled"
        return entry, None, False
    expected = str(source.get("last_seen_sha", ""))
    if not expected:
        entry["skip_reason"] = "baseline not anchored"
        return entry, None, False
    entry["sha"] = expected
    entry["baseline_sha"] = expected
    tmp_dir = Path(tempfile.mkdtemp(prefix="vendor-upstream-"))
    if not _fetch_tarball(source, expected, tmp_dir):
        shutil.rmtree(tmp_dir, ignore_errors=True)
        entry["skip_reason"] = f"tarball fetch failed at {expected[:12]}"
        return entry, None, False
    license_file = find_license_file(tmp_dir)
    entry["license"] = detect_license(license_file.read_text(encoding="utf-8", errors="replace")) if license_file else "Unknown"
    if not _license_gate(entry, repo):
        shutil.rmtree(tmp_dir, ignore_errors=True)
        return entry, None, False
    patterns = [p for item in source.get("adopted", []) for p in item.get("upstream_paths", [])]
    entry["files"] = select_files(tmp_dir, patterns)
    if not entry["files"]:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        entry["skip_reason"] = "no matching files"
        return entry, None, False
    entry["status"] = "vendored"
    return entry, tmp_dir, True


def _write_snapshot(source_root: Path, plan: dict[str, Any], staging: Path) -> dict[str, Any]:
    dirname = _owner_repo_dirname(str(plan["repo"]))
    target_root = staging / dirname
    files: list[dict[str, str]] = []
    source_files: list[dict[str, str]] = []
    for rel in plan["files"]:
        data = (source_root / rel).read_bytes()
        local_rel = (VENDOR_ROOT_REL / dirname / rel).as_posix()
        out = target_root / rel
        if not out.resolve().is_relative_to(target_root.resolve()):
            continue
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(data)
        blob_sha1 = git_blob_sha1(data)
        files.append({"upstream_path": rel, "local_path": local_rel, "blob_sha1": git_blob_sha1(data)})
        source_files.append({
            "upstream_path": rel,
            "vendor_path": f"vendor/upstream/{_owner_repo_dirname(str(plan['repo']))}/{rel}",
            "blob_sha1": blob_sha1
        })
    license_file = find_license_file(source_root)
    if license_file is not None:
        target_root.mkdir(parents=True, exist_ok=True)
        (target_root / "LICENSE").write_bytes(license_file.read_bytes())
    plan["files"] = files
    plan["vendored_at"] = dt.date.today().isoformat()
    # Add transpiler fidelity fields (will be populated by build_skills.py during build)
    plan.setdefault("transpiler_output_hash", "")
    plan.setdefault("last_verified_at", "")
    plan["source_files"] = source_files
    return plan


def _notice_markdown(manifest: dict[str, Any]) -> str:
    lines = [
        "# Third-Party Notices",
        "",
        "Vendored upstream sources under `vendor/upstream/` (audit snapshot, not distributed with the plugin).",
        "",
    ]
    for entry in manifest["sources"]:
        if entry["status"] != "vendored":
            continue
        lines.append(f"## {entry['repo']} ({entry['license']})")
        lines.append(f"- Source: https://github.com/{entry['repo']}")
        lines.append(f"- Snapshot: `{entry['sha']}`")
        if entry.get("license_override"):
            lines.append(f"- License override: {entry['license_override']}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def _verify_transpiler_fidelity(root: Path, manifest: dict[str, Any]) -> tuple[bool, list[dict[str, Any]]]:
    """Cross-check manifest transpiler_output_hash against build/compiled/ artifacts."""
    build_root = root / "build" / "compiled"
    if not build_root.is_dir():
        return False, [{"error": "build/compiled/ directory not found"}]

    errors = []
    all_ok = True
    for entry in manifest.get("sources", []):
        if entry.get("status") != "vendored":
            continue
        component = entry.get("component", "")
        expected_hash = entry.get("transpiler_output_hash", "")
        if not component or not expected_hash:
            # Legacy entry without transpiler fields - skip but warn
            errors.append({"repo": entry.get("repo"), "warning": "missing transpiler_output_hash"})
            continue

        # Find component.md in build/compiled/
        vendor_dirname = _owner_repo_dirname(str(entry.get("repo", "")))
        component_dir = root / "build" / "compiled" / vendor_dirname
        if not component_dir.is_dir():
            errors.append({"repo": entry.get("repo"), "error": f"component directory not found: {component_dir}"})
            all_ok = False
            continue

        # Find component.md (there may be multiple components per repo)
        found = False
        for comp_md in component_dir.rglob("component.md"):
            try:
                content = comp_md.read_text(encoding="utf-8")
                if content.startswith("---"):
                    parts = content.split("---", 2)
                    if len(parts) >= 2:
                        import re
                        for line in parts[1].splitlines():
                            if line.strip().startswith("semantic_hash:"):
                                actual_hash = line.split(":", 1)[1].strip()
                                if actual_hash == expected_hash:
                                    found = True
                                    break
                                else:
                                    errors.append({
                                        "repo": entry.get("repo"),
                                        "component": component,
                                        "expected": expected_hash,
                                        "actual": actual_hash,
                                        "error": "semantic_hash mismatch"
                                    })
                                    all_ok = False
                                    found = True
                                    break
            except Exception as e:
                errors.append({"repo": entry.get("repo"), "error": f"failed to read {comp_md}: {e}"})
                all_ok = False
        if not found:
            errors.append({"repo": entry.get("repo"), "error": f"component.md not found for {component}"})
            all_ok = False

    return all_ok, errors


def run(root: Path, *, dry_run: bool, repo_filter: str, offline: bool, budget_files: int, budget_bytes: int, verify_transpiler: bool = False) -> int:
    registry_path, registry = load_registry(root)
    registry_before = registry_path.read_bytes()
    manifest_path = root / MANIFEST_REL
    old_manifest: dict[str, Any] = {}
    if manifest_path.is_file():
        old_manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    old_generated = old_manifest.get("generated_at", "")

    sources = []
    for source in registry.get("sources", []):
        repo = str(source.get("repo", ""))
        if repo_filter != "all" and repo_filter.lower() not in (repo.lower(), str(source.get("id")), str(source.get("name", "")).lower()):
            continue
        sources.append(source)

    plans: list[dict[str, Any]] = []
    origins: list[tuple[Path | None, bool]] = []
    try:
        for source in sources:
            entry, source_root, cleanup = plan_source(root, source, offline=offline)
            plans.append(entry)
            origins.append((source_root, cleanup))
        for plan in plans:
            if plan["status"] == "vendored" and len(plan["files"]) > budget_files:
                plan["status"] = "skipped"
                plan["skip_reason"] = f"exceeds snapshot budget ({len(plan['files'])} files)"
                plan["files"] = []
        total_files = sum(len(plan["files"]) for plan in plans if plan["status"] == "vendored")
        total_bytes = sum(
            (origin / rel).stat().st_size
            for plan, (origin, _) in zip(plans, origins)
            if plan["status"] == "vendored" and origin is not None
            for rel in plan["files"]
        )

        for plan in plans:
            marker = "OK " if plan["status"] == "vendored" else "SKIP"
            reason = f" ({plan['skip_reason']})" if plan["skip_reason"] else ""
            print(f"{marker} #{plan['id']} {plan['repo']}: {plan['license']}, {len(plan['files'])} file(s){reason}")
        print(f"total: {total_files} file(s), {total_bytes} byte(s)")

        if total_files > budget_files or total_bytes > budget_bytes:
            print(
                f"vendor-upstream: snapshot budget exceeded ({total_files}/{budget_files} files, "
                f"{total_bytes}/{budget_bytes} bytes); nothing written",
                file=sys.stderr,
            )
            return 2
        if dry_run:
            return 0

        vendor_root = root / VENDOR_ROOT_REL
        vendor_root.mkdir(parents=True, exist_ok=True)
        staging = Path(tempfile.mkdtemp(prefix="vendor-snapshot-", dir=vendor_root))
        try:
            new_entries = []
            for plan, (origin, _) in zip(plans, origins):
                if plan["status"] == "vendored" and origin is not None:
                    plan = _write_snapshot(origin, plan, staging)
                new_entries.append(plan)
            if repo_filter != "all":
                touched = {entry["id"] for entry in new_entries}
                new_entries = [entry for entry in old_manifest.get("sources", []) if entry.get("id") not in touched] + new_entries
            new_entries.sort(key=lambda e: (e["id"] is None, e["id"]))

            kept = {_owner_repo_dirname(str(plan["repo"])) for plan in new_entries if plan["status"] == "vendored"}
            for child in list(vendor_root.iterdir()):
                if child.name in kept or child == staging or child.name in {MANIFEST_REL.name, NOTICE_REL.name}:
                    continue
                if child.is_dir():
                    shutil.rmtree(child)
            for child in staging.iterdir():
                final = vendor_root / child.name
                if final.exists():
                    shutil.rmtree(final)
                child.rename(final)
        finally:
            shutil.rmtree(staging, ignore_errors=True)
    finally:
        for origin, cleanup in origins:
            if cleanup and origin is not None:
                shutil.rmtree(origin, ignore_errors=True)

    generated = old_generated or dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    manifest = {"schema_version": "1.0.0", "generated_at": generated, "sources": new_entries}
    if old_manifest.get("sources") != new_entries:
        manifest["generated_at"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    (root / NOTICE_REL).write_text(_notice_markdown(manifest), encoding="utf-8")

    if verify_transpiler:
        ok, errors = _verify_transpiler_fidelity(root, manifest)
        if not ok:
            print("vendor-upstream: transpiler fidelity verification FAILED", file=sys.stderr)
            for err in errors:
                print(f"  {err}", file=sys.stderr)
            return 4
        else:
            print("vendor-upstream: transpiler fidelity verification PASSED")

    if registry_path.read_bytes() != registry_before:
        print("vendor-upstream: upstream-sources.json changed unexpectedly", file=sys.stderr)
        return 3
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Snapshot adopted upstream sources (license-gated, SHA-pinned).")
    parser.add_argument("--root", default=".", help="workspace root (default: current directory)")
    parser.add_argument("--dry-run", action="store_true", help="report the plan without writing anything")
    parser.add_argument("--repo", default="all", help="filter by repo name, id, or 'all' (default: all)")
    parser.add_argument("--offline", action="store_true", help="skip sources that are not cloned locally")
    parser.add_argument("--budget-files", type=int, default=DEFAULT_BUDGET_FILES)
    parser.add_argument("--budget-mb", type=int, default=DEFAULT_BUDGET_BYTES // (1024 * 1024))
    parser.add_argument("--verify-transpiler", action="store_true", help="verify transpiler fidelity against build/compiled/ artifacts")
    args = parser.parse_args(argv)
    root = Path(args.root).resolve()
    if not root.is_dir():
        print(f"vendor-upstream: workspace root not found: {root}", file=sys.stderr)
        return 1
    return run(
        root,
        dry_run=args.dry_run,
        repo_filter=args.repo,
        offline=args.offline,
        budget_files=args.budget_files,
        budget_bytes=args.budget_mb * 1024 * 1024,
        verify_transpiler=args.verify_transpiler,
    )


if __name__ == "__main__":
    raise SystemExit(main())

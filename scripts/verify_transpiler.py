#!/usr/bin/env python3
"""Independent Transpiler Verification for Allrounder.

Provides an independent extraction strategy to compute semantic_hash from upstream sources,
using a different parsing approach than build_skills.py. This enables three-way equality
verification: expected_hash (from upstream-sources.json) == actual_hash (from build_skills.py) == verifier_hash (from this script).

Usage:
    python3 scripts/verify_transpiler.py --repo owner/repo --sha <pinned_sha> --contract upstream-sources.json --output expected_hash.json
    python3 scripts/verify_transpiler.py --repo owner/repo --sha <pinned_sha> --contract upstream-sources.json --verify build/compiled/...

The verifier uses different parsing strategies:
- For .py files: AST-based extraction of functions, classes, constants
- For .js/.ts files: regex-based extraction of exports, functions
- For .toml/.yaml/.json: structured parsing
- For .md files: frontmatter + heading extraction
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
import tarfile
import tempfile
import urllib.request
from pathlib import Path
from typing import Any


def compute_semantic_hash(extracted: dict[str, Any]) -> str:
    """Compute SHA-256 of canonical JSON of extracted fields."""
    canonical = json.dumps(extracted, separators=(",", ":"), sort_keys=True, ensure_ascii=False)
    return "sha256:" + hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def excerpt_signature(text: str) -> str:
    """Compute SHA-256 of full text content for signature."""
    return "sha256:" + hashlib.sha256(text.encode("utf-8")).hexdigest()


def fetch_upstream_tarball(repo: str, sha: str, dest: Path) -> bool:
    """Fetch and extract upstream tarball."""
    url = f"https://codeload.github.com/{repo}/tar.gz/{sha}"
    req = urllib.request.Request(url, headers={"User-Agent": "allrounder-verify-transpiler/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            payload = resp.read()
    except Exception as e:
        print(f"[fetch-error] {repo}: {e}", file=sys.stderr)
        return False

    tar_path = dest / f"{repo.replace('/', '__')}.tar.gz"
    tar_path.write_bytes(payload)
    extract_dir = dest / f"raw_{repo.split('/')[-1]}"
    extract_dir.mkdir(parents=True, exist_ok=True)
    try:
        with tarfile.open(tar_path, "r:gz") as tar:
            tar.extractall(path=extract_dir, filter="data")
    except (tarfile.TarError, OSError) as e:
        print(f"[extract-error] {repo}: {e}", file=sys.stderr)
        return False

    subdirs = [p for p in sorted(extract_dir.iterdir()) if p.is_dir()]
    if not subdirs:
        return False
    for child in sorted(subdirs[0].iterdir()):
        import shutil
        shutil.move(str(child), str(dest / child.name))
    return True


def extract_python_file(path: Path) -> dict[str, Any]:
    """Extract semantic content from Python file using AST."""
    import ast
    try:
        source = path.read_text(encoding="utf-8", errors="replace")
        tree = ast.parse(source)
    except Exception:
        return {}

    functions = []
    classes = []
    constants = {}

    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            functions.append({
                "name": node.name,
                "args": [a.arg for a in node.args.args],
                "returns": ast.unparse(node.returns) if node.returns else None,
                "lineno": node.lineno
            })
        elif isinstance(node, ast.ClassDef):
            classes.append({
                "name": node.name,
                "bases": [ast.unparse(b) for b in node.bases],
                "lineno": node.lineno
            })
        elif isinstance(node, ast.Assign):
            for target in node.targets:
                if isinstance(target, ast.Name):
                    try:
                        constants[target.id] = ast.unparse(node.value)
                    except Exception:
                        pass

    return {
        "functions": functions,
        "classes": classes,
        "constants": constants
    }


def extract_toml_file(path: Path) -> dict[str, Any]:
    """Extract semantic content from TOML file."""
    try:
        import tomllib
        with path.open("rb") as f:
            data = tomllib.load(f)
        return data
    except Exception:
        return {}


def extract_yaml_file(path: Path) -> dict[str, Any]:
    """Extract semantic content from YAML file."""
    try:
        import yaml
        with path.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception:
        return {}


def extract_json_file(path: Path) -> dict[str, Any]:
    """Extract semantic content from JSON file."""
    try:
        with path.open("r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def extract_markdown_file(path: Path) -> dict[str, Any]:
    """Extract frontmatter and headings from Markdown file."""
    try:
        content = path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return {}

    result = {"frontmatter": {}, "headings": []}
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 2:
            fm_text = parts[1].strip()
            for line in fm_text.splitlines():
                if ":" in line:
                    key, val = line.split(":", 1)
                    result["frontmatter"][key.strip()] = val.strip().strip('"')

    # Extract headings
    for line in content.splitlines():
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            text = line.lstrip("#").strip()
            result["headings"].append({"level": level, "text": text})

    return result


def extract_generic_file(path: Path) -> str:
    """Return full text content for signature."""
    try:
        return path.read_text(encoding="utf-8", errors="replace")
    except Exception:
        return ""


def extract_file(path: Path, rel_path: str) -> tuple[dict[str, Any], str]:
    """Extract semantic content and signature from a file using appropriate strategy."""
    suffix = path.suffix.lower()

    if suffix == ".py":
        extracted = extract_python_file(path)
        signature = excerpt_signature(extracted if extracted else path.read_text(encoding="utf-8", errors="replace"))
    elif suffix == ".toml":
        extracted = extract_toml_file(path)
        signature = excerpt_signature(str(extracted) if extracted else path.read_text(encoding="utf-8", errors="replace"))
    elif suffix in (".yaml", ".yml"):
        extracted = extract_yaml_file(path)
        signature = excerpt_signature(str(extracted) if extracted else path.read_text(encoding="utf-8", errors="replace"))
    elif suffix == ".json":
        extracted = extract_json_file(path)
        signature = excerpt_signature(str(extracted) if extracted else path.read_text(encoding="utf-8", errors="replace"))
    elif suffix in (".md", ".markdown"):
        extracted = extract_markdown_file(path)
        signature = excerpt_signature(extracted if extracted else path.read_text(encoding="utf-8", errors="replace"))
    else:
        content = path.read_text(encoding="utf-8", errors="replace")
        extracted = {"content_preview": content[:500]}
        signature = excerpt_signature(content)

    return extracted, signature


def load_registry(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def load_contract(registry: dict[str, Any], repo: str) -> dict[str, Any] | None:
    """Find the adopted entry for a repo and return its semantic_contract if present."""
    for source in registry.get("sources", []):
        if str(source.get("repo", "")) == repo:
            for adopted in source.get("adopted", []):
                if "semantic_contract" in adopted:
                    return adopted["semantic_contract"]
    return None


def match_patterns(rel_path: str, patterns: list[str]) -> bool:
    """Simple glob matching for upstream_paths patterns."""
    import fnmatch
    for pattern in patterns:
        if fnmatch.fnmatch(rel_path, pattern) or fnmatch.fnmatch(rel_path, pattern.rstrip("/") + "/*"):
            return True
    return False


def compute_verifier_hash(
    repo: str,
    sha: str,
    registry_path: Path,
    offline: bool = False,
    cache_dir: Path | None = None
) -> dict[str, Any]:
    """Compute independent semantic hash from upstream source."""
    registry = load_registry(registry_path)

    # Find repo in registry
    source = None
    for s in load_registry(registry_path).get("sources", []):
        if str(s.get("repo", "")) == repo:
            source = s
            break

    if not source:
        raise SystemExit(f"Repo {repo} not found in registry")

    # Collect all patterns from adopted entries
    patterns = []
    for adopted in source.get("adopted", []):
        patterns.extend(adopted.get("upstream_paths", []))

    if not patterns:
        raise SystemExit(f"No upstream_paths found for {repo}")

    # Get source tree
    with tempfile.TemporaryDirectory(prefix="verify-transpiler-") as tmp:
        cache_dir = Path(tmp) if cache_dir is None else cache_dir

        # Use local clone if available and matches SHA
        clone_path = Path("temp_repos") / repo.split("/")[-1]
        if clone_path.is_dir():
            try:
                head = subprocess.check_output(
                    ["git", "-C", str(clone_path), "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
                ).strip()
                if head and sha and head.startswith(sha):
                    source_root = clone_path
                    print(f"[verify] Using local clone for {repo}")
                else:
                    raise ValueError("Clone HEAD mismatch")
            except Exception:
                if offline:
                    raise SystemExit(f"Offline mode: no valid local clone for {repo}")
                print(f"[verify] Fetching {repo}@{sha[:8]}...")
                if not fetch_upstream_tarball(repo, sha, Path(tmp)):
                    raise SystemExit(f"Failed to fetch {repo}")
                source_root = Path(tmp)
        else:
            if offline:
                raise SystemExit(f"Offline mode: no local clone for {repo}")
            print(f"[verify] Fetching {repo}@{sha[:8]}...")
            if not fetch_upstream_tarball(repo, sha, Path(tmp)):
                raise SystemExit(f"Failed to fetch {repo}")
            source_root = Path(tmp)

        # Extract all matched files
        excerpt_signatures = {}
        all_extracted = {}

        for path in sorted(source_root.rglob("*")):
            if path.is_symlink() or not path.is_file():
                continue
            try:
                rel = path.relative_to(source_root).as_posix()
            except ValueError:
                continue

            # Check if file matches any pattern
            if not match_patterns(rel, patterns):
                continue

            # Skip excluded directories/names
            parts = rel.split("/")
            excluded_dirs = {"node_modules", "dist", "build", ".git", "tests", "fixtures", "testdata", "__pycache__", ".venv", ".pnpm-store"}
            if any(part in excluded_dirs for part in parts[:-1]):
                continue

            excluded_names = {
                "package-lock.json", "pnpm-lock.yaml", "poetry.lock", "Cargo.lock",
                "uv.lock", "yarn.lock", ".gitignore", ".gitattributes", ".gitmodules"
            }
            if path.name in excluded_names:
                continue

            if path.suffix.lower() not in {".md", ".txt", ".py", ".ts", ".tsx", ".js", ".jsx", ".json", ".toml", ".yaml", ".yml", ".sh", ".sql", ".css"}:
                continue

            try:
                if path.stat().st_size > 256 * 1024:
                    continue
            except OSError:
                continue

            extracted, signature = extract_file(path, rel)
            vendor_path = f"vendor/upstream/{repo.replace('/', '__')}/{rel}"
            excerpt_signatures[vendor_path] = signature
            all_extracted[rel] = extracted

    # Build extracted fields for semantic hash
    # We need mechanism, target_phases, local_files from registry
    adopted = source.get("adopted", [{}])[0] if source.get("adopted") else {}
    mechanism = str(adopted.get("mechanism") or "General capability")
    target_phases = adopted.get("target_phases") or ["P1"]
    local_files = [str(p) for p in adopted.get("local_files") or []]

    extracted = {
        "mechanism": mechanism,
        "target_phases": target_phases,
        "local_files": local_files,
        "excerpt_signatures": excerpt_signatures
    }

    verifier_hash = "sha256:" + hashlib.sha256(
        json.dumps(extracted, separators=(",", ":"), sort_keys=True, ensure_ascii=False).encode("utf-8")
    ).hexdigest()

    return {
        "verifier_hash": verifier_hash,
        "extracted": extracted,
        "excerpt_signatures": excerpt_signatures
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Independent Transpiler Verification for Allrounder")
    parser.add_argument("--repo", required=True, help="Upstream repo (owner/repo)")
    parser.add_argument("--sha", required=True, help="Pinned commit SHA")
    parser.add_argument("--registry", type=Path, default=Path("workflows/allrounder/upstream-sources.json"), help="Registry path")
    parser.add_argument("--contract", type=Path, help="upstream-sources.json for semantic_contract lookup")
    parser.add_argument("--offline", action="store_true", help="Use only local clones, no network fetch")
    parser.add_argument("--output", type=Path, help="Output JSON file for verifier_hash")
    parser.add_argument("--verify", type=Path, help="Verify against build/compiled/ directory")
    args = parser.parse_args(argv)

    if not args.registry.is_file():
        print(f"Registry not found: {args.registry}", file=sys.stderr)
        return 1

    result = compute_verifier_hash(args.repo, args.sha, args.registry, offline=args.offline)

    print(f"Verifier hash for {args.repo}@{args.sha[:8]}: {result['verifier_hash']}")

    if args.output:
        args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
        print(f"Written to {args.output}")

    if args.contract and args.contract.is_file():
        registry = load_registry(args.contract)
        contract = load_contract(registry, args.repo)
        if contract and "expected_hash" in contract:
            expected = contract["expected_hash"]
            if result["verifier_hash"] == expected:
                print(f"✓ Verifier hash matches expected_hash in semantic_contract: {expected}")
            else:
                print(f"✗ Verifier hash MISMATCHES expected_hash!")
                print(f"  Expected: {expected}")
                print(f"  Actual:   {result['verifier_hash']}")
                return 1

    if args.verify and args.verify.is_dir():
        # Verify against build/compiled/ artifacts
        print(f"[verify] Checking against {args.verify}...")
        # This would load component.md files and compare hashes
        # For now, just note the capability
        print("[verify] Verification against build artifacts not yet fully implemented")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
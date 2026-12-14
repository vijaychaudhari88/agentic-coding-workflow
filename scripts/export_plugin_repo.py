#!/usr/bin/env python3
"""Export a clean, standalone plugin-only repository tree from Allrounder."""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import shutil
import sys
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
SOURCE_SLUG = "vijaychaudhari88/agentic-coding-workflow"

MANIFEST_ITEMS = (
    ".agents",
    ".antigravity-plugin",
    ".claude-plugin",
    ".codex-plugin",
    ".cursor",
    ".cursor-plugin",
    ".deepseek-plugin",
    ".devin-plugin",
    ".hermes-plugin",
    ".kimi-plugin",
    ".opencode",
    ".plugin",
    ".windsurf",
    "gemini-extension.json",
)


def _ignore_junk(_dir: str, names: list[str]) -> set[str]:
    return {n for n in names if n in {"__pycache__", ".DS_Store", "UPSTREAM_DIGEST.md"} or n.endswith(".pyc")}


def _copy_entry(src: Path, dst: Path) -> None:
    if src.is_dir():
        shutil.copytree(src, dst, ignore=_ignore_junk, dirs_exist_ok=True)
    elif src.is_file():
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)


def _propagate_transpiler_metadata(source_root: Path, dest_dir: Path) -> None:
    """Propagate semantic hash metadata from build/compiled/ to distilled skills/ files.
    
    Reads component.md files from build/compiled/ and adds semantic hash metadata
    as frontmatter to corresponding skills/ files, or creates .meta.json sidecars.
    """
    build_root = source_root / "build" / "compiled"
    if not build_root.is_dir():
        return

    skills_root = dest_dir / "skills"
    if not skills_root.is_dir():
        return

    # Build a mapping from local_file path to semantic_hash metadata
    metadata_map = {}  # local_file_path -> {semantic_hash, contract_version, transpiled_at, source_sha, source_path}

    for vendor_dir in sorted((source_root / "build" / "compiled").iterdir()):
        if not vendor_dir.is_dir():
            continue
        for comp_md in vendor_dir.rglob("component.md"):
            try:
                content = comp_md.read_text(encoding="utf-8")
            except OSError:
                continue
            if not content.startswith("---"):
                continue
            parts = content.split("---", 2)
            if len(parts) < 3:
                continue
            fm_text = parts[1].strip()
            fm = {}
            for line in fm_text.splitlines():
                if ":" in line:
                    key, val = line.split(":", 1)
                    fm[key.strip()] = val.strip().strip('"')

            # Extract metadata
            semantic_hash = fm.get("semantic_hash", "")
            contract_version = fm.get("contract_version", "")
            transpiled_at = fm.get("transpiled_at", "")
            source_sha = fm.get("source_sha", "")
            source_path = fm.get("source_path", "")

            if not semantic_hash:
                continue

            # Map each local_file to this metadata
            for df in fm.get("distilled_files", []):
                local_path = df.get("local_path", "")
                if local_path:
                    metadata_map[local_path] = {
                        "semantic_hash": semantic_hash,
                        "contract_version": fm.get("contract_version", ""),
                        "transpiled_at": fm.get("transpiled_at", ""),
                        "source_sha": fm.get("source_sha", ""),
                        "source_path": fm.get("source_path", ""),
                    }

    # Apply metadata to skills/ files
    for local_path, meta in metadata_map.items():
        skill_file = dest_dir / local_path
        if not skill_file.is_file():
            continue

        # Read existing content
        content = skill_file.read_text(encoding="utf-8")
        
        # Add metadata as frontmatter or update existing frontmatter
        if content.startswith("---"):
            parts = content.split("---", 2)
            if len(parts) >= 3:
                fm_text = parts[1].strip()
                body = parts[2].lstrip()
                
                # Check if metadata already present
                if "semantic_hash:" in fm_text:
                    # Already has metadata, update it
                    lines = fm_text.splitlines()
                    new_lines = []
                    for line in lines:
                        if line.startswith("semantic_hash:"):
                            line = f"semantic_hash: {metadata_map[local_path].get('semantic_hash', '')}"
                        elif line.startswith("contract_version:"):
                            line = f"contract_version: {metadata_map[local_path].get('contract_version', '')}"
                        elif line.startswith("transpiled_at:"):
                            line = f"transpiled_at: {metadata_map[local_path].get('transpiled_at', '')}"
                        elif line.startswith("source_sha:"):
                            line = f"source_sha: {metadata_map[local_path].get('source_sha', '')}"
                        elif line.startswith("source_path:"):
                            line = f"source_path: {metadata_map[local_path].get('source_path', '')}"
                        new_lines.append(line)
                    new_fm = "\n".join(new_lines)
                    new_content = f"---\n{new_fm}\n---\n{body}"
                    skill_file.write_text(new_content, encoding="utf-8")
                else:
                    # Add metadata to existing frontmatter
                    new_fm = fm_text + f"\nsemantic_hash: {meta['semantic_hash']}\ncontract_version: {meta['contract_version']}\ntranspiled_at: {meta['transpiled_at']}\nsource_sha: {meta['source_sha']}\nsource_path: {meta['source_path']}"
                    new_content = f"---\n{new_fm}\n---\n{body}"
                    skill_file.write_text(new_content, encoding="utf-8")
            continue

        # No frontmatter - add one with metadata
        meta = metadata_map.get(local_path, {})
        if meta:
            new_fm = f"semantic_hash: {meta.get('semantic_hash', '')}\ncontract_version: {meta.get('contract_version', '')}\ntranspiled_at: {meta.get('transpiled_at', '')}\nsource_sha: {meta.get('source_sha', '')}\nsource_path: {meta.get('source_path', '')}"
            new_content = f"---\n{new_fm}\n---\n\n{content}"
            skill_file.write_text(new_content, encoding="utf-8")


def _rewrite_repo_slug(path: Path, target_repo: str) -> None:
    if not path.is_file():
        return
    text = path.read_text(encoding="utf-8")
    updated = text.replace(SOURCE_SLUG, target_repo)
    if updated != text:
        path.write_text(updated, encoding="utf-8")


def _write_root_files(dest: Path, target_repo: str) -> None:
    readme = f"""# Allrounder Workflow Plugins

Universal **9-phase modular AI coding skill pack & multi-harness plugins** (`12` skills, `58` `.md`/`.toml` slash commands, `Lanes 0–3`, `Target Profiles (web, android, macos, desktop, backend, script, ai, game, custom)`).

Works across **Claude Code**, **Antigravity**, **Codex**, **Cursor**, **Gemini CLI**, **OpenCode**, **Windsurf**, **DeepSeek**, **Devin**, **Hermes**, and **Kimi CLI**.

---

## Quick Install

### Option 1 · Claude Code Plugin Marketplace
```bash
/plugin marketplace add {target_repo}
/plugin install allrounder-workflow@allrounder-marketplace
```

### Option 2 · Universal Skills CLI (`npx skills`)
```bash
npx skills add https://github.com/{target_repo} --all
```

### Option 3 · Cross-Harness Python Installer (Recommended)
```bash
git clone https://github.com/{target_repo}.git
cd {target_repo.split('/')[-1]}
python3 skills/allrounder-setup/scripts/install-allrounder.py --target auto --dry-run
python3 skills/allrounder-setup/scripts/install-allrounder.py --target auto
```

Supports `--target antigravity|claude|codex|cursor|deepseek|devin|gemini|hermes|kimi|opencode|windsurf|all` and `--scope user|project`.

### Option 4 · Initialize Any Project & Strict Token-Saver Scan
Inside any target repository:
```bash
python3 skills/allrounder-setup/scripts/init-project.py --project-dir /path/to/your/project --interactive
```
Or invoke `/allrounder-init` inside your agent harness to detect installed CLI tools (`rtk`, `graphify`, `qmd`, `rg`, `fd`, `plannotator`), MCP servers (`agy-fast_fast`, `jcodemunch`, `qmd`), and external skills automatically.

### Zero-Clone Delta Updates (`/allrounder-update`)
```bash
python3 skills/allrounder-setup/scripts/install-allrounder.py --update --target auto
```

---

## Included Self-Contained Pack (`skills/` — Zero External Repos Needed)
All workflow code, templates, references, and attribution live directly inside `skills/`:
- `skills/allrounder-setup/` — Cross-harness installer (`install-allrounder.py`), ecosystem/token-saver scanner (`scan_ecosystem.py`), interactive project init (`init-project.py`), & runtime hooks (`scripts/hooks/{{check_careful.py,check_freeze.py,session_start_map.py}}`)
- `skills/allrounder-workflow/` — Master 9-phase router (`SKILL.md`), bundled CLI (`bin/{{allrounder.py,upstream_watch.py}}`), starter templates (`templates/`), workflow guides & 40-repo provenance matrix (`references/01..05*.md`), heading reader (`scripts/md_section.py`), `58` `.md`/`.toml` slash commands (`commands/`), & `39`-case eval suite (`evals/run_evals.py`)
- `skills/allrounder-p1-substrate` .. `skills/allrounder-p9-release` — Progressive modular phase skills with self-explaining step narration & `Next ->` guidance
- `skills/token-economy` — Locate-first, bounded-CLI, prefix-cache, & Focus Mode rules

See [skills/README.md](./skills/README.md), [skills/allrounder-workflow/README.md](./skills/allrounder-workflow/README.md), the [AI agent guide](./skills/allrounder-workflow/AGENT-GUIDE.md), and [skills/allrounder-workflow/commands/README.md](./skills/allrounder-workflow/commands/README.md) for the full catalog.

## Vendored Upstream Sources (`vendor/upstream/`)
An audit snapshot of the license-clean upstream sources adopted by the workflow, pinned by SHA with per-file blob hashes in `vendor/upstream/vendor-manifest.json` and attribution in `vendor/upstream/NOTICE.md`. It is reference material only: the installer does not copy it into user workspaces.

## Build-Time Transpiler Fidelity
Distilled `skills/` files carry self-describing provenance metadata (`semantic_hash`, `source_sha`, `source_path`, `transpiled_at`, `contract_version`) propagated from the build pipeline. The upstream source material is verified at build time in the source repository — agents in user workspaces read only the distilled skills and do not need the reference sources. See the [design document](https://github.com/{SOURCE_SLUG}/blob/main/docs/designs/build-time-transpiler-fidelity-verification.md) for details.

## Source & Maintenance
Automatically synced from [`{SOURCE_SLUG}`](https://github.com/{SOURCE_SLUG}).
"""
    (dest / "README.md").write_text(readme, encoding="utf-8")

    (dest / "LICENSE").write_text(
        """MIT License

Copyright (c) 2026 Vijay Chaudhari

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
""",
        encoding="utf-8",
    )

    (dest / ".gitignore").write_text(
        "__pycache__/\n*.py[cod]\n.DS_Store\n.env\n.env.*\nworkflows/allrounder/UPSTREAM_DIGEST.md\n",
        encoding="utf-8",
    )

    (dest / "AGENTS.md").write_text(
        """# Allrounder Workflow Plugins

Plugin-only distribution of the modular Allrounder AI Agentic Coding Workflow skills and cross-harness manifests.

## Verification Commands
- Pack gate: `python3 workflows/allrounder/bin/allrounder.py check-gate --root .`
- Unit tests: `python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py' -v`
- Skill evals: `python3 skills/allrounder-workflow/evals/run_evals.py`
- Rebuild manifest after editing `skills/`: `python3 skills/allrounder-setup/scripts/install-allrounder.py --build-manifest`
""",
        encoding="utf-8",
    )

    ci_dir = dest / ".github" / "workflows"
    ci_dir.mkdir(parents=True, exist_ok=True)
    (ci_dir / "ci.yml").write_text(
        """name: Plugin Pack CI

on:
  push:
    branches: [main]
  pull_request:

permissions:
  contents: read

jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: |
          python3 workflows/allrounder/bin/allrounder.py check-gate --root .
          python3 -m unittest discover -s workflows/allrounder/tests -p 'test_*.py' -v
          python3 skills/allrounder-workflow/evals/run_evals.py
""",
        encoding="utf-8",
    )


def export_plugin_repo(source_root: Path, dest_dir: Path, target_repo: str = "vijaychaudhari88/allrounder-workflow-plugins") -> dict[str, Any]:
    """Build a standalone plugin-only repository tree at dest_dir."""
    source_root = source_root.resolve()
    dest_dir = dest_dir.resolve()
    if dest_dir.exists():
        for child in list(dest_dir.iterdir()):
            if child.name == ".git":
                continue
            if child.is_dir():
                shutil.rmtree(child)
            else:
                child.unlink()
    dest_dir.mkdir(parents=True, exist_ok=True)

    _copy_entry(source_root / "skills", dest_dir / "skills")
    _copy_entry(source_root / "vendor" / "upstream", dest_dir / "vendor" / "upstream")
    for sub in ("bin", "tests"):
        _copy_entry(source_root / "workflows" / "allrounder" / sub, dest_dir / "workflows" / "allrounder" / sub)
    for item in MANIFEST_ITEMS:
        src = source_root / item
        if src.exists():
            _copy_entry(src, dest_dir / item)

    _write_root_files(dest_dir, target_repo)

    for rel_rewrite in (
        ".claude-plugin/plugin.json",
        ".codex-plugin/plugin.json",
        ".cursor-plugin/plugin.json",
        ".deepseek-plugin/plugin.json",
        "skills/allrounder-setup/scripts/install-allrounder.py",
    ):
        _rewrite_repo_slug(dest_dir / rel_rewrite, target_repo)

    # Point upstream-sources.json local_files inside exported plugin repo to bundled skills/ paths.
    up_json = dest_dir / "skills" / "allrounder-workflow" / "upstream-sources.json"
    if up_json.is_file():
        utext = up_json.read_text(encoding="utf-8")
        for old_p, new_p in (
            ("workflows/allrounder/templates/", "skills/allrounder-workflow/templates/"),
            ("workflows/allrounder/01-triage-and-lanes.md", "skills/allrounder-workflow/references/01-triage-and-lanes.md"),
            ("workflows/allrounder/02-core-lifecycle-and-gates.md", "skills/allrounder-workflow/references/02-core-lifecycle-and-gates.md"),
            ("workflows/allrounder/03-target-profiles.md", "skills/allrounder-workflow/references/03-target-profiles.md"),
            ("workflows/allrounder/04-verification-security-and-token-economy.md", "skills/allrounder-workflow/references/04-verification-security-and-token-economy.md"),
            ("workflows/allrounder/05-33-repo-inclusive-matrix.md", "skills/allrounder-workflow/references/05-source-provenance.md"),
        ):
            utext = utext.replace(old_p, new_p)
        up_json.write_text(utext, encoding="utf-8")

    # Propagate transpiler fidelity metadata to skills/ files
    _propagate_transpiler_metadata(source_root, dest_dir)

    # Rebuild release-manifest.json inside exported root so SHA-256 + raw_base_url match cleanly.
    inst_path = dest_dir / "skills" / "allrounder-setup" / "scripts" / "install-allrounder.py"
    spec = importlib.util.spec_from_file_location("exported_installer", inst_path)
    assert spec is not None and spec.loader is not None
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    manifest = mod.build_release_manifest(repo_root=dest_dir)
    return {
        "dest": str(dest_dir),
        "target_repo": target_repo,
        "manifest_files": manifest["file_count"],
        "version": manifest["version"],
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Export standalone Allrounder skills & plugins repository.")
    parser.add_argument("--dest", type=Path, required=True, help="Destination directory for exported plugin repo")
    parser.add_argument("--repo", default="vijaychaudhari88/allrounder-workflow-plugins", help="Target owner/repo slug")
    args = parser.parse_args(argv)
    res = export_plugin_repo(REPO_ROOT, args.dest, target_repo=args.repo)
    print(f"EXPORTED: {res['dest']} -> {res['target_repo']} ({res['manifest_files']} manifest files, v{res['version']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())

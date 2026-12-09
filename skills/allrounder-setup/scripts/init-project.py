#!/usr/bin/env python3
"""Initialize or idempotently update a project directory for the Allrounder Workflow."""

from __future__ import annotations

import argparse
import importlib.util
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Callable

SETUP_SCRIPTS_DIR = Path(__file__).resolve().parent
if str(SETUP_SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SETUP_SCRIPTS_DIR))
import scan_ecosystem

SKILLS_ROOT = SETUP_SCRIPTS_DIR.parents[1]
REPO_ROOT = SETUP_SCRIPTS_DIR.parents[2]
_SKILL_TEMPLATES_DIR = SKILLS_ROOT / "allrounder-workflow" / "templates"
_LEGACY_TEMPLATES_DIR = REPO_ROOT / "workflows" / "allrounder" / "templates"
TEMPLATES_DIR = _SKILL_TEMPLATES_DIR if _SKILL_TEMPLATES_DIR.is_dir() else _LEGACY_TEMPLATES_DIR

MD_START = "<!-- >>> allrounder-workflow >>> -->"
MD_END = "<!-- <<< allrounder-workflow <<< -->"
HASH_START = "# >>> allrounder-workflow >>>"
HASH_END = "# <<< allrounder-workflow <<<"


def _load_install_module():
    spec = importlib.util.spec_from_file_location("install_allrounder", SETUP_SCRIPTS_DIR / "install-allrounder.py")
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


def detect_profile(dest: Path) -> str:
    """Infer primary project profile from marker files."""
    if (dest / "package.json").exists():
        return "web"
    if (dest / "build.gradle").exists() or (dest / "build.gradle.kts").exists():
        return "android"
    if (dest / "Package.swift").exists() or list(dest.glob("*.xcodeproj")):
        return "macos"
    if (dest / "pyproject.toml").exists() or (dest / "go.mod").exists() or (dest / "Cargo.toml").exists():
        return "backend"
    if list(dest.glob("*.sh")):
        return "scripts"
    return "custom"


def _upsert_managed_block(existing: str, block: str, start_marker: str, end_marker: str) -> tuple[str, str]:
    """Insert or replace a managed marker block cleanly. Returns (new_text, status)."""
    wrapped = f"{start_marker}\n{block.strip()}\n{end_marker}\n"
    if start_marker in existing and end_marker in existing:
        before, rest = existing.split(start_marker, 1)
        _, after = rest.split(end_marker, 1)
        after_clean = after.lstrip("\r\n")
        updated = before.rstrip("\r\n")
        if updated:
            updated += "\n\n"
        updated += wrapped
        if after_clean:
            updated += "\n" + after_clean
        return updated, ("unchanged" if updated == existing else "updated")

    base = existing.rstrip("\r\n")
    updated = f"{base}\n\n{wrapped}" if base else wrapped
    return updated, "updated"


def _render_agent_block(profile: str, ecosystem: dict[str, Any] | None = None) -> str:
    eco_line = ""
    if ecosystem is not None:
        ts = ecosystem["strict_token_savers"]
        cli_s = ", ".join(ts["cli"]) or "none"
        mcp_s = ", ".join(ts["mcp"]) or "none"
        sk_s = ", ".join(ts["skills"]) or "none"
        eco_line = (
            f"\n- **Strict Token-Savers & Ecosystem (`ECOSYSTEM_TOOLS.md`):** "
            f"Strictly prioritize CLI=[{cli_s}], MCP=[{mcp_s}], Skills=[{sk_s}] before raw file reads or verbose shell output; "
            f"improvise other detected tools per `ECOSYSTEM_TOOLS.md`."
        )
    return (
        "## Allrounder Workflow Contract\n"
        f"- **Target Profile:** `{profile}` (run `/allrounder-p2` to classify Lane `0–3` before editing).\n"
        "- **Workspace Map & Commands:** Read `CONTEXT_LEDGER.md` first on resume; use `/allrounder` (full) or `/allrounder-p1`..`/allrounder-p9`.\n"
        "- **Token Economy:** Locate via maps/graphs/`rg --files` before reading; read `<=200` lines/call; preserve static `<200`-line `AGENTS.md`; store live state only in `CONTEXT_LEDGER.md`.\n"
        "- **Verification & Zero-Slop:** No `TODO`/`FIXME`/stubs; run target runtime verification + security/gate checks after final edit."
        + eco_line
    )


def _render_ignore_block(kind: str) -> str:
    if kind == ".gitignore":
        return "node_modules/\n.venv/\n__pycache__/\ndist/\nbuild/\n.env\n.env.*\n*.local.md\ntemp_repos/\n**/graphify-out/\n_extract/\n"
    if kind == ".ignore":
        return "node_modules/\n.venv/\n__pycache__/\ndist/\nbuild/\n*.lock\n*-lock.yaml\npackage-lock.json\nyarn.lock\n*.min.js\n*.min.css\n*.map\n"
    return "node_modules/\n.venv/\n__pycache__/\ndist/\nbuild/\n*.lock\n*.png\n*.jpg\n*.jpeg\n*.webp\n*.pdf\n*.mp4\n.env\n.env.*\n"


def _read_template(name: str, replacements: dict[str, str]) -> str:
    tpl = TEMPLATES_DIR / name
    if not tpl.is_file():
        raise FileNotFoundError(f"Missing Allrounder template: {tpl}")
    text = tpl.read_text(encoding="utf-8")
    for k, v in replacements.items():
        text = text.replace(k, v)
    return text


def _wire_hooks_json(
    settings_path: Path,
    pre_event: str,
    careful_cmd: str,
    freeze_cmd: str,
    session_cmd: str,
    dry_run: bool,
    shell_matcher: str = "Bash",
    edit_matcher: str = "Edit|Write",
) -> str:
    """Safely merge PreTool/BeforeTool and SessionStart hooks into a JSON settings file."""
    existed = settings_path.is_file()
    if existed:
        try:
            data = json.loads(settings_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            data = {}
    else:
        data = {}

    hooks = data.setdefault("hooks", {})
    pre_tool = hooks.setdefault(pre_event, [])
    sess_start = hooks.setdefault("SessionStart", [])

    changed = False
    if not any("check_careful.py" in json.dumps(item) for item in pre_tool):
        pre_tool.append({"matcher": shell_matcher, "hooks": [{"type": "command", "command": careful_cmd}]})
        changed = True
    if not any("check_freeze.py" in json.dumps(item) for item in pre_tool):
        pre_tool.append({"matcher": edit_matcher, "hooks": [{"type": "command", "command": freeze_cmd}]})
        changed = True
    if not any("session_start_map.py" in json.dumps(item) for item in sess_start):
        sess_start.append({"hooks": [{"type": "command", "command": session_cmd}]})
        changed = True

    if not changed:
        return "unchanged"
    if not dry_run:
        settings_path.parent.mkdir(parents=True, exist_ok=True)
        settings_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    return "updated" if existed else "created"


def _install_project_hooks(dest: Path, dry_run: bool) -> dict[str, str]:
    """Wire runtime hooks into both .claude/settings.json and .gemini/settings.json."""
    hooks_dir = (Path(__file__).resolve().parent / "hooks").resolve()
    root_arg = str(dest.resolve())
    careful_cmd = f"python3 \"{hooks_dir / 'check_careful.py'}\""
    freeze_cmd = f"python3 \"{hooks_dir / 'check_freeze.py'}\" --root \"{root_arg}\""
    session_cmd = f"python3 \"{hooks_dir / 'session_start_map.py'}\" \"{root_arg}\""
    return {
        ".claude/settings.json": _wire_hooks_json(
            dest / ".claude" / "settings.json",
            "PreToolUse",
            careful_cmd,
            freeze_cmd,
            session_cmd,
            dry_run,
            shell_matcher="Bash",
            edit_matcher="Edit|Write",
        ),
        ".gemini/settings.json": _wire_hooks_json(
            dest / ".gemini" / "settings.json",
            "BeforeTool",
            careful_cmd,
            freeze_cmd,
            session_cmd,
            dry_run,
            shell_matcher="Bash|run_command|run_shell_command",
            edit_matcher="Edit|Write|edit_file|write_file",
        ),
    }


def init_project(
    dest: Path,
    profile: str | None = None,
    with_spec: bool = False,
    with_hooks: bool = False,
    target: str | None = None,
    mode: str = "symlink",
    dry_run: bool = False,
    home: Path | None = None,
    extra_skill_dirs: list[Path] | None = None,
    which_fn: Callable[[str], str | None] = shutil.which,
) -> dict:
    """Create missing directories/files and idempotently update existing agent/ignore files."""
    dest = dest.resolve()
    chosen_profile = profile or detect_profile(dest)
    ecosystem = scan_ecosystem.scan_workspace_ecosystem(
        dest,
        home=home,
        extra_skill_dirs=extra_skill_dirs,
        which_fn=which_fn,
    )

    created: list[str] = []
    updated: list[str] = []
    unchanged: list[str] = []
    warnings: list[str] = []

    dirs_to_ensure = [".out-of-scope", "docs/adr"]
    if chosen_profile == "ai":
        dirs_to_ensure.append("evals/cases")

    for d_rel in dirs_to_ensure:
        d_path = dest / d_rel
        if not d_path.exists():
            created.append(f"{d_rel}/")
            if not dry_run:
                d_path.mkdir(parents=True, exist_ok=True)

    scaffold_docs = {
        ".out-of-scope/README.md": (
            "# Out-of-Scope & Rejection Ledger\n\n"
            "Record deferred or explicitly rejected ideas here (`<slug>.md`) so agents do not re-propose them.\n"
        ),
        "docs/adr/README.md": (
            "# Architecture Decision Records (ADRs)\n\n"
            "Record non-trivial architecture decisions here (`ADR-001-<slug>.md`) during Phase 4.\n"
        ),
        "GLOSSARY.md": (
            "# Project Glossary\n\n"
            "Canonical domain terminology shared across specs, code, and agent skills so terms stay consistent.\n"
        ),
        "SCOPE.md": (
            "# Project Scope & Boundaries\n\n"
            "Explicit boundary statement defining what this project/module covers and what stays out of scope.\n"
        ),
    }
    for rel_doc, doc_body in scaffold_docs.items():
        doc_path = dest / rel_doc
        if not doc_path.exists():
            created.append(rel_doc)
            if not dry_run:
                doc_path.parent.mkdir(parents=True, exist_ok=True)
                doc_path.write_text(doc_body, encoding="utf-8")
        else:
            unchanged.append(rel_doc)

    # 1. Create or preserve CONTEXT_LEDGER.md
    ledger_path = dest / "CONTEXT_LEDGER.md"
    if not ledger_path.exists():
        body = _read_template(
            "CONTEXT_LEDGER.template.md",
            {
                "<web | android | macos | desktop | backend | script | ai | custom>": chosen_profile,
                "<Lane 0 | Lane 1 | Lane 2 | Lane 3>": "Pending Phase 2 Triage",
            },
        )
        created.append("CONTEXT_LEDGER.md")
        if not dry_run:
            ledger_path.parent.mkdir(parents=True, exist_ok=True)
            ledger_path.write_text(body, encoding="utf-8")
    else:
        unchanged.append("CONTEXT_LEDGER.md")

    # 2. Optional SPEC.md & SUBAGENT_BRIEF.md if absent
    if with_spec:
        spec_path = dest / "SPEC.md"
        if not spec_path.exists():
            spec_body = _read_template(
                "SPEC.template.md",
                {"<web | android | macos | desktop | backend | script | ai>": chosen_profile},
            )
            created.append("SPEC.md")
            if not dry_run:
                spec_path.write_text(spec_body, encoding="utf-8")
        else:
            unchanged.append("SPEC.md")

    # 2.5 Generate or idempotently update ECOSYSTEM_TOOLS.md
    eco_path = dest / "ECOSYSTEM_TOOLS.md"
    eco_body = scan_ecosystem.render_ecosystem_doc(ecosystem)
    if not eco_path.exists():
        created.append("ECOSYSTEM_TOOLS.md")
        if not dry_run:
            eco_path.parent.mkdir(parents=True, exist_ok=True)
            eco_path.write_text(eco_body, encoding="utf-8")
    else:
        existing_eco = eco_path.read_text(encoding="utf-8")
        if existing_eco != eco_body:
            updated.append("ECOSYSTEM_TOOLS.md")
            if not dry_run:
                eco_path.write_text(eco_body, encoding="utf-8")
        else:
            unchanged.append("ECOSYSTEM_TOOLS.md")

    # 3. Create or idempotently update agent instruction files
    agent_block = _render_agent_block(chosen_profile, ecosystem=ecosystem)
    try:
        skills_rel = SKILLS_ROOT.resolve().relative_to(dest.resolve()).as_posix()
    except ValueError:
        skills_rel = "skills" if (dest / "skills" / "allrounder-workflow").is_dir() else ".agent/skills"
    tpl_vars = {
        "{{ALLROUNDER_CLI}}": f"{skills_rel}/allrounder-workflow/bin/allrounder.py",
        "{{ALLROUNDER_DOC}}": f"{skills_rel}/allrounder-workflow/SKILL.md",
    }
    agents_md = dest / "AGENTS.md"
    if not agents_md.exists():
        base_agents = _read_template("AGENTS.template.md", tpl_vars)
        new_agents, _ = _upsert_managed_block(base_agents, agent_block, MD_START, MD_END)
        created.append("AGENTS.md")
        if not dry_run:
            dest.mkdir(parents=True, exist_ok=True)
            agents_md.write_text(new_agents, encoding="utf-8")
    else:
        existing_agents = agents_md.read_text(encoding="utf-8")
        new_agents, status = _upsert_managed_block(existing_agents, agent_block, MD_START, MD_END)
        if status == "updated":
            updated.append("AGENTS.md")
            if not dry_run:
                agents_md.write_text(new_agents, encoding="utf-8")
        else:
            unchanged.append("AGENTS.md")
        if len(new_agents.splitlines()) >= 200:
            warnings.append(f"AGENTS.md is {len(new_agents.splitlines())} lines (keep < 200 lines for prefix caching)")

    # Create CLAUDE.md if absent (pointer + managed block) and update GEMINI.md if present
    claude_md = dest / "CLAUDE.md"
    if not claude_md.exists() and not claude_md.is_symlink():
        base_claude = _read_template("AGENTS.template.md", tpl_vars)
        new_claude, _ = _upsert_managed_block(base_claude, agent_block, MD_START, MD_END)
        created.append("CLAUDE.md")
        if not dry_run:
            dest.mkdir(parents=True, exist_ok=True)
            claude_md.write_text(new_claude, encoding="utf-8")

    for alt_name in ("CLAUDE.md", "GEMINI.md"):
        if alt_name == "CLAUDE.md" and "CLAUDE.md" in created:
            continue
        alt_path = dest / alt_name
        if alt_path.exists() and not alt_path.is_symlink():
            existing_alt = alt_path.read_text(encoding="utf-8")
            new_alt, status = _upsert_managed_block(existing_alt, agent_block, MD_START, MD_END)
            if status == "updated":
                updated.append(alt_name)
                if not dry_run:
                    alt_path.write_text(new_alt, encoding="utf-8")
            else:
                unchanged.append(alt_name)

    # 4. Create or idempotently update ignore files
    for ig_name in (".gitignore", ".ignore", ".agentignore"):
        ig_path = dest / ig_name
        ig_block = _render_ignore_block(ig_name)
        if not ig_path.exists():
            new_ig = f"{HASH_START}\n{ig_block.strip()}\n{HASH_END}\n"
            created.append(ig_name)
            if not dry_run:
                ig_path.write_text(new_ig, encoding="utf-8")
        else:
            existing_ig = ig_path.read_text(encoding="utf-8")
            new_ig, status = _upsert_managed_block(existing_ig, ig_block, HASH_START, HASH_END)
            if status == "updated":
                updated.append(ig_name)
                if not dry_run:
                    ig_path.write_text(new_ig, encoding="utf-8")
            else:
                unchanged.append(ig_name)

    # 5. Optional project-local harness linking (auto-detects active harness when target == 'auto')
    harness_actions: list[str] = []
    if target:
        inst = _load_install_module()
        resolved_target = inst.detect_harness(dest) if target == "auto" else target
        targets = (
            ["antigravity", "claude", "codex", "cursor", "deepseek", "gemini", "opencode", "windsurf"]
            if resolved_target == "all"
            else [resolved_target]
        )
        skills = inst.discover_skills()
        for tgt in targets:
            skills_dest, cmds_dest, cmd_ext = inst.target_paths(tgt, "project", dest)
            cmds = inst.discover_commands(cmd_ext)
            for s in skills:
                harness_actions.append(inst.install_item(s, skills_dest / s.name, mode, dry_run, False))
            for c in cmds:
                harness_actions.append(inst.install_item(c, cmds_dest / c.name, mode, dry_run, False))

    if with_hooks:
        for rel_cfg, hook_status in _install_project_hooks(dest, dry_run=dry_run).items():
            if hook_status == "created":
                created.append(rel_cfg)
            elif hook_status == "updated":
                updated.append(rel_cfg)
            else:
                unchanged.append(rel_cfg)

    return {
        "project_dir": str(dest),
        "profile": chosen_profile,
        "dry_run": dry_run,
        "created": created,
        "updated": updated,
        "unchanged": unchanged,
        "warnings": warnings,
        "harness_actions": harness_actions,
        "ecosystem": ecosystem,
    }


def _prompt_choice(question: str, options: list[tuple[str, object]], input_fn=input) -> object:
    """Display a numbered multiple-choice prompt with option 1 as default recommendation."""
    print(f"\n{question}")
    for idx, (label, _) in enumerate(options, 1):
        print(f"  [{idx}] {label}")
    while True:
        raw = input_fn(f"Select [1-{len(options)}] (default 1): ").strip()
        if raw == "":
            return options[0][1]
        if raw.isdigit() and 1 <= int(raw) <= len(options):
            return options[int(raw) - 1][1]
        print(f"Invalid choice '{raw}'. Enter a number between 1 and {len(options)}.")


def prompt_interactive_options(dest: Path, input_fn=input) -> dict:
    """Ask all initialization questions with multiple-choice options and recommended defaults."""
    detected = detect_profile(dest.resolve())
    profile = _prompt_choice(
        "1. Target Project Profile:",
        [
            (f"Auto-detected: {detected} (Recommended)", detected),
            ("Web / SaaS / PWA (web)", "web"),
            ("Android (android)", "android"),
            ("macOS / Apple (macos)", "macos"),
            ("PC Desktop (desktop)", "desktop"),
            ("Backend / CLI / Libs (backend)", "backend"),
            ("Scripts / DevOps (scripts)", "scripts"),
            ("AI / Agent / RAG / MCP (ai)", "ai"),
        ],
        input_fn=input_fn,
    )
    with_spec = _prompt_choice(
        "2. Create starter SPEC.md if missing?",
        [
            ("Yes — Create starter SPEC.md if absent (Recommended)", True),
            ("No — Skip SPEC.md for now (only ledger & rules)", False),
        ],
        input_fn=input_fn,
    )
    inst = _load_install_module()
    detected_harness = inst.detect_harness(dest.resolve())
    harness_choice = _prompt_choice(
        "3. Install project-local skills & slash commands inside this repo?",
        [
            ("Environment plugin only — keep project repo clean (Recommended)", (None, "symlink")),
            (f"Symlink for auto-detected harness: {detected_harness}", (detected_harness, "symlink")),
            (f"Copy standalone files for auto-detected harness: {detected_harness}", (detected_harness, "copy")),
            ("Copy standalone files for all supported harnesses", ("all", "copy")),
        ],
        input_fn=input_fn,
    )
    dry_run = _prompt_choice(
        "4. Apply changes or preview first?",
        [
            ("Create missing files & safely merge into existing AGENTS.md/CLAUDE.md/ignore files (Recommended)", False),
            ("Dry-run preview only (no files modified)", True),
        ],
        input_fn=input_fn,
    )
    target, mode = harness_choice
    return {
        "profile": profile,
        "with_spec": with_spec,
        "target": target,
        "mode": mode,
        "dry_run": dry_run,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Initialize or update a project directory for Allrounder Workflow.")
    parser.add_argument("--project-dir", type=Path, default=Path.cwd())
    parser.add_argument("--profile", choices=["web", "android", "macos", "desktop", "backend", "scripts", "ai", "custom"])
    parser.add_argument("--with-spec", action="store_true", help="Also create SPEC.md if absent")
    parser.add_argument("--with-hooks", action="store_true", help="Wire check_careful.py and session_start_map.py hooks into .claude/settings.json")
    parser.add_argument(
        "--target",
        choices=["auto", "antigravity", "claude", "codex", "cursor", "deepseek", "devin", "gemini", "hermes", "kimi", "opencode", "windsurf", "all"],
        help="Also install/link project-local skills and slash commands ('auto' detects the active harness)",
    )
    parser.add_argument("--mode", choices=["symlink", "copy"], default="symlink")
    parser.add_argument("--interactive", action="store_true", help="Ask multiple-choice setup questions in terminal")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)

    if args.interactive:
        chosen = prompt_interactive_options(args.project_dir)
        args.profile = chosen["profile"]
        args.with_spec = chosen["with_spec"]
        args.target = chosen["target"]
        args.mode = chosen["mode"]
        args.dry_run = chosen["dry_run"]

    result = init_project(
        dest=args.project_dir,
        profile=args.profile,
        with_spec=args.with_spec,
        with_hooks=args.with_hooks,
        target=args.target,
        mode=args.mode,
        dry_run=args.dry_run,
    )
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        tag = "DRY-RUN" if result["dry_run"] else "INITIALIZED"
        print(f"[{tag}] {result['project_dir']} (profile: {result['profile']})")
        print(f"  Created ({len(result['created'])}): {', '.join(result['created']) or 'none'}")
        print(f"  Updated ({len(result['updated'])}): {', '.join(result['updated']) or 'none'}")
        print(f"  Unchanged ({len(result['unchanged'])}): {', '.join(result['unchanged']) or 'none'}")
        for w in result["warnings"]:
            print(f"  WARN: {w}")
        if result["harness_actions"]:
            print(f"  Project harness items processed: {len(result['harness_actions'])}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Install obra/superpowers skills into this project directory with slash commands.

Scope: project-local skills + slash commands only (no harness plugin registration).
Source of truth: vendor/upstream/obra__superpowers/skills (SHA-pinned snapshot,
obra/superpowers v7.0.2 @ 22f0b463).

Installs:
  skills/superpowers/<name>/...          - the 15 skills (full support files)
  .claude/commands/superpowers-<name>.md - Claude Code / DeepSeek Harness commands
  .opencode/command/superpowers-<name>.md - OpenCode project commands
  commands/superpowers/                  - canonical command sources + README
"""

from __future__ import annotations

import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / "vendor" / "upstream" / "obra__superpowers" / "skills"
SKILLS = ROOT / "skills" / "superpowers"
CANONICAL_COMMANDS = ROOT / "commands" / "superpowers"
CLAUDE_COMMANDS = ROOT / ".claude" / "commands"
OPENCODE_COMMANDS = ROOT / ".opencode" / "command"

FRONTMATTER_RE = re.compile(r"^---\r?\n([\s\S]*?)\r?\n---\r?\n?([\s\S]*)$")
VERSION = "7.0.2"
SHA = "22f0b463"


def parse_skill(path: Path) -> tuple[str, str]:
    """Return (description, name) from a SKILL.md."""
    content = path.read_text(encoding="utf-8")
    match = FRONTMATTER_RE.match(content)
    if not match:
        return (f"Load the skill from {path.name}.", path.parent.name)
    fm = match.group(1)
    desc, name = "", path.parent.name
    for line in fm.splitlines():
        if line.startswith("description:"):
            raw = line.split(":", 1)[1].strip()
            desc = raw.strip('"').strip("'")
            # Collapse multi-line quoted descriptions are already one line here.
        elif line.startswith("name:"):
            name = line.split(":", 1)[1].strip().strip('"').strip("'")
    return (desc or f"Load the {name} skill.", name)


def escape_md(value: str) -> str:
    return value.replace("\n", " ").replace('"', '\\"')


def command_md(name: str, desc: str) -> str:
    short = desc if len(desc) <= 150 else desc[:147] + "..."
    return (
        "---\n"
        f'description: "{escape_md(short)}"\n'
        "---\n\n"
        f"Load the **{name}** skill (project-local, from `obra/superpowers` v{VERSION}) "
        f"and follow it exactly for this request.\n\n"
        "The skill is available in the harness skill catalog. Use the skill tool to load it "
        f"by name (`{name}`), then apply its instructions.\n"
    )


def write_commands(names: list[tuple[str, str]]) -> None:
    for target in (CANONICAL_COMMANDS, CLAUDE_COMMANDS, OPENCODE_COMMANDS):
        if target.exists():
            shutil.rmtree(target)
        target.mkdir(parents=True)
        for name, desc in names:
            (target / f"superpowers-{name}.md").write_text(command_md(name, desc), encoding="utf-8")


def write_readme(entries: list[tuple[str, str]]) -> None:
    lines = [
        "# Superpowers slash commands (project-local)",
        "",
        f"Installed from `obra/superpowers` v{VERSION} (SHA `{SHA}`), vendored at",
        "`vendor/upstream/obra__superpowers/`.",
        "",
        "These commands load the corresponding project-local skill and follow it exactly.",
        "The skills themselves live in `skills/superpowers/`.",
        "",
        "## Commands",
        "",
        "| Slash command | Skill | Purpose |",
        "|---|---|---|",
    ]
    for name, desc in sorted(entries):
        short = desc if len(desc) <= 100 else desc[:97] + "..."
        lines.append(f"| `/superpowers-{name}` | `{name}` | {escape_md(short)} |")
    lines += [
        "",
        "## Reinstall / update",
        "",
        "```bash",
        "python3 scripts/install_superpowers_local.py",
        "```",
        "",
        "The command files are written to three locations so they are visible in",
        "Claude Code / DeepSeek Harness (`.claude/commands/`), OpenCode",
        "(`.opencode/command/`), and as canonical sources (`commands/superpowers/`).",
    ]
    (CANONICAL_COMMANDS / "README.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> int:
    if not SOURCE.is_dir():
        print(f"Source not found: {SOURCE}")
        return 1

    # Skills (full support files preserved)
    if SKILLS.exists():
        shutil.rmtree(SKILLS)
    shutil.copytree(SOURCE, SKILLS)
    skill_count = len(list(SKILLS.glob("*/SKILL.md")))
    print(f"Copied {skill_count} skills -> {SKILLS.relative_to(ROOT)}")

    # Commands
    entries: list[tuple[str, str]] = []
    for skill_md in sorted(SKILLS.glob("*/SKILL.md")):
        desc, name = parse_skill(skill_md)
        entries.append((name, desc))
    write_commands(entries)
    write_readme(entries)
    print(f"Generated {len(entries)} slash commands in 3 locations")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

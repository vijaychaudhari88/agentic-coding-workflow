import importlib.util
import json
import shutil
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[3]
INIT_SCRIPT = REPO_ROOT / "skills" / "allrounder-setup" / "scripts" / "init-project.py"


def _load_init():
    spec = importlib.util.spec_from_file_location("init_project", INIT_SCRIPT)
    mod = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(mod)
    return mod


class InitProjectTests(unittest.TestCase):
    def setUp(self) -> None:
        self.mod = _load_init()

    def test_fresh_init_creates_expected_files_and_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "package.json").write_text('{"name": "demo"}', encoding="utf-8")

            res1 = self.mod.init_project(proj, with_spec=True)
            self.assertEqual(res1["profile"], "web")
            for rel in (
                ".out-of-scope/",
                ".out-of-scope/README.md",
                "docs/adr/",
                "docs/adr/README.md",
                "GLOSSARY.md",
                "SCOPE.md",
                "CONTEXT_LEDGER.md",
                "SPEC.md",
                "AGENTS.md",
                ".gitignore",
                ".ignore",
                ".agentignore",
            ):
                self.assertIn(rel, res1["created"])
            self.assertTrue((proj / "AGENTS.md").is_file())
            self.assertLess(len((proj / "AGENTS.md").read_text(encoding="utf-8").splitlines()), 200)

            res2 = self.mod.init_project(proj, with_spec=True)
            self.assertEqual(res2["created"], [])
            self.assertEqual(res2["updated"], [])
            self.assertIn("AGENTS.md", res2["unchanged"])
            self.assertIn("CONTEXT_LEDGER.md", res2["unchanged"])
            self.assertIn("SPEC.md", res2["unchanged"])

    def test_updates_existing_agent_and_ignore_files_without_clobbering(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "AGENTS.md").write_text("# Custom Rules\n- Keep my existing rules.\n", encoding="utf-8")
            (proj / "CLAUDE.md").write_text("# Claude Specific\n- Preserve this too.\n", encoding="utf-8")
            (proj / ".gitignore").write_text("custom_build/\n", encoding="utf-8")

            res = self.mod.init_project(proj, profile="ai", target="claude", mode="copy")
            self.assertIn("AGENTS.md", res["updated"])
            self.assertIn("CLAUDE.md", res["updated"])
            self.assertIn(".gitignore", res["updated"])
            self.assertIn("evals/cases/", res["created"])

            agents_text = (proj / "AGENTS.md").read_text(encoding="utf-8")
            claude_text = (proj / "CLAUDE.md").read_text(encoding="utf-8")
            gitignore_text = (proj / ".gitignore").read_text(encoding="utf-8")

            self.assertIn("Keep my existing rules.", agents_text)
            self.assertIn(self.mod.MD_START, agents_text)
            self.assertIn("Preserve this too.", claude_text)
            self.assertIn(self.mod.MD_START, claude_text)
            self.assertIn("custom_build/", gitignore_text)
            self.assertIn(self.mod.HASH_START, gitignore_text)
            self.assertTrue((proj / ".claude" / "skills" / "allrounder-setup" / "SKILL.md").is_file())
            self.assertTrue((proj / ".claude" / "commands" / "allrounder-init.md").is_file())

    def test_dry_run_makes_no_writes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            res = self.mod.init_project(proj, dry_run=True)
            self.assertTrue(res["dry_run"])
            self.assertIn("AGENTS.md", res["created"])
            self.assertFalse((proj / "AGENTS.md").exists())
            self.assertFalse((proj / ".out-of-scope").exists())

    def test_interactive_prompts_and_auto_detect_harness(self) -> None:
        inst = self.mod._load_install_module()
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "pyproject.toml").write_text("[project]\nname='demo'\n", encoding="utf-8")
            (proj / ".claude").mkdir()
            self.assertEqual(inst.detect_harness(proj, env={}), "claude")
            self.assertEqual(inst.detect_harness(proj, env={"OPENCODE": "1"}), "opencode")

            answers = iter(["", "", "2", "2"])  # default backend, default SPEC=True, auto-detected harness symlink, dry-run
            chosen = self.mod.prompt_interactive_options(proj, input_fn=lambda _: next(answers))
            self.assertEqual(chosen["profile"], "backend")
            self.assertTrue(chosen["with_spec"])
            self.assertEqual(chosen["target"], "claude")
            self.assertEqual(chosen["mode"], "symlink")
            self.assertTrue(chosen["dry_run"])

    def test_init_scans_ecosystem_and_enforces_token_savers(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "app"
            fake_home = root / "home"
            proj.mkdir()
            fake_home.mkdir()

            # Fake project external skills (one token-saving, one QA)
            tok_skill = proj / ".claude" / "skills" / "graph-navigator" / "SKILL.md"
            qa_skill = proj / ".claude" / "skills" / "playwright-auditor" / "SKILL.md"
            tok_skill.parent.mkdir(parents=True)
            qa_skill.parent.mkdir(parents=True)
            tok_skill.write_text("---\nname: graph-navigator\ndescription: Query AST index to save tokens\n---\n", encoding="utf-8")
            qa_skill.write_text("---\nname: playwright-auditor\ndescription: Browser UI accessibility check\n---\n", encoding="utf-8")

            # Fake MCP config (token-saving MCP + browser MCP)
            (proj / ".mcp.json").write_text(
                '{"mcpServers":{"agy-fast_fast":{},"jcodemunch":{},"browser_mcp":{}}}',
                encoding="utf-8",
            )

            fake_bins = {
                "rtk": "/usr/bin/rtk",
                "graphify": "/usr/bin/graphify",
                "pytest": "/usr/bin/pytest",
                "plannotator": "/usr/bin/plannotator",
            }
            res = self.mod.init_project(
                proj,
                home=fake_home,
                which_fn=lambda name: fake_bins.get(name),
            )

            self.assertIn("ECOSYSTEM_TOOLS.md", res["created"])
            ts = res["ecosystem"]["strict_token_savers"]
            self.assertIn("rtk", ts["cli"])
            self.assertIn("graphify", ts["cli"])
            self.assertIn("agy-fast_fast", ts["mcp"])
            self.assertIn("jcodemunch", ts["mcp"])
            self.assertIn("graph-navigator", ts["skills"])

            eco_doc = (proj / "ECOSYSTEM_TOOLS.md").read_text(encoding="utf-8")
            self.assertIn("Strict Token-Saving Mandate", eco_doc)
            self.assertIn("playwright-auditor", eco_doc)
            self.assertIn("pytest", eco_doc)
            self.assertIn("plannotator", eco_doc)
            agents_doc = (proj / "AGENTS.md").read_text(encoding="utf-8")
            self.assertIn("ECOSYSTEM_TOOLS.md", agents_doc)
            self.assertIn("graphify, rtk", agents_doc)

    def test_with_hooks_wires_runtime_hooks_idempotently(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            settings = proj / ".claude" / "settings.json"
            settings.parent.mkdir(parents=True)
            settings.write_text('{"env":{"FOO":"bar"}}\n', encoding="utf-8")

            res1 = self.mod.init_project(proj, with_hooks=True)
            self.assertIn(".claude/settings.json", res1["updated"])
            self.assertIn(".gemini/settings.json", res1["created"])
            data = json.loads(settings.read_text(encoding="utf-8"))
            self.assertEqual(data["env"]["FOO"], "bar")
            self.assertIn("check_careful.py", json.dumps(data["hooks"]["PreToolUse"]))
            self.assertIn("check_freeze.py", json.dumps(data["hooks"]["PreToolUse"]))
            self.assertIn("session_start_map.py", json.dumps(data["hooks"]["SessionStart"]))
            gdata = json.loads((proj / ".gemini" / "settings.json").read_text(encoding="utf-8"))
            self.assertIn("check_careful.py", json.dumps(gdata["hooks"]["BeforeTool"]))

            res2 = self.mod.init_project(proj, with_hooks=True)
            self.assertIn(".claude/settings.json", res2["unchanged"])
            self.assertIn(".gemini/settings.json", res2["unchanged"])

    def test_standalone_installed_plugin_resolves_bundled_templates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            skills_dir = proj / ".agent" / "skills"
            shutil.copytree(REPO_ROOT / "skills" / "allrounder-setup", skills_dir / "allrounder-setup")
            shutil.copytree(
                REPO_ROOT / "skills" / "allrounder-workflow" / "templates",
                skills_dir / "allrounder-workflow" / "templates",
            )
            installed_init = skills_dir / "allrounder-setup" / "scripts" / "init-project.py"
            spec = importlib.util.spec_from_file_location("installed_init_project", installed_init)
            installed_mod = importlib.util.module_from_spec(spec)
            assert spec is not None and spec.loader is not None
            spec.loader.exec_module(installed_mod)

            installed_mod.init_project(proj, with_spec=True)
            ledger_text = (proj / "CONTEXT_LEDGER.md").read_text(encoding="utf-8")
            spec_text = (proj / "SPEC.md").read_text(encoding="utf-8")
            self.assertGreater(len(ledger_text), 100)
            self.assertGreater(len(spec_text), 100)
            self.assertIn("## 1. Problem & Success Outcome", spec_text)
            self.assertIn(".agent/skills/allrounder-workflow/bin/allrounder.py", (proj / "AGENTS.md").read_text(encoding="utf-8"))
            self.assertTrue((proj / "CLAUDE.md").is_file())
            self.assertIn("node_modules/", (proj / ".gitignore").read_text(encoding="utf-8"))
            self.assertIn("dist/", (proj / ".gitignore").read_text(encoding="utf-8"))

    def test_hooks_session_map_and_yaml_scalar_ecosystem(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            skill_dir = proj / ".agent" / "skills" / "browser-deep-research"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: browser-deep-research\ndescription: >-\n  Run keyless, token-bounded deep web research.\n---\n",
                encoding="utf-8",
            )
            self.mod.init_project(proj, with_hooks=True, home=proj)
            gdata = json.loads((proj / ".gemini" / "settings.json").read_text(encoding="utf-8"))
            g_dump = json.dumps(gdata["hooks"]["BeforeTool"])
            self.assertIn("run_command", g_dump)
            self.assertIn("edit_file", g_dump)
            self.assertIn("--root", g_dump)

            eco = (proj / "ECOSYSTEM_TOOLS.md").read_text(encoding="utf-8")
            self.assertIn("Run keyless, token-bounded deep web research.", eco)
            self.assertNotIn("STRICT TOKEN-SAVER: Invoke `browser-deep-research`", eco)

            sess_script = REPO_ROOT / "skills" / "allrounder-setup" / "scripts" / "hooks" / "session_start_map.py"
            sess_spec = importlib.util.spec_from_file_location("session_start_map", sess_script)
            sess_mod = importlib.util.module_from_spec(sess_spec)
            assert sess_spec is not None and sess_spec.loader is not None
            sess_spec.loader.exec_module(sess_mod)
            banner = sess_mod.build_session_map(proj)
            self.assertIn("- **Token-Saving CLI Tools:**", banner)


if __name__ == "__main__":
    unittest.main()

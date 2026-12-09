#!/usr/bin/env python3
"""Unit and CLI integration tests for the Allrounder Workflow CLI."""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BIN = ROOT / "bin" / "allrounder.py"
sys.path.insert(0, str(ROOT / "bin"))

import allrounder  # noqa: E402


class TestAllrounderClassify(unittest.TestCase):
    def test_routes_small_script_to_lane_0(self) -> None:
        res = allrounder.classify_task(
            "Write a small bash script to rotate logs",
            files=1,
            lines=40,
        )
        self.assertEqual(res["lane"], 0)
        self.assertFalse(res["spec_required"])
        self.assertEqual([p["id"] for p in res["profiles"]], ["script"])

    def test_routes_standard_single_surface_to_lane_1(self) -> None:
        res = allrounder.classify_task(
            "Add pagination controls to the product table in React",
            files=4,
            lines=180,
        )
        self.assertEqual(res["lane"], 1)
        self.assertFalse(res["spec_required"])
        self.assertEqual(res["profiles"][0]["id"], "web")

    def test_routes_cross_platform_app_to_lane_2(self) -> None:
        res = allrounder.classify_task(
            "Build shared OAuth authentication across Android, macOS, and backend API",
            multi_component=True,
        )
        self.assertEqual(res["lane"], 2)
        self.assertTrue(res["spec_required"])
        ids = {p["id"] for p in res["profiles"]}
        self.assertTrue({"android", "macos", "backend"}.issubset(ids))

    def test_routes_ai_eval_task_to_lane_3(self) -> None:
        res = allrounder.classify_task(
            "Optimize RAG retriever and build an MCP server eval harness",
        )
        self.assertEqual(res["lane"], 3)
        self.assertTrue(res["spec_required"])
        self.assertEqual(res["profiles"][0]["id"], "ai")

    def test_detect_repo_profiles_on_temp_android_and_desktop_repos(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "build.gradle.kts").write_text("", encoding="utf-8")
            (t / "package.json").write_text(json.dumps({"devDependencies": {"electron": "30.0.0"}}), encoding="utf-8")
            detected = allrounder.detect_repo_profiles(t)
            self.assertIn("android", detected)
            self.assertIn("desktop", detected)


class TestAllrounderScaffoldAndGate(unittest.TestCase):
    def test_scaffold_respects_lane_and_no_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)
            out1 = allrounder.run_scaffold(dest, lane=0, target="script")
            self.assertFalse((dest / "SPEC.md").exists())
            self.assertIn("AGENTS.md", out1["created"])
            self.assertIn("CONTEXT_LEDGER.md", out1["created"])

            (dest / "AGENTS.md").write_text("custom rules\n", encoding="utf-8")
            out2 = allrounder.run_scaffold(dest, lane=2, target="macos")
            self.assertIn("AGENTS.md", out2["skipped"])
            self.assertIn("SPEC.md", out2["created"])
            self.assertEqual((dest / "AGENTS.md").read_text(encoding="utf-8"), "custom rules\n")
            self.assertTrue((dest / "SPEC.md").exists())

            gate = allrounder.run_check_gate(dest, strict_ledger=True)
            self.assertTrue(gate["passed"], msg=str(gate))

    def test_check_gate_blocks_stubs_secrets_and_bad_skill_frontmatter(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            allrounder.run_scaffold(repo, lane=2, target="backend")
            bad_py = repo / "app.py"
            bad_py.write_text("# " + "TO" + "DO: finish parser\nx = 1\n", encoding="utf-8")
            bad_swift = repo / "ViewModel.swift"
            bad_swift.write_text("// " + "FIX" + "ME: wire keychain\n", encoding="utf-8")
            skill_dir = repo / "skills" / "demo-skill"
            skill_dir.mkdir(parents=True)
            (skill_dir / "SKILL.md").write_text(
                "---\nname: wrong-name\nallowed-tools: [read_file, edit_file]\n---\n",
                encoding="utf-8",
            )
            gate = allrounder.run_check_gate(repo, strict_ledger=True)
            self.assertFalse(gate["passed"])
            joined = "\n".join(gate["errors"])
            self.assertIn("app.py:1: forbidden stub", joined)
            self.assertIn("ViewModel.swift:1: forbidden stub", joined)
            self.assertIn("name 'wrong-name' != directory 'demo-skill'", joined)
            self.assertIn("allowed-tools must be a space-separated string", joined)

    def test_cli_invocation_json(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(BIN), "classify", "--task", "Build Windows WPF desktop installer", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["profiles"][0]["id"], "desktop")
        self.assertIn(payload["lane"], (0, 1, 2, 3))
        self.assertGreaterEqual(len(payload["active_phases"]), 4)

    def test_phases_command_reports_nine_inclusive_phases(self) -> None:
        proc = subprocess.run(
            [sys.executable, str(BIN), "phases", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["total_phases"], 9)
        self.assertEqual([p["id"] for p in payload["phases"]], list(range(1, 10)))
        lane0 = allrounder.classify_task("Small bash script", files=1, lines=20)
        lane2 = allrounder.classify_task("Cross-platform auth migration", multi_component=True)
        self.assertEqual(len(lane0["active_phases"]), 6)
        self.assertEqual(len(lane2["active_phases"]), 9)

    def test_verify_ledger_detects_stale_and_syncs_hashes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "app.py"
            src.write_text("def add(a, b):\n    return a + b\n", encoding="utf-8")
            ledger_dir = root / "verify"
            ledger_dir.mkdir()
            ledger = ledger_dir / "ledger.tsv"
            ledger.write_text("id\tfile\tsha256\tproperty\tstatus\np1\tapp.py\toutdated00000000\tinvariant\tstale\n", encoding="utf-8")

            stale_res = allrounder.run_verify_ledger(root)
            self.assertFalse(stale_res["passed"])
            self.assertEqual(stale_res["stale"], ["p1"])

            sync_res = allrounder.run_verify_ledger(root, sync=True)
            self.assertTrue(sync_res["passed"])
            self.assertEqual(sync_res["entries"][0]["status"], "verified")

            src.write_text("def add(a, b):\n    return a - b\n", encoding="utf-8")
            after_edit = allrounder.run_verify_ledger(root)
            self.assertFalse(after_edit["passed"])
            self.assertEqual(after_edit["stale"], ["p1"])

    def test_check_gate_catches_pack_and_manifest_drift(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            cmd_dir = root / "skills" / "allrounder-workflow" / "commands"
            cmd_dir.mkdir(parents=True)
            (cmd_dir / "README.md").write_text("# Commands\n", encoding="utf-8")
            (cmd_dir / "allrounder-demo.md").write_text("# Demo\n", encoding="utf-8")
            (root / "skills" / "release-manifest.json").write_text('{"files":{}}', encoding="utf-8")
            wf = root / "workflows" / "allrounder"
            wf.mkdir(parents=True)
            (wf / "upstream-sources.json").write_text(
                '{"sources":[{"id":99,"adopted":[{"local_files":["skills/missing.md"]}]}]}',
                encoding="utf-8",
            )
            skill_wf = root / "skills" / "allrounder-workflow"
            (skill_wf / "upstream-sources.json").write_text('{"sources":[]}', encoding="utf-8")
            gate = allrounder.run_check_gate(root)
            self.assertFalse(gate["passed"])
            joined = "\n".join(gate["errors"])
            self.assertIn("missing matching .toml", joined)
            self.assertIn("missing /allrounder-demo", joined)
            self.assertIn("missing entry for skills/allrounder-workflow/commands/allrounder-demo.md", joined)
            self.assertIn("missing local_file skills/missing.md", joined)
            self.assertIn("mirror drift: workflows/allrounder/upstream-sources.json != skills/allrounder-workflow/upstream-sources.json", joined)

    def test_greenfield_classify_and_declared_profile_detection(self) -> None:
        res = allrounder.classify_task("Build a Habit Tracker web app")
        self.assertEqual(res["lane"], 2)
        self.assertTrue(res["spec_required"])

        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "package.json").write_text('{"name":"demo","version":"1.0.0"}', encoding="utf-8")
            (proj / "AGENTS.md").write_text("- **Target Profile:** `web`\n", encoding="utf-8")
            profiles = allrounder.detect_repo_profiles(proj)
            self.assertIn("web", profiles)
            self.assertNotIn("backend", profiles)

    def test_prove_run_redaction_lane0_and_receipt_gates(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            proj = Path(tmp)
            (proj / "README.md").write_text("# Doc\n", encoding="utf-8")
            # Bare check-gate remains backward-compatible
            bare = allrounder.run_check_gate(proj)
            self.assertTrue(bare["passed"])

            # Lane 0 doc-only <= 2 files passes without receipt
            l0_ok = allrounder.run_check_gate(proj, lane=0)
            self.assertTrue(l0_ok["passed"])

            # Lane 1 without receipt fails with RECEIPT_MISSING
            l1_miss = allrounder.run_check_gate(proj, lane=1)
            self.assertFalse(l1_miss["passed"])
            self.assertIn("RECEIPT_MISSING", l1_miss["failure_codes"])

            # Proxy-only command fails RECEIPT_PROXY_ONLY
            allrounder.run_prove_run(proj, ["python3", "-c", "print('14 passed')"], lane=1)
            l1_proxy = allrounder.run_check_gate(proj, lane=1)
            self.assertFalse(l1_proxy["passed"])
            self.assertIn("RECEIPT_PROXY_ONLY", l1_proxy["failure_codes"])

            # Failing real command -> RECEIPT_NONZERO_EXIT, then passing re-run replaces it
            (proj / "test_ok.py").write_text("assert True\n", encoding="utf-8")
            bad = allrounder.run_prove_run(proj, ["python3", "-m", "unittest", "nonexistent_mod"], lane=1)
            self.assertNotEqual(bad["exit_code"], 0)
            l1_bad = allrounder.run_check_gate(proj, lane=1)
            self.assertIn("RECEIPT_NONZERO_EXIT", l1_bad["failure_codes"])

            # Redaction + passing re-run
            good = allrounder.run_prove_run(proj, ["python3", "-m", "py_compile", "test_ok.py"], lane=1)
            self.assertEqual(good["exit_code"], 0)
            # Clear prior failed check by running same command or fresh fingerprint
            (proj / "test_ok.py").write_text("assert True\n# v2\n", encoding="utf-8")
            good2 = allrounder.run_prove_run(proj, ["python3", "test_ok.py"], lane=1)
            self.assertEqual(good2["exit_code"], 0)
            l1_ok = allrounder.run_check_gate(proj, lane=1)
            self.assertTrue(l1_ok["passed"], l1_ok["errors"])

            # Dirty edit invalidates receipt -> RECEIPT_STALE
            (proj / "test_ok.py").write_text("assert True\n# v3\n", encoding="utf-8")
            l1_stale = allrounder.run_check_gate(proj, lane=1)
            self.assertFalse(l1_stale["passed"])
            self.assertIn("RECEIPT_STALE", l1_stale["failure_codes"])

            # Redaction helper scrubs secrets
            red = allrounder._redact_text("Authorization: Bearer secret_token_12345\nAPI_KEY=supersecret\n")
            self.assertNotIn("secret_token_12345", red)
            self.assertNotIn("supersecret", red)


if __name__ == "__main__":
    unittest.main()

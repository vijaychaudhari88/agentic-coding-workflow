#!/usr/bin/env python3
"""Unit tests for the zero-clone two-plane Allrounder update system (Plane A + B)."""

from __future__ import annotations

import datetime as dt
import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BIN_DIR = ROOT / "workflows" / "allrounder" / "bin"
INSTALLER_PATH = ROOT / "skills" / "allrounder-setup" / "scripts" / "install-allrounder.py"

if str(BIN_DIR) not in sys.path:
    sys.path.insert(0, str(BIN_DIR))

import upstream_watch  # noqa: E402

_SPEC = importlib.util.spec_from_file_location("install_allrounder", INSTALLER_PATH)
assert _SPEC is not None and _SPEC.loader is not None
install_allrounder = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(install_allrounder)


class TestUpstreamWatchPlaneA(unittest.TestCase):
    def _sample_registry(self, root: Path) -> Path:
        reg = {
            "schema_version": "1.0.0",
            "cadence_days": 30,
            "sources": [
                {
                    "id": 1,
                    "name": "unslop",
                    "repo": "heydamir/unslop",
                    "url": "https://github.com/heydamir/unslop",
                    "tier": "tier-1-skills",
                    "last_seen_sha": "aaaa1111",
                    "last_checked": "2026-10-01",
                    "etag": "",
                    "adopted": [
                        {
                            "mechanism": "9-pass UI redline + RTL",
                            "target_phases": ["P6", "P7"],
                            "upstream_paths": ["SKILL.md", "references/**"],
                            "local_files": ["skills/allrounder-p7-review/references/ui-redline-passes.md"],
                        }
                    ],
                },
                {
                    "id": 2,
                    "name": "langchain",
                    "repo": "langchain-ai/langchain",
                    "url": "https://github.com/langchain-ai/langchain",
                    "tier": "tier-2-tooling",
                    "last_seen_sha": "bbbb2222",
                    "last_checked": "2026-10-01",
                    "etag": "",
                    "adopted": [
                        {
                            "mechanism": "Middleware guardrails",
                            "target_phases": ["P8"],
                            "upstream_paths": ["libs/langchain/langchain/agents/middleware/**"],
                            "local_files": ["skills/allrounder-p8-security/SKILL.md"],
                        }
                    ],
                },
            ],
        }
        wf = root / "workflows" / "allrounder"
        wf.mkdir(parents=True, exist_ok=True)
        path = wf / "upstream-sources.json"
        path.write_text(json.dumps(reg, indent=2), encoding="utf-8")
        return path

    def test_filters_unrelated_churn_and_flags_adopted_changes_only(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reg_path = self._sample_registry(root)

            def fake_probe(src: dict) -> dict[str, str]:
                return {"sha": "new_" + src["last_seen_sha"], "etag": '"e1"', "status": "ok"}

            def fake_compare(src: dict, _old: str, _new: str) -> dict:
                if src["name"] == "unslop":
                    return {
                        "status": "ok",
                        "files": ["references/rtl.md", "README.md"],
                        "commits": ["Improve RTL icon mirroring rule"],
                    }
                return {
                    "status": "ok",
                    "files": ["libs/community/vectorstores/chroma.py", ".github/workflows/ci.yml"],
                    "commits": ["chore: bump chroma integration"],
                }

            report = upstream_watch.run_upstream_check(
                root,
                today=dt.date(2026, 12, 8),
                sync_seen=True,
                probe_fn=fake_probe,
                compare_fn=fake_compare,
            )

            self.assertEqual(report["summary"]["worthwhile"], 1)
            self.assertEqual(report["summary"]["skipped_unrelated"], 1)

            by_repo = {r["repo"]: r for r in report["results"]}
            self.assertEqual(by_repo["heydamir/unslop"]["verdict"], "UPDATE_WORTHWHILE")
            self.assertEqual(
                by_repo["heydamir/unslop"]["adopted_hits"][0]["local_files"],
                ["skills/allrounder-p7-review/references/ui-redline-passes.md"],
            )
            self.assertEqual(by_repo["langchain-ai/langchain"]["verdict"], "SKIP_UNRELATED")

            digest = (root / "workflows" / "allrounder" / "UPSTREAM_DIGEST.md").read_text(encoding="utf-8")
            self.assertIn("heydamir/unslop", digest)
            self.assertIn("references/rtl.md", digest)

            updated_reg = json.loads(reg_path.read_text(encoding="utf-8"))
            self.assertEqual(updated_reg["sources"][0]["last_seen_sha"], "new_aaaa1111")

            cooldown_report = upstream_watch.run_upstream_check(
                root,
                today=dt.date(2026, 12, 10),
                probe_fn=fake_probe,
                compare_fn=fake_compare,
            )
            self.assertEqual(cooldown_report["summary"]["cooldown"], 2)


class TestSelfUpdatePlaneB(unittest.TestCase):
    def test_delta_update_only_downloads_changed_files_and_verifies_sha(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "project"
            remote_root = root / "remote"

            skill_a = remote_root / "skills" / "allrounder-p1-substrate" / "SKILL.md"
            skill_b = remote_root / "skills" / "token-economy" / "SKILL.md"
            cmd_a = remote_root / "skills" / "allrounder-workflow" / "commands" / "allrounder-update.md"
            for p, txt in [
                (skill_a, b"v2 substrate\n"),
                (skill_b, b"unchanged token economy\n"),
                (cmd_a, b"v2 update command\n"),
            ]:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(txt)

            manifest = {
                "schema_version": "1.0.0",
                "version": "2.1.0",
                "raw_base_url": "https://example.invalid/raw",
                "files": {
                    "skills/allrounder-p1-substrate/SKILL.md": {
                        "sha256": install_allrounder._sha256_bytes(b"v2 substrate\n"),
                        "size": 13,
                    },
                    "skills/token-economy/SKILL.md": {
                        "sha256": install_allrounder._sha256_bytes(b"unchanged token economy\n"),
                        "size": 24,
                    },
                    "skills/allrounder-workflow/commands/allrounder-update.md": {
                        "sha256": install_allrounder._sha256_bytes(b"v2 update command\n"),
                        "size": 18,
                    },
                },
            }
            manifest_bytes = json.dumps(manifest).encode("utf-8")

            local_unchanged = proj / ".claude" / "skills" / "token-economy" / "SKILL.md"
            local_old = proj / ".claude" / "skills" / "allrounder-p1-substrate" / "SKILL.md"
            local_unchanged.parent.mkdir(parents=True, exist_ok=True)
            local_old.parent.mkdir(parents=True, exist_ok=True)
            local_unchanged.write_bytes(b"unchanged token economy\n")
            local_old.write_bytes(b"v1 substrate\n")

            fetched_urls: list[str] = []

            def fake_fetch(url: str) -> bytes:
                fetched_urls.append(url)
                if url == "https://example.invalid/manifest.json":
                    return manifest_bytes
                rel = url.removeprefix("https://example.invalid/raw/")
                return (remote_root / rel).read_bytes()

            res = install_allrounder.run_self_update(
                targets=["claude"],
                scope="project",
                project_dir=proj,
                manifest_url="https://example.invalid/manifest.json",
                fetch_fn=fake_fetch,
            )

            self.assertEqual(res["targets"][0]["unchanged"], 1)
            self.assertEqual(len(res["targets"][0]["updated"]), 2)
            self.assertNotIn("https://example.invalid/raw/skills/token-economy/SKILL.md", fetched_urls)
            self.assertEqual(local_old.read_bytes(), b"v2 substrate\n")
            self.assertEqual((proj / ".claude" / "commands" / "allrounder-update.md").read_bytes(), b"v2 update command\n")
            self.assertEqual((proj / ".claude" / "skills" / ".allrounder-version").read_text(encoding="utf-8").strip(), "2.1.0")

            # SHA-256 mismatch aborts before corrupting file on disk
            local_old.write_bytes(b"v1 substrate\n")

            def bad_fetch(url: str) -> bytes:
                if url == "https://example.invalid/manifest.json":
                    return manifest_bytes
                return b"tampered bytes!"

            with self.assertRaises(ValueError):
                install_allrounder.run_self_update(
                    targets=["claude"],
                    scope="project",
                    project_dir=proj,
                    manifest_url="https://example.invalid/manifest.json",
                    fetch_fn=bad_fetch,
                )
            self.assertEqual(local_old.read_bytes(), b"v1 substrate\n")

    def test_prune_removes_orphaned_commands_and_maps_standalone_bin_and_new_targets(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "project"
            remote_root = root / "remote"
            for tgt in ("devin", "hermes", "kimi"):
                skills_d, cmds_d, ext = install_allrounder.target_paths(tgt, "project", proj)
                self.assertEqual(ext, ".md")
                self.assertIn(tgt, str(skills_d))
                self.assertIn(tgt, str(cmds_d))

            stale_cmd = proj / ".claude" / "commands" / "allrounder-obsolete.md"
            stale_cmd.parent.mkdir(parents=True, exist_ok=True)
            stale_cmd.write_text("old cmd\n", encoding="utf-8")

            bin_src = remote_root / "workflows" / "allrounder" / "bin" / "allrounder.py"
            bin_src.parent.mkdir(parents=True, exist_ok=True)
            bin_src.write_bytes(b"# standalone cli\n")
            tpl_src = remote_root / "workflows" / "allrounder" / "templates" / "SPEC.template.md"
            tpl_src.parent.mkdir(parents=True, exist_ok=True)
            tpl_src.write_bytes(b"# Spec Template\n")
            manifest = install_allrounder.build_release_manifest(repo_root=remote_root, output_path=remote_root / "manifest.json")
            manifest["raw_base_url"] = "https://example.invalid/raw"
            manifest_bytes = json.dumps(manifest).encode("utf-8")

            res = install_allrounder.run_self_update(
                targets=["claude"],
                scope="project",
                project_dir=proj,
                manifest_url="https://example.invalid/manifest.json",
                prune=True,
                fetch_fn=lambda url: manifest_bytes
                if url.endswith("manifest.json")
                else (remote_root / url.removeprefix("https://example.invalid/raw/")).read_bytes(),
            )
            self.assertFalse(stale_cmd.exists())
            self.assertTrue(any(p.endswith("allrounder-obsolete.md") for p in res["targets"][0]["pruned"]))
            self.assertTrue((proj / ".claude" / "skills" / "allrounder-workflow" / "bin" / "allrounder.py").is_file())
            self.assertTrue((proj / ".claude" / "skills" / "allrounder-workflow" / "templates" / "SPEC.template.md").is_file())

    def test_default_manifest_url_targets_plugins_repo_and_deduplicates(self) -> None:
        self.assertIn("vijaychaudhari88/allrounder-workflow-plugins", install_allrounder.DEFAULT_MANIFEST_URL)
        manifest = install_allrounder.build_release_manifest(repo_root=ROOT, output_path=Path(tempfile.gettempdir()) / "allrounder-test-manifest.json")
        self.assertIn("skills/allrounder-workflow/bin/allrounder.py", manifest["files"])
        self.assertNotIn("workflows/allrounder/bin/allrounder.py", manifest["files"])
        (Path(tempfile.gettempdir()) / "allrounder-test-manifest.json").unlink(missing_ok=True)

    def test_symlink_update_supports_pull_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            proj = root / "project"
            checkout = root / "checkout"
            wf_dir = checkout / "skills" / "allrounder-workflow"
            wf_dir.mkdir(parents=True)
            link_dest = proj / ".claude" / "skills" / "allrounder-workflow"
            link_dest.parent.mkdir(parents=True)
            link_dest.symlink_to(wf_dir, target_is_directory=True)

            manifest_bytes = json.dumps({"version": "2.0.0", "raw_base_url": "", "files": {}}).encode("utf-8")
            pulled_dirs: list[Path] = []
            res = install_allrounder.run_self_update(
                targets=["claude"],
                scope="project",
                project_dir=proj,
                manifest_url="https://example.invalid/manifest.json",
                pull=True,
                fetch_fn=lambda _: manifest_bytes,
                pull_fn=lambda p: (pulled_dirs.append(p) or "Already up to date."),
            )
            self.assertEqual(res["targets"][0]["mode"], "symlink+pull")
            self.assertEqual(pulled_dirs, [checkout.resolve()])


if __name__ == "__main__":
    unittest.main()

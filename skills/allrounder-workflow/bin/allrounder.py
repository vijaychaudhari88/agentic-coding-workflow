#!/usr/bin/env python3
"""Universal Allrounder AI Agentic Coding Workflow CLI.

Provides deterministic task triage (Lanes 0-3 + Target Profiles), host/workspace
readiness diagnostics (`doctor`), safe starter scaffolding (`scaffold`), and
pre-completion quality/floor gates (`check-gate`).
"""

from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import tomllib
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

try:
    import fcntl
except ImportError:  # Windows desktop hosts have no fcntl
    fcntl = None  # type: ignore[assignment]

WORKFLOW_ROOT = Path(__file__).resolve().parent.parent
TEMPLATES_DIR = WORKFLOW_ROOT / "templates"
BIN_DIR = Path(__file__).resolve().parent
if str(BIN_DIR) not in sys.path:
    sys.path.insert(0, str(BIN_DIR))
import upstream_watch

SKIP_DIRS = {
    ".git",
    "node_modules",
    "temp_repos",
    "graphify-out",
    "graphify-results",
    "__pycache__",
    ".venv",
    "dist",
    "build",
    ".pnpm-store",
}

SYNTAX_EXTS = {".py", ".sh"}
CODE_EXTS = {
    ".py",
    ".sh",
    ".ps1",
    ".js",
    ".ts",
    ".tsx",
    ".jsx",
    ".mjs",
    ".cjs",
    ".go",
    ".rs",
    ".kt",
    ".kts",
    ".swift",
    ".java",
    ".cs",
    ".c",
    ".cpp",
    ".h",
    ".hpp",
}
SCAN_EXTS = CODE_EXTS | {".md", ".json", ".yaml", ".yml", ".toml", ".gradle"}

LEDGER_SECTIONS = (
    "Modified Files",
    "Active Modules",
    "Active Errors",
    "Architectural Invariants",
    "Pending Tasks",
    "Operational Constraints",
)

STUB_REGEX = re.compile(
    r"(?:"
    + r"#\s*(?:TO" + r"DO|FIX" + r"ME|X" + r"XX|HA" + r"CK)\b"
    + r"|//\s*(?:TO" + r"DO|FIX" + r"ME|X" + r"XX|HA" + r"CK)\b"
    + r"|/\*\s*(?:existing code remains|rest of code|\.\.\.)\s*\*/"
    + r"|\bNotImplemented" + r"Error\b"
    + r")",
    re.IGNORECASE,
)

SECRET_REGEX = re.compile(
    r"(?:"
    + r"sk-ant-[A-Za-z0-9_-]{16,}"
    + r"|sk-proj-[A-Za-z0-9_-]{16,}"
    + r"|ghp_[A-Za-z0-9]{20,}"
    + r"|github_pat_[A-Za-z0-9_]{20,}"
    + r"|AKIA[0-9A-Z]{16}"
    + r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    + r")"
)

PROFILES: dict[str, dict[str, Any]] = {
    "web": {
        "label": "Web / SaaS / PWA / Browser Extension",
        "build_gate": "typecheck + unit tests + bundle build",
        "oracle": "Playwright A11y tree or browser_mcp DOM/A11y + browser_eval_js bounds/contrast + console/network telemetry + permanent .spec/.test suites",
        "sandbox": "--isolated browser profile + --allowed-origins + loopback Host/Origin check + hidden-DOM sanitization",
        "keywords": ("web", "react", "next", "nextjs", "vue", "svelte", "html", "css", "dom", "pwa", "saas", "browser", "frontend", "playwright"),
    },
    "android": {
        "label": "Android Native / Cross-Platform Mobile",
        "build_gate": "./gradlew lintDebug testDebugUnitTest assembleDebug (or Flutter/RN checks)",
        "oracle": "Single-owner adb / mobile-mcp / adb-mcp UI tree + instrumentation tests + manifest diff audit",
        "sandbox": "Explicit ANDROID_SERIAL + single uiautomator lock + manifest permission/signing review",
        "keywords": ("android", "kotlin", "jetpack compose", "gradle", "apk", "aab", "adb", "emulator", "flutter", "react native"),
    },
    "macos": {
        "label": "macOS & Apple Native Apps",
        "build_gate": "swift build && swift test / xcodebuild test",
        "oracle": "MobileBuildMCP (macOS local) or remote macOS CI/cloud runner + XCTest + entitlements audit",
        "sandbox": "Verified App Sandbox/entitlements + remote Tailscale/SSH auth fail-closed on cross-OS builds",
        "keywords": ("mac", "macos", "swift", "swiftui", "appkit", "xcode", "xcodebuild", "ios", "ipados", "xcuitest", "simulator"),
    },
    "desktop": {
        "label": "PC Desktop Apps (Windows & Linux)",
        "build_gate": "Strict compiler/typecheck + headless domain & IPC contract suite",
        "oracle": "Electron/Tauri WebView via Playwright; pure Win32/WPF/Qt/GTK via headless state tests + VM/display smoke run",
        "sandbox": "Loopback 127.0.0.1 Origin guard + Electron window-url-policy + no host-user profile mount",
        "keywords": ("pc app", "desktop", "electron", "tauri", "wpf", "winui", "win32", "qt", "gtk", "windows", "linux app", "tkinter"),
    },
    "backend": {
        "label": "Backend Services, APIs, CLI Software & Libraries",
        "build_gate": "Strict compiler/typecheck + unit suite + schema compatibility check",
        "oracle": "Ephemeral DB/container integration + contract/property tests + held-out suite + targeted mutation check",
        "sandbox": "STRIPPED_LIVE_SECRET_ENVS + container read-only rootfs + SBOM/EPSS reachability + canary rollout",
        "keywords": ("backend", "api", "rest", "graphql", "grpc", "microservice", "server", "database", "postgres", "sqlite", "rust", "golang", "library", "sdk", "software"),
    },
    "script": {
        "label": "Standalone Scripts, CLI Utilities & DevOps/CI",
        "build_gate": "bash -n / shellcheck / python ast.parse / node --check + secret scan",
        "oracle": "--dry-run + isolated $TMPDIR fixture test covering exit codes, quoting, and idempotency",
        "sandbox": "Destructive-command PreToolUse guard (rm -rf, DROP, force-push, base64/IFS) + CI egress allowlist",
        "keywords": ("script", "bash", "shell", "zsh", "cli", "cron", "github action", "dockerfile", "terraform", "ci", "devops", "automation", "powershell"),
    },
    "ai": {
        "label": "AI, Agents, LLM, RAG, MCP, Evals & Data/ML",
        "build_gate": "AAIF SKILL.md lint / tool schema check + prefix-cache stability audit + egress firewall",
        "oracle": "Pinned >=20-case offline private eval + blind judge + transcript-vs-claim audit + cost per durable outcome",
        "sandbox": "--network=none or allowlisted egress + untrusted delimiters + per-thread model pinning (no per-turn switching)",
        "keywords": ("ai", "agent", "agentic", "llm", "rag", "mcp", "prompt", "eval", "skill", "fine-tune", "lora", "embedding", "omniroute", "langchain", "ml"),
    },
    "game": {
        "label": "Games, Simulation & Interactive Engines",
        "build_gate": "Headless engine import (Godot/Unity/Unreal) or WebGL build + binary asset edit freeze",
        "oracle": "Headless physics/FSM/input-response driver + NaN/FPS/error telemetry",
        "sandbox": "Deny raw text edits on binary scene/asset files (*.uasset, *.umap) + worktree isolation",
        "keywords": ("game", "godot", "unity", "unreal", "webgl", "canvas", "shader", "physics"),
    },
    "custom": {
        "label": "Custom / Hybrid Domain (Extension Profile)",
        "build_gate": "Compiler/linter/syntax verification appropriate to host language",
        "oracle": "Isolated fixture integration + real target smoke test before completion claim",
        "sandbox": "Least privilege, $TMPDIR scratch isolation, and egress deny by default",
        "keywords": (),
    },
}

PHASES: list[dict[str, Any]] = [
    {"id": 1, "name": "Substrate Readiness & Governance", "lanes": [0, 1, 2, 3], "gate": "allrounder.py doctor passes; static AGENTS.md <200L; vetted skills; non-interactive env"},
    {"id": 2, "name": "Intake, Triage & Knowledge Discovery", "lanes": [0, 1, 2, 3], "gate": "Lane 0-3 + Target Profile locked; .out-of-scope & AST/repo reuse map checked"},
    {"id": 3, "name": "Alignment, Adaptive Spec & Output Contracts", "lanes": [2, 3], "gate": "1-page SPEC.md (EARS/GWT + Non-Goals) approved or >=20-case AI baseline eval pinned"},
    {"id": 4, "name": "Architecture Decomposition, DAG & Worktree Isolation", "lanes": [2, 3], "gate": "Acyclic DAG / design.md ready; disjoint write globs; git worktrees created; /clear issued"},
    {"id": 5, "name": "Test-First Execution & Managed Harness Loop", "lanes": [0, 1, 2, 3], "gate": "Failing test/repro passed cleanly; Two-Strike Reset & ContinueGate respected"},
    {"id": 6, "name": "Multi-Layer Target Verification & AI Evals", "lanes": [0, 1, 2, 3], "gate": "Profile A-H runtime oracle + held-out/mutation/blind-judge metrics green"},
    {"id": 7, "name": "Independent Fresh-Context Review & Bounded Fix Loop", "lanes": [1, 2, 3], "gate": "Fresh Goldfish / cross-family pass (Spec vs Standards unmerged); Spec Delta updated (<=5x)"},
    {"id": 8, "name": "Security, Privacy, Egress Firewall & AI-BOM", "lanes": [0, 1, 2, 3], "gate": "check-gate + secret/floor/injection/egress + supply-chain cooldown checks pass"},
    {"id": 9, "name": "Release, Telemetry, SRE Replay & Compound Learning", "lanes": [0, 1, 2, 3], "gate": "HEAD-bound ship receipt verified + OTEL/eval telemetry + /retro converted to lints/hooks"},
]

LANES: dict[int, dict[str, Any]] = {
    0: {
        "name": "Lane 0 · Direct / Script Track",
        "spec_required": False,
        "worktree_mode": "Current branch or isolated $TMPDIR fixture",
        "verification_layers": ["L1 Floor & Syntax", "L4 Minimal Assertion / Dry-Run"],
        "review_mode": "Self diff check + deterministic gate",
    },
    1: {
        "name": "Lane 1 · Standard Engineering Track",
        "spec_required": False,
        "worktree_mode": "Feature branch or single git worktree",
        "verification_layers": ["L1 Floor & Syntax", "L2 Unit/Integration", "L4 Target Oracle", "L5 Diff Audit"],
        "review_mode": "Clean diff review + test-first confirmation",
    },
    2: {
        "name": "Lane 2 · Spec-Anchored Architecture Track",
        "spec_required": True,
        "worktree_mode": "Approved Plan -> /clear -> parallel per-task git worktrees",
        "verification_layers": [
            "L1 Floor & Syntax",
            "L2 Held-Out + Integration",
            "L3 Targeted Mutation",
            "L4 Target Oracle",
            "L5 Trajectory & Receipt",
        ],
        "review_mode": "Fresh-context Goldfish / Cross-family review + Spec Delta reconciliation (max 5 fix rounds)",
    },
    3: {
        "name": "Lane 3 · AI / Agentic / R&D & Eval Track",
        "spec_required": True,
        "worktree_mode": "Isolated git worktree + network-egress allowlist",
        "verification_layers": [
            "L1 Schema/SKILL/Cache Audit",
            "L2 Pinned >=20-Case Private Eval",
            "L4 Blind Multi-Arm Judge / Replay-Shadow",
            "L5 Transcript & Cost-Per-Outcome Audit",
        ],
        "review_mode": "Cross-vendor / transcript-verified review + Replay -> Shadow -> Gated SRE rollout",
    },
}


def detect_repo_profiles(root: Path) -> list[str]:
    """Infer target profiles from repository files on disk without walking ignored dirs."""
    if not root.exists() or not root.is_dir():
        return []
    found: list[str] = []

    def add(name: str) -> None:
        if name not in found:
            found.append(name)

    try:
        top_names = {p.name for p in root.iterdir()}
    except OSError:
        return []

    if {"AndroidManifest.xml", "build.gradle", "build.gradle.kts", "settings.gradle", "settings.gradle.kts"} & top_names:
        add("android")
    if any((root / sub).exists() for sub in ("app/build.gradle", "app/build.gradle.kts", "android/build.gradle")):
        add("android")
    if "Package.swift" in top_names or any(name.endswith((".xcodeproj", ".xcworkspace")) for name in top_names):
        add("macos")
    if {"Cargo.toml", "go.mod", "pyproject.toml", "requirements.txt", "setup.py"} & top_names:
        add("backend")
    for doc_name in ("AGENTS.md", "SPEC.md", "CONTEXT_LEDGER.md"):
        doc_path = root / doc_name
        if doc_path.is_file():
            try:
                doc_text = doc_path.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            m = re.search(r"Target Profile(?:\(s\))?:\*?\*?\s*`?([a-z0-9_, -]+)`?", doc_text, re.IGNORECASE)
            if m:
                for token in re.split(r"[\s,]+", m.group(1).strip().lower()):
                    if token in PROFILES:
                        add(token)
    if "package.json" in top_names:
        try:
            pkg = json.loads((root / "package.json").read_text(encoding="utf-8", errors="replace"))
            deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}
            if {"electron", "@tauri-apps/api", "@tauri-apps/cli"} & set(deps):
                add("desktop")
            elif {"next", "react", "vue", "vite", "svelte", "@playwright/test"} & set(deps):
                add("web")
            elif not found:
                add("backend")
        except (OSError, json.JSONDecodeError):
            add("web")
    if {"SKILL.md", "skills", "prompts", "evals"} & top_names or any(name.endswith(".mcp.json") for name in top_names):
        add("ai")
    if {"scripts", ".githooks", "Makefile"} & top_names or any(name.endswith(".sh") for name in top_names):
        add("script")
    return found


def classify_task(
    task: str,
    explicit_targets: list[str] | None = None,
    root: Path | None = None,
    files: int | None = None,
    lines: int | None = None,
    multi_component: bool = False,
    high_risk: bool = False,
    ambiguous: bool = False,
    ai_task: bool = False,
) -> dict[str, Any]:
    """Route a task into Lane 0-3 and resolve one or more Target Profiles."""
    lowered = task.lower()
    resolved_targets: list[str] = []

    if explicit_targets:
        for item in explicit_targets:
            key = item.strip().lower()
            if key and key not in resolved_targets:
                resolved_targets.append(key if key in PROFILES else "custom")
    else:
        normalized = re.sub(r"\bmcp servers?\b", "mcp", lowered)
        scores: list[tuple[int, int, str]] = []
        for idx, (key, meta) in enumerate(PROFILES.items()):
            hits = sum(1 for kw in meta["keywords"] if re.search(rf"\b{re.escape(kw)}\b", normalized))
            if hits > 0:
                scores.append((-hits, idx, key))
        scores.sort()
        resolved_targets = [key for _, _, key in scores]
        if not resolved_targets and root is not None:
            resolved_targets.extend(detect_repo_profiles(root))
        if not resolved_targets:
            resolved_targets.append("custom")

    ai_signal = ai_task or (
        "ai" in resolved_targets
        and any(w in lowered for w in ("rag", "eval", "prompt", "agent", "llm", "mcp", "model", "router", "skill"))
    )
    complex_keywords = any(
        w in lowered
        for w in (
            "cross-platform",
            "migration",
            "architecture",
            "auth",
            "payment",
            "multi-component",
            "greenfield",
            "pipeline",
            "redesign",
            "web app",
            "mobile app",
            "desktop app",
            "tracker",
        )
    )
    script_or_fix = ("script" in resolved_targets and len(resolved_targets) == 1) or any(
        w in lowered for w in ("typo", "one-line", "1-file", "small fix", "hotfix", "bash script", "utility script")
    )

    if ai_signal:
        lane = 3
        reason = "AI/LLM/agent/RAG/MCP/eval workload requires pinned offline eval and cache/sandbox discipline"
    elif multi_component or high_risk or ambiguous or complex_keywords or len(resolved_targets) > 1 or (files is not None and files >= 5) or (lines is not None and lines > 250):
        lane = 2
        reason = "Cross-component, multi-surface, high-risk, ambiguous, or >250-line scope justifies 1-page Spec-Anchored control"
    elif (files is not None and files < 3 and (lines is None or lines <= 100)) or (script_or_fix and not multi_component and not high_risk):
        lane = 0
        reason = "Localized fix or standalone script (<=100 lines / <3 files) avoids spec ceremony"
    else:
        lane = 1
        reason = "Focused engineering change suited for red-green tests, target oracle, and clean review without full SDD"

    lane_meta = LANES[lane]
    active_phases = [
        {"id": ph["id"], "name": ph["name"], "gate": ph["gate"]}
        for ph in PHASES
        if lane in ph["lanes"]
    ]
    profiles_out = [{**{"id": pid}, **{k: v for k, v in PROFILES[pid].items() if k != "keywords"}} for pid in resolved_targets]
    return {
        "task": task,
        "lane": lane,
        "lane_name": lane_meta["name"],
        "reason": reason,
        "spec_required": lane_meta["spec_required"],
        "worktree_mode": lane_meta["worktree_mode"],
        "active_phases": active_phases,
        "verification_layers": lane_meta["verification_layers"],
        "review_mode": lane_meta["review_mode"],
        "profiles": profiles_out,
    }


def check_command(name: str) -> str | None:
    """Return executable path if available on PATH."""
    return shutil.which(name)


def run_doctor(root: Path) -> dict[str, Any]:
    """Audit workspace hygiene files, git worktree state, and host toolchains."""
    root = root.resolve()
    hygiene: dict[str, Any] = {}

    agents = root / "AGENTS.md"
    if agents.exists():
        agent_lines = len(agents.read_text(encoding="utf-8", errors="replace").splitlines())
        hygiene["AGENTS.md"] = {"status": "PASS" if agent_lines < 200 else "FAIL", "lines": agent_lines}
    else:
        hygiene["AGENTS.md"] = {"status": "MISSING", "lines": 0}

    claude = root / "CLAUDE.md"
    hygiene["CLAUDE.md"] = {
        "status": "PASS" if claude.exists() else "MISSING",
        "is_symlink": claude.is_symlink(),
    }

    ledger = root / "CONTEXT_LEDGER.md"
    if ledger.exists():
        text = ledger.read_text(encoding="utf-8", errors="replace")
        missing_secs = [s for s in LEDGER_SECTIONS if s not in text]
        hygiene["CONTEXT_LEDGER.md"] = {
            "status": "PASS" if not missing_secs else "WARN",
            "missing_sections": missing_secs,
        }
    else:
        hygiene["CONTEXT_LEDGER.md"] = {"status": "MISSING", "missing_sections": list(LEDGER_SECTIONS)}

    for ign in (".gitignore", ".ignore", ".agentignore"):
        hygiene[ign] = {"status": "PASS" if (root / ign).exists() else "MISSING"}

    git_info: dict[str, Any] = {"is_repo": False, "is_worktree": False, "branch": None}
    if shutil.which("git") and (
        (root / ".git").exists() or subprocess.run(["git", "rev-parse", "--git-dir"], cwd=root, capture_output=True).returncode == 0
    ):
        git_info["is_repo"] = True
        br = subprocess.run(["git", "rev-parse", "--abbrev-ref", "HEAD"], cwd=root, capture_output=True, text=True)
        gd = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=root, capture_output=True, text=True)
        gc = subprocess.run(["git", "rev-parse", "--git-common-dir"], cwd=root, capture_output=True, text=True)
        git_info["branch"] = br.stdout.strip() or None
        if gd.returncode == 0 and gc.returncode == 0:
            git_info["is_worktree"] = Path(gd.stdout.strip()).resolve() != Path(gc.stdout.strip()).resolve()

    tools = {
        cmd: check_command(cmd)
        for cmd in ("git", "rg", "python3", "node", "pnpm", "bash", "adb", "xcodebuild", "playwright", "rtk", "graphify")
    }
    tmp_base = Path(os.environ.get("TMPDIR", "/tmp"))
    tmp_ok = tmp_base.exists() and os.access(tmp_base, os.W_OK)

    return {
        "root": str(root),
        "inferred_profiles": detect_repo_profiles(root),
        "hygiene": hygiene,
        "git": git_info,
        "tmpdir": {"path": str(tmp_base), "writable": tmp_ok},
        "tools": tools,
    }


def _render_template(template_name: str, replacements: dict[str, str]) -> str:
    content = (TEMPLATES_DIR / template_name).read_text(encoding="utf-8")
    for k, v in replacements.items():
        content = content.replace(k, v)
    return content


def run_scaffold(dest: Path, lane: int, target: str, force: bool = False, dry_run: bool = False) -> dict[str, Any]:
    """Materialize minimal control-plane files into `dest` without overwriting by default."""
    dest = dest.resolve()
    profile_id = target.lower() if target.lower() in PROFILES else "custom"
    profile = PROFILES[profile_id]
    lane_meta = LANES[lane]
    try:
        skills_rel = WORKFLOW_ROOT.parent.relative_to(dest).as_posix()
    except ValueError:
        skills_rel = "skills"

    planned: dict[str, str] = {}
    planned["AGENTS.md"] = _render_template(
        "AGENTS.template.md",
        {
            "<playwright / gradle+adb / xcodebuild / dry-run / eval>": profile["oracle"],
            "{{ALLROUNDER_CLI}}": f"{skills_rel}/allrounder-workflow/bin/allrounder.py",
            "{{ALLROUNDER_DOC}}": f"{skills_rel}/allrounder-workflow/SKILL.md",
        },
    )
    planned["CONTEXT_LEDGER.md"] = _render_template(
        "CONTEXT_LEDGER.template.md",
        {
            "<web | android | macos | desktop | backend | script | ai | custom>": profile_id,
            "<Lane 0 | Lane 1 | Lane 2 | Lane 3>": lane_meta["name"],
        },
    )
    planned[".ignore"] = (
        "# Search exclusions for token-lean discovery\n"
        "node_modules/\n.venv/\n__pycache__/\ndist/\nbuild/\n"
        "*.lock\n*-lock.yaml\npackage-lock.json\nyarn.lock\n"
        "*.min.js\n*.min.css\n*.map\n"
    )
    planned[".agentignore"] = planned[".ignore"] + "*.png\n*.jpg\n*.jpeg\n*.webp\n*.pdf\n*.mp4\n.env\n.env.*\n"
    if lane >= 2:
        planned["SPEC.md"] = _render_template(
            "SPEC.template.md",
            {
                "<web | android | macos | desktop | backend | script | ai>": profile_id,
                "<syntax / typecheck / check-gate command>": profile["build_gate"],
                "<Playwright A11y / adb test / xcodebuild / IPC / dry-run / 20-case AI eval>": profile["oracle"],
            },
        )
        planned["SUBAGENT_BRIEF.md"] = (TEMPLATES_DIR / "SUBAGENT_BRIEF.template.md").read_text(encoding="utf-8")

    created: list[str] = []
    skipped: list[str] = []
    if not dry_run:
        dest.mkdir(parents=True, exist_ok=True)
    for rel_name, body in planned.items():
        out_path = dest / rel_name
        if out_path.exists() and not force:
            skipped.append(rel_name)
            continue
        created.append(rel_name)
        if not dry_run:
            out_path.write_text(body, encoding="utf-8")

    return {
        "dest": str(dest),
        "lane": lane,
        "target": profile_id,
        "dry_run": dry_run,
        "created": created,
        "skipped": skipped,
    }


def _audit_diff_floor(root: Path) -> list[str]:
    """Scan staged and unstaged git diff hunks for bar-lowering regressions (suppressions, skips, deleted asserts)."""
    res = subprocess.run(["git", "diff", "HEAD", "--unified=0"], cwd=root, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        inside = subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=root, capture_output=True, text=True)
        head = subprocess.run(["git", "rev-parse", "--verify", "-q", "HEAD"], cwd=root, capture_output=True, text=True)
        if inside.returncode == 0 and inside.stdout.strip() == "true" and head.returncode != 0:
            cached = subprocess.run(["git", "diff", "--cached", "--unified=0"], cwd=root, capture_output=True, text=True)
            worktree = subprocess.run(["git", "diff", "--unified=0"], cwd=root, capture_output=True, text=True)
            if cached.returncode == 0 and worktree.returncode == 0:
                res = subprocess.CompletedProcess(res.args, 0, cached.stdout + worktree.stdout, "")
    if res.returncode != 0:
        detail = res.stderr.strip().splitlines()[0] if res.stderr.strip() else f"exit {res.returncode}"
        return [f"--check-diff: git diff HEAD failed ({detail})"]
    if not res.stdout:
        return []
    warnings: list[str] = []
    current_file = "<unknown>"
    for raw_line in res.stdout.splitlines():
        if raw_line.startswith("--- a/"):
            current_file = raw_line[6:]
        elif raw_line.startswith("+++ b/"):
            current_file = raw_line[6:]
        elif raw_line.startswith("+") and not raw_line.startswith("+++"):
            added = raw_line[1:]
            if re.search(r"@ts-ignore|@ts-expect-error|eslint-disable|\bpytest\.mark\.skip\b|\bunittest\.skip\b|\.skip\(", added):
                warnings.append(f"{current_file}: added suppression or test skip ({added.strip()[:60]})")
        elif raw_line.startswith("-") and not raw_line.startswith("---"):
            removed = raw_line[1:]
            if ("test" in current_file.lower() or "spec" in current_file.lower()) and re.search(r"\bassert\b|\bexpect\s*\(|assertEqual|assertTrue", removed):
                warnings.append(f"{current_file}: removed test assertion ({removed.strip()[:60]})")
    return warnings


def _audit_skill_pack_integrity(root: Path) -> list[str]:
    """Validate slash-command parity/TOML, release-manifest freshness, and upstream links."""
    errors: list[str] = []
    try:
        WORKFLOW_ROOT.relative_to(root)
    except ValueError:
        skills_root = root / "skills"
    else:
        skills_root = WORKFLOW_ROOT.parent
    pack_root = skills_root.parent
    workflow_dir = pack_root / "workflows" / "allrounder"
    source_layout = workflow_dir.is_dir()

    cmd_dir = skills_root / "allrounder-workflow" / "commands"
    if cmd_dir.is_dir():
        mds = {p.stem for p in cmd_dir.glob("*.md") if p.name != "README.md"}
        tomls = {p.stem for p in cmd_dir.glob("*.toml")}
        for missing in sorted(mds - tomls):
            errors.append(f"skills/allrounder-workflow/commands/{missing}.md: missing matching .toml")
        for missing in sorted(tomls - mds):
            errors.append(f"skills/allrounder-workflow/commands/{missing}.toml: missing matching .md")
        for tp in sorted(cmd_dir.glob("*.toml")):
            try:
                tomllib.loads(tp.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"skills/{tp.relative_to(skills_root).as_posix()}: invalid TOML ({exc})")
        readme = cmd_dir / "README.md"
        if readme.is_file():
            rtxt = readme.read_text(encoding="utf-8", errors="replace")
            for cmd in sorted(mds):
                if f"/{cmd}" not in rtxt:
                    errors.append(f"skills/allrounder-workflow/commands/README.md: missing /{cmd}")

    manifest_path = skills_root / "release-manifest.json"
    if manifest_path.is_file():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"skills/release-manifest.json: invalid JSON ({exc})")
            manifest = {}
        entries = manifest.get("files", {}) if isinstance(manifest, dict) else {}
        if not isinstance(entries, dict):
            entries = {}
        if skills_root.is_dir():
            for sd in sorted(skills_root.iterdir()):
                if not (sd.is_dir() and (sd.name.startswith("allrounder-") or sd.name == "token-economy")):
                    continue
                for fp in sorted(sd.rglob("*")):
                    if not fp.is_file() or "__pycache__" in fp.parts or fp.suffix == ".pyc" or fp.name == ".DS_Store":
                        continue
                    rel = f"skills/{fp.relative_to(skills_root).as_posix()}"
                    entry = entries.get(rel)
                    if not isinstance(entry, dict):
                        errors.append(f"skills/release-manifest.json: missing entry for {rel} (run --build-manifest)")
                    elif source_layout:
                        # Installed .md/.toml files are rewritten by adaptation, so only the source tree can match raw hashes.
                        digest = hashlib.sha256(fp.read_bytes()).hexdigest()
                        if digest != entry.get("sha256"):
                            errors.append(f"skills/release-manifest.json: stale SHA-256 for {rel} (run --build-manifest)")

    upstream_path = workflow_dir / "upstream-sources.json"
    if not upstream_path.is_file():
        upstream_path = skills_root / "allrounder-workflow" / "upstream-sources.json"
    if upstream_path.is_file():
        try:
            reg = json.loads(upstream_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"{upstream_path.name}: invalid JSON ({exc})")
            reg = {}
        sources = reg.get("sources", []) if isinstance(reg, dict) else []
        for src in sources if isinstance(sources, list) else []:
            if not isinstance(src, dict):
                continue
            adopted_list = src.get("adopted", [])
            for adopted in adopted_list if isinstance(adopted_list, list) else []:
                if not isinstance(adopted, dict):
                    continue
                local_files = adopted.get("local_files", [])
                for lf in local_files if isinstance(local_files, list) else []:
                    if not isinstance(lf, str):
                        continue
                    if (pack_root / lf).exists():
                        continue
                    top = Path(lf).parts[0] if Path(lf).parts else ""
                    if not source_layout and top != "skills":
                        continue
                    errors.append(f"workflows/allrounder/upstream-sources.json (#{src.get('id')}): missing local_file {lf}")

    claude_plugin = pack_root / ".claude-plugin" / "plugin.json"
    if claude_plugin.is_file():
        expected_ver = str(json.loads(claude_plugin.read_text(encoding="utf-8")).get("version", ""))
        for mp in sorted(pack_root.glob(".*-plugin/plugin.json")) + [pack_root / ".plugin" / "plugin.json", pack_root / "gemini-extension.json"]:
            if mp.is_file():
                ver = str(json.loads(mp.read_text(encoding="utf-8")).get("version", ""))
                if expected_ver and ver != expected_ver:
                    errors.append(f"{mp.relative_to(pack_root).as_posix()}: version '{ver}' != '{expected_ver}'")

    mirror_pairs = (
        ("workflows/allrounder/upstream-sources.json", "skills/allrounder-workflow/upstream-sources.json"),
        ("workflows/allrounder/05-33-repo-inclusive-matrix.md", "skills/allrounder-workflow/references/05-source-provenance.md"),
    )
    for left_rel, right_rel in mirror_pairs:
        lp, rp = pack_root / left_rel, pack_root / right_rel
        if lp.is_file() and rp.is_file() and lp.read_bytes() != rp.read_bytes():
            errors.append(f"mirror drift: {left_rel} != {right_rel}")
    return errors


def run_check_gate(
    root: Path,
    strict_ledger: bool = False,
    check_diff: bool = False,
    lane: int | None = None,
    require_receipt: bool = False,
) -> dict[str, Any]:
    """Run deterministic pre-completion hygiene, syntax, zero-stub, secret, and floor checks."""
    root = root.resolve()
    errors: list[str] = []
    warnings: list[str] = []
    failure_codes: list[str] = []
    receipt_status = "skipped"
    remediation_cmd: str | None = None
    checked_files = 0

    if not root.is_dir():
        return {
            "root": str(root),
            "passed": False,
            "checked_files": 0,
            "errors": [f"ROOT_INVALID: workspace root is not a directory: {root}"],
            "warnings": [],
            "lane": lane,
            "receipt_status": receipt_status,
            "failure_codes": ["ROOT_INVALID"],
            "remediation_cmd": None,
        }

    agents = root / "AGENTS.md"
    if agents.exists():
        agents_text = agents.read_text(encoding="utf-8", errors="replace")
        lines = len(agents_text.splitlines())
        if lines >= 200:
            errors.append(f"AGENTS.md: {lines} lines (must be < 200)")
        if "<command>" in agents_text:
            warnings.append("AGENTS.md: contains unreplaced `<command>` placeholder(s)")
        unreplaced = sorted(set(re.findall(r"\{\{[^}]+\}\}", agents_text)))
        if unreplaced:
            warnings.append(f"AGENTS.md: contains unreplaced template placeholder(s): {', '.join(unreplaced)}")
    else:
        warnings.append("AGENTS.md missing (recommended static <200-line constitution)")

    if strict_ledger:
        ledger_tsv = root / "verify" / "ledger.tsv"
        if not ledger_tsv.is_file():
            warnings.append("verify/ledger.tsv not found (--strict-ledger checked CONTEXT_LEDGER.md only)")
        else:
            vl = run_verify_ledger(root, ledger_rel="verify/ledger.tsv", sync=False)
            if not vl["passed"]:
                failure_codes.append("LEDGER_STALE")
                for item in vl["entries"]:
                    if item["status"] != "verified":
                        errors.append(f"verify/ledger.tsv: {item['id']} ({item['file']}) is {item['status']}")

    ledger = root / "CONTEXT_LEDGER.md"
    if ledger.exists():
        text = ledger.read_text(encoding="utf-8", errors="replace")
        missing = [s for s in LEDGER_SECTIONS if s not in text]
        if missing:
            errors.append(f"CONTEXT_LEDGER.md missing invariant section(s): {', '.join(missing)}")
    elif strict_ledger:
        errors.append("CONTEXT_LEDGER.md missing (--strict-ledger enabled)")

    spec = root / "SPEC.md"
    if spec.exists():
        spec_text = spec.read_text(encoding="utf-8", errors="replace")
        if "WHEN" not in spec_text and "Given" not in spec_text:
            warnings.append("SPEC.md: no EARS ('WHEN ...') or Given/When/Then criteria markers detected")

    for dirpath, dirnames, filenames in os.walk(root, topdown=True):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            fp = Path(dirpath) / name
            if fp.suffix not in SCAN_EXTS and name not in {".gitignore", ".ignore", ".agentignore"}:
                continue
            checked_files += 1
            rel = fp.relative_to(root).as_posix()
            text = fp.read_text(encoding="utf-8", errors="replace")

            for idx, line in enumerate(text.splitlines(), 1):
                if SECRET_REGEX.search(line):
                    errors.append(f"{rel}:{idx}: potential hardcoded credential")
                if fp.suffix in CODE_EXTS and "audit:allow" not in line and STUB_REGEX.search(line):
                    errors.append(f"{rel}:{idx}: forbidden stub or placeholder pattern")

            if fp.suffix == ".py":
                try:
                    ast.parse(text, filename=rel)
                except SyntaxError as exc:
                    errors.append(f"{rel}:{exc.lineno}: Python syntax error: {exc.msg}")
            elif fp.suffix == ".sh":
                res = subprocess.run(["bash", "-n", str(fp)], capture_output=True, text=True, check=False)
                if res.returncode != 0:
                    errors.append(f"{rel}: bash syntax error: {res.stderr.strip()}")
            elif name == "SKILL.md":
                fm_lines = text.splitlines()
                if len(fm_lines) >= 500:
                    errors.append(f"{rel}: {len(fm_lines)} lines (must stay < 500)")
                if not fm_lines or fm_lines[0].strip() != "---":
                    errors.append(f"{rel}: missing YAML frontmatter")
                else:
                    try:
                        end_idx = fm_lines.index("---", 1)
                    except ValueError:
                        errors.append(f"{rel}: unterminated YAML frontmatter")
                    else:
                        for fmline in fm_lines[1:end_idx]:
                            if fmline.startswith("name:"):
                                val = fmline.split(":", 1)[1].strip().strip("\"'")
                                if val != fp.parent.name:
                                    errors.append(f"{rel}: name '{val}' != directory '{fp.parent.name}'")
                            elif fmline.startswith("allowed-tools:"):
                                rhs = fmline.split(":", 1)[1].strip()
                                if rhs.startswith("[") or "," in rhs or rhs == "":
                                    errors.append(f"{rel}: allowed-tools must be a space-separated string")

    if check_diff:
        diff_warns = _audit_diff_floor(root)
        errors.extend(diff_warns)

    errors.extend(_audit_skill_pack_integrity(root))

    if lane is not None or require_receipt:
        fp = _compute_workspace_fingerprint(root)
        if fp.get("unreadable"):
            failure_codes.append("FINGERPRINT_UNREADABLE")
            for item in fp["unreadable"]:
                errors.append(f"FINGERPRINT_UNREADABLE: git-reported changed path could not be read: {item}")
        need_receipt = bool(require_receipt or (lane is not None and lane >= 1))
        if lane == 0:
            touched, changed_lines = _lane0_diff_stats(root, fp)
            if fp["vcs"] != "git":
                warnings.append("LANE0_OVERFLOW check skipped: no git baseline available in this workspace")
            elif len(touched) >= 3 or changed_lines > 100:
                failure_codes.append("LANE0_OVERFLOW")
                errors.append(
                    f"LANE0_OVERFLOW: {len(touched)} file(s), {changed_lines} line(s) exceed Lane 0 (<=2 files, <=100 lines)"
                )
                remediation_cmd = f"python3 {__file__} prove-run --root . --lane 1 -- <test-cmd>"
            if any(Path(p).suffix not in DOC_ONLY_EXTS for p in touched):
                need_receipt = True

        if need_receipt:
            rpath = _resolve_receipt_path(root)
            if not rpath.is_file():
                receipt_status = "missing"
                failure_codes.append("RECEIPT_MISSING")
                errors.append(f"RECEIPT_MISSING: no proof receipt at {rpath}")
                remediation_cmd = f"python3 {__file__} prove-run --root . --lane {lane if lane is not None else 1} -- <test-cmd>"
            else:
                try:
                    rdata = json.loads(rpath.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    rdata = {}
                if not isinstance(rdata, dict) or not isinstance(rdata.get("fingerprint", {}), dict):
                    rdata = {}
                rfp = rdata.get("fingerprint", {})
                clean_tree_match = (
                    fp["vcs"] == "git"
                    and not fp["dirty"]
                    and rfp.get("dirty") is False
                    and rfp.get("tree_sha") == fp["tree_sha"]
                    and fp["tree_sha"] != "UNBORN_TREE"
                )
                if rfp.get("tree_digest") != fp["tree_digest"] and not clean_tree_match:
                    receipt_status = "stale"
                    failure_codes.append("RECEIPT_STALE")
                    errors.append("RECEIPT_STALE: workspace changed after last prove-run")
                    remediation_cmd = f"python3 {__file__} prove-run --root . --lane {lane if lane is not None else 1} -- <test-cmd>"
                else:
                    checks = rdata.get("checks", [])
                    if not checks or any(c.get("exit_code") != 0 for c in checks):
                        receipt_status = "nonzero_exit"
                        failure_codes.append("RECEIPT_NONZERO_EXIT")
                        errors.append("RECEIPT_NONZERO_EXIT: recorded check(s) did not all exit 0")
                        remediation_cmd = f"python3 {__file__} prove-run --root . --lane {lane if lane is not None else 1} -- <test-cmd>"
                    elif all(_is_proxy_only_command(c.get("command", "")) for c in checks):
                        receipt_status = "proxy_only"
                        failure_codes.append("RECEIPT_PROXY_ONLY")
                        errors.append("RECEIPT_PROXY_ONLY: receipt contains only self-referential or noop/inline commands")
                        remediation_cmd = f"python3 {__file__} prove-run --root . --lane {lane if lane is not None else 1} -- <test-cmd>"
                    else:
                        receipt_status = "valid"

    return {
        "root": str(root),
        "passed": len(errors) == 0,
        "checked_files": checked_files,
        "errors": errors,
        "warnings": warnings,
        "lane": lane,
        "receipt_status": receipt_status,
        "failure_codes": failure_codes,
        "remediation_cmd": remediation_cmd,
    }


DOC_ONLY_EXTS = {".md", ".txt", ".rst"}


def _git_toplevel(root_res: Path) -> Path | None:
    """Return the git repository root for a workspace path, or None outside git."""
    if not shutil.which("git"):
        return None
    res = subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=root_res, capture_output=True, text=True)
    if res.returncode == 0 and res.stdout.strip():
        return Path(res.stdout.strip())
    return None


def _hash_file(hasher: Any, fp: Path) -> None:
    """Stream a file's bytes into the fingerprint hasher in bounded chunks."""
    with fp.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            hasher.update(chunk)


def _resolve_receipt_path(root: Path) -> Path:
    """Resolve worktree-isolated receipt path inside .git or $TMPDIR fallback."""
    root_res = root.resolve()
    if shutil.which("git"):
        gd = subprocess.run(["git", "rev-parse", "--git-dir"], cwd=root_res, capture_output=True, text=True)
        if gd.returncode == 0 and gd.stdout.strip():
            git_dir = Path(gd.stdout.strip())
            if not git_dir.is_absolute():
                git_dir = (root_res / git_dir).resolve()
            return git_dir / "allrounder" / "proof-receipt.json"
    tmp_base = Path(os.environ.get("TMPDIR", "/tmp")) / "allrounder-proofs"
    repo_hash = hashlib.sha256(str(root_res).encode("utf-8")).hexdigest()[:16]
    return tmp_base / f"{repo_hash}.json"


def _compute_workspace_fingerprint(root: Path) -> dict[str, Any]:
    """Compute composite workspace snapshot (head_sha, tree_sha, tree_digest)."""
    root_res = root.resolve()
    inside = (
        subprocess.run(["git", "rev-parse", "--is-inside-work-tree"], cwd=root_res, capture_output=True, text=True)
        if shutil.which("git")
        else None
    )
    if inside is not None and inside.returncode == 0 and inside.stdout.strip() == "true":
        repo_root = _git_toplevel(root_res) or root_res
        hd = subprocess.run(["git", "rev-parse", "HEAD"], cwd=root_res, capture_output=True, text=True)
        head_sha = hd.stdout.strip() if hd.returncode == 0 and hd.stdout.strip() else "UNBORN_HEAD"
        tr = subprocess.run(["git", "rev-parse", "HEAD^{tree}"], cwd=root_res, capture_output=True, text=True)
        tree_sha = tr.stdout.strip() if tr.returncode == 0 and tr.stdout.strip() else "UNBORN_TREE"

        st = subprocess.run(["git", "status", "--porcelain=v1", "-z"], cwd=root_res, capture_output=True, text=True)
        entries = [e for e in st.stdout.split("\0") if e and not e[3:].strip().startswith(".allrounder-freeze")]
        hasher = hashlib.sha256()
        hasher.update(head_sha.encode("utf-8"))
        hasher.update(b"\0")
        hasher.update("\0".join(sorted(entries)).encode("utf-8"))

        changed_paths: set[str] = set()
        if head_sha != "UNBORN_HEAD":
            df = subprocess.run(["git", "diff", "--name-only", "HEAD"], cwd=root_res, capture_output=True, text=True)
            changed_paths.update(p for p in df.stdout.splitlines() if p)
        untracked = subprocess.run(
            ["git", "ls-files", "--full-name", "--others", "--exclude-standard"], cwd=root_res, capture_output=True, text=True
        )
        changed_paths.update(p for p in untracked.stdout.splitlines() if p)

        unreadable: list[str] = []
        for rel in sorted(changed_paths):
            if rel == ".allrounder-freeze" or any(part in SKIP_DIRS for part in Path(rel).parts):
                continue
            fp = repo_root / rel
            hasher.update(b"\0")
            hasher.update(rel.encode("utf-8"))
            if fp.is_file():
                try:
                    _hash_file(hasher, fp)
                except OSError as exc:
                    unreadable.append(f"{rel} ({exc})")
                    hasher.update(f"UNREADABLE:{exc.errno}".encode("utf-8"))
        return {
            "vcs": "git",
            "head_sha": head_sha,
            "tree_sha": tree_sha,
            "tree_digest": hasher.hexdigest(),
            "dirty": len(entries) > 0,
            "unreadable": sorted(unreadable),
        }

    hasher = hashlib.sha256()
    for dirpath, dirnames, filenames in os.walk(root_res, topdown=True):
        dirnames[:] = sorted(d for d in dirnames if d not in SKIP_DIRS)
        for name in sorted(filenames):
            if name == ".allrounder-freeze":
                continue
            fp = Path(dirpath) / name
            rel = fp.relative_to(root_res).as_posix()
            hasher.update(b"\0")
            hasher.update(rel.encode("utf-8"))
            try:
                _hash_file(hasher, fp)
            except OSError:
                pass
    return {
        "vcs": "none",
        "head_sha": "NO_GIT",
        "tree_sha": "NO_GIT",
        "tree_digest": hasher.hexdigest(),
        "dirty": False,
    }


def _redact_text(text: str) -> str:
    """Scrub secret tokens, auth headers, URL credentials, and .env secrets."""
    out = SECRET_REGEX.sub("[REDACTED]", text)
    out = re.sub(r"(?i)\b(Bearer|Basic)\s+[A-Za-z0-9._+/=-]{8,}", r"\1 [REDACTED]", out)
    out = re.sub(r"([a-zA-Z][a-zA-Z0-9+.-]*://)[^/\s:@]+:[^/\s@]+@", r"\1[REDACTED]@", out)
    out = re.sub(r"(?i)([?&](?:token|key|secret|password|auth)=)[^&\s]+", r"\1[REDACTED]", out)
    out = re.sub(r"(?im)^([A-Z0-9_]*(?:KEY|TOKEN|SECRET|PASSWORD)[A-Z0-9_]*)=.+$", r"\1=[REDACTED]", out)
    return out


def _is_proxy_only_command(cmd_str: str) -> bool:
    """Return True if a command is a trivial no-op, inline one-liner, or self-referential check-gate."""
    s = cmd_str.strip()
    if not s:
        return True
    if s in {"true", ":"}:
        return True
    tokens = s.split()
    if any(Path(tok).name == "allrounder.py" for tok in tokens) and "check-gate" in tokens:
        return True
    if re.fullmatch(r"echo(?:\s+.*)?", s) and not re.search(r"[|&;<>$`()]", s):
        return True
    if re.match(r"^(?:python3?|node)\s+-[ce]\b", s):
        return True
    return False


def _lane0_diff_stats(root_res: Path, fp: dict[str, Any]) -> tuple[set[str], int]:
    """Return (touched_files, changed_lines) for Lane 0 scope enforcement."""
    touched: set[str] = set()
    total_lines = 0
    if fp["vcs"] == "git":
        repo_root = _git_toplevel(root_res) or root_res
        diff_cmd = ["git", "diff", "--numstat", "HEAD"] if fp["head_sha"] != "UNBORN_HEAD" else ["git", "diff", "--cached", "--numstat"]
        num = subprocess.run(diff_cmd, cwd=root_res, capture_output=True, text=True)
        for line in num.stdout.splitlines():
            parts = line.split("\t")
            if len(parts) >= 3:
                added, deleted, path = parts[0], parts[1], parts[2]
                if path == ".allrounder-freeze":
                    continue
                touched.add(path)
                if added.isdigit():
                    total_lines += int(added)
                if deleted.isdigit():
                    total_lines += int(deleted)
        untracked = subprocess.run(
            ["git", "ls-files", "--full-name", "--others", "--exclude-standard"], cwd=root_res, capture_output=True, text=True
        )
        for rel in untracked.stdout.splitlines():
            if not rel or rel == ".allrounder-freeze" or any(part in SKIP_DIRS for part in Path(rel).parts):
                continue
            touched.add(rel)
            try:
                total_lines += len((repo_root / rel).read_text(encoding="utf-8", errors="replace").splitlines())
            except OSError:
                pass
        return touched, total_lines

    return touched, total_lines


def run_prove_run(
    root: Path,
    cmd: list[str],
    cwd_rel: str = ".",
    lane: int | None = None,
    timeout: int = 300,
) -> dict[str, Any]:
    """Execute a verification command directly and record its exit code in proof-receipt.json."""
    root_res = root.resolve()
    target_cwd = (root_res / cwd_rel).resolve()
    try:
        target_cwd.relative_to(root_res)
    except ValueError as exc:
        raise ValueError(f"--cwd must stay inside --root: {cwd_rel}") from exc

    if cmd and cmd[0] == "--":
        cmd = cmd[1:]
    if not cmd:
        raise ValueError("prove-run requires a command after --")

    try:
        proc = subprocess.run(cmd, cwd=target_cwd, shell=False, capture_output=True, text=True, timeout=timeout)
        rc = proc.returncode
        combined = (proc.stdout or "") + ("\n" + proc.stderr if proc.stderr else "")
    except subprocess.TimeoutExpired as exc:
        rc = 124
        out_s = exc.stdout.decode("utf-8", errors="replace") if isinstance(exc.stdout, bytes) else (exc.stdout or "")
        err_s = exc.stderr.decode("utf-8", errors="replace") if isinstance(exc.stderr, bytes) else (exc.stderr or "")
        combined = f"{out_s}\n{err_s}\n[TIMEOUT after {timeout}s]"

    redacted = _redact_text(combined)
    log_dir = Path(os.environ.get("TMPDIR", "/tmp")) / "allrounder-proofs" / "logs"
    log_dir.mkdir(parents=True, exist_ok=True)
    try:
        os.chmod(log_dir.parent, 0o700)
        os.chmod(log_dir, 0o700)
    except OSError:
        pass
    log_file = log_dir / f"{time.time_ns()}-{os.getpid()}.log"
    log_file.write_text(redacted, encoding="utf-8")
    try:
        os.chmod(log_file, 0o600)
    except OSError:
        pass
    existing_logs = sorted(log_dir.glob("*.log"), key=lambda p: p.stat().st_mtime)
    for old_log in existing_logs[:-50]:
        old_log.unlink(missing_ok=True)

    fp = _compute_workspace_fingerprint(root_res)
    receipt_path = _resolve_receipt_path(root_res)
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    lock_path = receipt_path.with_suffix(".lock")
    cmd_str = _redact_text(" ".join(cmd))
    entry = {
        "command": cmd_str,
        "cwd": cwd_rel,
        "exit_code": rc,
        "recorded_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    with open(lock_path, "w", encoding="utf-8") as lf:
        if fcntl is not None:
            fcntl.flock(lf.fileno(), fcntl.LOCK_EX)
        try:
            data: dict[str, Any] = {}
            if receipt_path.is_file():
                try:
                    data = json.loads(receipt_path.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    data = {}
                if not isinstance(data, dict):
                    data = {}
            prev_fp = data.get("fingerprint")
            same_fp = isinstance(prev_fp, dict) and prev_fp.get("tree_digest") == fp["tree_digest"]
            prev_checks = data.get("checks")
            checks: list[dict[str, Any]] = list(prev_checks) if same_fp and isinstance(prev_checks, list) else []
            checks = [c for c in checks if not (c.get("command") == cmd_str and c.get("cwd") == cwd_rel)]
            checks.append(entry)
            checks = checks[-20:]
            payload = {
                "schema_version": "1.0.0",
                "lane": lane if lane is not None else data.get("lane"),
                "fingerprint": fp,
                "checks": checks,
            }
            encoded = json.dumps(payload, indent=2)
            while len(encoded.encode("utf-8")) > 4096 and len(checks) > 1:
                checks.pop(0)
                payload["checks"] = checks
                encoded = json.dumps(payload, indent=2)
            tmp_rec = receipt_path.with_suffix(".tmp")
            tmp_rec.write_text(encoded + "\n", encoding="utf-8")
            os.replace(tmp_rec, receipt_path)
        finally:
            if fcntl is not None:
                fcntl.flock(lf.fileno(), fcntl.LOCK_UN)

    return {
        "command": cmd_str,
        "cwd": cwd_rel,
        "exit_code": rc,
        "receipt_path": str(receipt_path),
        "log_path": str(log_file),
        "fingerprint": fp,
        "output_lines": redacted.splitlines(),
    }


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Allrounder AI Agentic Coding Workflow CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ph = sub.add_parser("phases", help="Print the unified 9-phase workflow architecture and lane mapping")
    p_ph.add_argument("--json", action="store_true", help="Emit JSON output")

    p_cls = sub.add_parser("classify", help="Route task to Lane 0-3 and Target Profile(s)")
    p_cls.add_argument("--task", required=True, help="Task description")
    p_cls.add_argument("--targets", help="Comma-separated profile override (web,android,macos,desktop,backend,script,ai,game,custom)")
    p_cls.add_argument("--root", type=Path, help="Optional workspace root for profile auto-detection")
    p_cls.add_argument("--files", type=int, help="Estimated touched file count")
    p_cls.add_argument("--lines", type=int, help="Estimated non-test changed lines")
    p_cls.add_argument("--multi-component", action="store_true", help="Task spans multiple components/boundaries")
    p_cls.add_argument("--high-risk", action="store_true", help="Auth, payments, schema migration, or public API change")
    p_cls.add_argument("--ambiguous", action="store_true", help="Requirements remain ambiguous")
    p_cls.add_argument("--ai-task", action="store_true", help="AI/LLM/RAG/MCP/eval/ML task")
    p_cls.add_argument("--json", action="store_true", help="Emit JSON output")

    p_doc = sub.add_parser("doctor", help="Inspect workspace readiness and local toolchains")
    p_doc.add_argument("--root", type=Path, default=Path("."), help="Workspace root")
    p_doc.add_argument("--json", action="store_true", help="Emit JSON output")

    p_scf = sub.add_parser("scaffold", help="Scaffold workflow templates into target directory")
    p_scf.add_argument("--dest", type=Path, required=True, help="Target workspace path")
    p_scf.add_argument("--lane", type=int, choices=[0, 1, 2, 3], default=1, help="Workflow Lane (0-3)")
    p_scf.add_argument("--target", default="backend", help="Primary target profile")
    p_scf.add_argument("--force", action="store_true", help="Overwrite existing files")
    p_scf.add_argument("--dry-run", action="store_true", help="Preview created files without writing")
    p_scf.add_argument("--json", action="store_true", help="Emit JSON output")

    p_gate = sub.add_parser("check-gate", help="Run deterministic floor, syntax, secret, and spec checks")
    p_gate.add_argument("--root", type=Path, default=Path("."), help="Workspace root")
    p_gate.add_argument("--strict-ledger", action="store_true", help="Fail if CONTEXT_LEDGER.md is absent")
    p_gate.add_argument("--check-diff", action="store_true", help="Fail if uncommitted git diff skips/deletes test asserts")
    p_gate.add_argument("--lane", type=int, choices=[0, 1, 2, 3], help="Enforce lane-proportional proof receipt")
    p_gate.add_argument("--require-receipt", action="store_true", help="Require fresh prove-run receipt")
    p_gate.add_argument("--json", action="store_true", help="Emit JSON output")

    p_pr = sub.add_parser("prove-run", help="Execute a verification command directly and record a hash-bound proof receipt")
    p_pr.add_argument("--root", type=Path, default=Path("."), help="Workspace root")
    p_pr.add_argument("--cwd", default=".", help="Relative working directory inside --root")
    p_pr.add_argument("--lane", type=int, choices=[0, 1, 2, 3], help="Optional lane tag")
    p_pr.add_argument("--timeout", type=int, default=300, help="Command timeout in seconds")
    p_pr.add_argument("--json", action="store_true", help="Emit JSON output")
    p_pr.add_argument("command", nargs=argparse.REMAINDER, help="Command to run after --")

    p_vl = sub.add_parser("verify-ledger", help="Check or sync hash-anchored verify/ledger.tsv entries")
    p_vl.add_argument("--root", type=Path, default=Path("."), help="Workspace root")
    p_vl.add_argument("--ledger", default="verify/ledger.tsv", help="Relative path to TSV ledger")
    p_vl.add_argument("--sync", action="store_true", help="Update recorded SHA-256 hashes to current files")
    p_vl.add_argument("--json", action="store_true", help="Emit JSON output")

    p_up = sub.add_parser("check-upstream", help="Probe upstream repos without cloning (adopted paths only)")
    p_up.add_argument("--root", type=Path, default=Path("."), help="Workspace root")
    p_up.add_argument("--since-days", type=int, help="Override cadence window in days (default: registry cadence_days)")
    p_up.add_argument("--source", action="append", help="Filter by source ID, name, or owner/repo (repeatable)")
    p_up.add_argument("--sync-seen", action="store_true", help="Advance last_seen_sha/last_checked in upstream-sources.json")
    p_up.add_argument("--force", action="store_true", help="Bypass monthly cooldown and probe all matching sources")
    p_up.add_argument("--dry-run", action="store_true", help="Preview report without writing UPSTREAM_DIGEST.md or registry")
    p_up.add_argument("--offline", action="store_true", help="Read registry without network calls")
    p_up.add_argument("--json", action="store_true", help="Emit JSON output")
    return parser


def run_verify_ledger(root: Path, ledger_rel: str = "verify/ledger.tsv", sync: bool = False) -> dict[str, Any]:
    """Check or sync hash-anchored verification entries in verify/ledger.tsv."""
    root_path = root.resolve()
    ledger_path = root_path / ledger_rel
    if not ledger_path.exists():
        return {
            "passed": True,
            "ledger": str(ledger_path),
            "entries": [],
            "stale": [],
            "missing": [],
            "outside": [],
            "warnings": [f"Ledger file not found: {ledger_rel}"],
        }

    raw_lines = ledger_path.read_text(encoding="utf-8").splitlines()
    entries: list[dict[str, str]] = []
    stale: list[str] = []
    missing: list[str] = []
    outside: list[str] = []
    updated_rows: list[str] = []

    for line in raw_lines:
        stripped = line.strip()
        if not stripped or stripped.startswith("#") or stripped.lower().startswith("id\tfile\t"):
            updated_rows.append(line)
            continue
        parts = line.split("\t")
        if len(parts) < 4:
            updated_rows.append(line)
            continue
        row_id, rel_file, recorded_hash, prop = parts[0], parts[1], parts[2], parts[3]
        target = (root_path / rel_file).resolve()
        try:
            target.relative_to(root_path)
        except ValueError:
            status = "outside"
            outside.append(row_id)
            new_hash = recorded_hash
        else:
            if not target.exists() or not target.is_file():
                status = "missing"
                missing.append(row_id)
                new_hash = recorded_hash
            else:
                current_hash = hashlib.sha256(target.read_bytes()).hexdigest()[:16]
                if sync:
                    new_hash = current_hash
                    status = "verified"
                elif current_hash == recorded_hash:
                    new_hash = recorded_hash
                    status = "verified"
                else:
                    new_hash = recorded_hash
                    status = "stale"
                    stale.append(row_id)
        entries.append({"id": row_id, "file": rel_file, "sha256": new_hash, "property": prop, "status": status})
        updated_rows.append(f"{row_id}\t{rel_file}\t{new_hash}\t{prop}\t{status}")

    if sync:
        ledger_path.write_text("\n".join(updated_rows) + "\n", encoding="utf-8")

    return {
        "passed": len(stale) == 0 and len(missing) == 0 and len(outside) == 0,
        "ledger": str(ledger_path),
        "entries": entries,
        "stale": stale,
        "missing": missing,
        "outside": outside,
        "warnings": [],
    }


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.cmd == "phases":
        if args.json:
            print(json.dumps({"total_phases": len(PHASES), "phases": PHASES}, indent=2))
        else:
            print(f"Allrounder Workflow: {len(PHASES)} Inclusive Phases")
            for ph in PHASES:
                lanes_str = ",".join(f"L{x}" for x in ph["lanes"])
                print(f"  Phase {ph['id']}: {ph['name']} [{lanes_str}]")
                print(f"      Gate: {ph['gate']}")
        return 0

    if args.cmd == "classify":
        targets = args.targets.split(",") if args.targets else None
        out = classify_task(
            task=args.task,
            explicit_targets=targets,
            root=args.root,
            files=args.files,
            lines=args.lines,
            multi_component=args.multi_component,
            high_risk=args.high_risk,
            ambiguous=args.ambiguous,
            ai_task=args.ai_task,
        )
        if args.json:
            print(json.dumps(out, indent=2))
        else:
            print(f"{out['lane_name']} | Spec required: {out['spec_required']}")
            print(f"Reason: {out['reason']}")
            print(f"Workspace: {out['worktree_mode']}")
            print(f"Active Phases ({len(out['active_phases'])}/{len(PHASES)}): " + ", ".join(f"P{p['id']} {p['name']}" for p in out["active_phases"]))
            print(f"Review: {out['review_mode']}")
            print("Target Profiles:")
            for p in out["profiles"]:
                print(f"  - [{p['id']}] {p['label']}")
                print(f"      Build:   {p['build_gate']}")
                print(f"      Oracle:  {p['oracle']}")
                print(f"      Sandbox: {p['sandbox']}")
        return 0

    if args.cmd == "doctor":
        out = run_doctor(args.root)
        if args.json:
            print(json.dumps(out, indent=2))
        else:
            print(f"Workspace Doctor: {out['root']}")
            print(f"Inferred Profiles: {', '.join(out['inferred_profiles']) or 'none detected (custom)'}")
            print(f"Git: is_repo={out['git']['is_repo']} branch={out['git']['branch']} worktree={out['git']['is_worktree']}")
            print(f"TMPDIR: {out['tmpdir']['path']} (writable={out['tmpdir']['writable']})")
            for k, v in out["hygiene"].items():
                print(f"  {k}: {v}")
            present_tools = [k for k, v in out["tools"].items() if v]
            missing_tools = [k for k, v in out["tools"].items() if not v]
            print(f"Tools present: {', '.join(present_tools) or 'none'}")
            print(f"Tools absent:  {', '.join(missing_tools) or 'none'}")
        return 0

    if args.cmd == "scaffold":
        out = run_scaffold(args.dest, lane=args.lane, target=args.target, force=args.force, dry_run=args.dry_run)
        if args.json:
            print(json.dumps(out, indent=2))
        else:
            mode = "DRY-RUN" if out["dry_run"] else "APPLIED"
            print(f"[{mode}] Lane {out['lane']} ({out['target']}) -> {out['dest']}")
            print(f"  Created ({len(out['created'])}): {', '.join(out['created']) or 'none'}")
            print(f"  Skipped ({len(out['skipped'])}): {', '.join(out['skipped']) or 'none'}")
        return 0

    if args.cmd == "check-gate":
        out = run_check_gate(
            args.root,
            strict_ledger=args.strict_ledger,
            check_diff=args.check_diff,
            lane=args.lane,
            require_receipt=args.require_receipt,
        )
        if args.json:
            print(json.dumps(out, indent=2))
        else:
            status = "GATE PASSED" if out["passed"] else "GATE FAILED"
            print(f"{status} ({out['checked_files']} file(s) checked)")
            for w in out["warnings"]:
                print(f"  WARN:  {w}")
            for e in out["errors"]:
                print(f"  ERROR: {e}", file=sys.stderr)
            if out.get("remediation_cmd"):
                print(f"  FIX:   {out['remediation_cmd']}", file=sys.stderr)
        return 0 if out["passed"] else 1

    if args.cmd == "prove-run":
        try:
            out = run_prove_run(args.root, args.command, cwd_rel=args.cwd, lane=args.lane, timeout=args.timeout)
        except FileNotFoundError as exc:
            print(f"prove-run: executable not found: {exc.filename}", file=sys.stderr)
            return 2
        except PermissionError as exc:
            print(f"prove-run: cannot execute {exc.filename}: permission denied", file=sys.stderr)
            return 2
        except ValueError as exc:
            print(f"prove-run: {exc}", file=sys.stderr)
            return 2
        if args.json:
            print(json.dumps(out, indent=2))
        else:
            lines = out["output_lines"]
            if len(lines) > 85:
                shown = lines[:25] + [f"... ({len(lines) - 85} lines omitted; full log: {out['log_path']}) ..."] + lines[-60:]
            else:
                shown = lines
            for ln in shown:
                print(ln)
            print(f"[prove-run] exit={out['exit_code']} receipt={out['receipt_path']}")
        return int(out["exit_code"])

    if args.cmd == "verify-ledger":
        out = run_verify_ledger(args.root, ledger_rel=args.ledger, sync=args.sync)
        if args.json:
            print(json.dumps(out, indent=2))
        else:
            status = "LEDGER VERIFIED" if out["passed"] else "LEDGER STALE/MISSING"
            print(f"{status} ({len(out['entries'])} entr(y/ies))")
            for w in out["warnings"]:
                print(f"  WARN: {w}")
            for item in out["entries"]:
                print(f"  [{item['status']}] {item['id']} -> {item['file']} ({item['property']})")
        return 0 if out["passed"] else 1

    if args.cmd == "check-upstream":
        out = upstream_watch.run_upstream_check(
            args.root,
            since_days=args.since_days,
            source_filter=args.source,
            sync_seen=args.sync_seen,
            force=args.force,
            dry_run=args.dry_run,
            offline=args.offline,
        )
        if args.json:
            print(json.dumps(out, indent=2))
        else:
            s = out["summary"]
            print(
                f"Upstream Watch ({out['checked_date']}): evaluated={s['evaluated']}/{s['total_sources']} "
                f"worthwhile={s['worthwhile']} skipped_unrelated={s['skipped_unrelated']} "
                f"unchanged={s['unchanged']} cooldown={s['cooldown']}"
            )
            for item in out["results"]:
                if item["verdict"] == "UPDATE_WORTHWHILE":
                    print(f"  [WORTHWHILE] #{item['id']} {item['repo']} -> {len(item['adopted_hits'])} adopted hit(s)")
        return 0

    return 2


if __name__ == "__main__":
    sys.exit(main())

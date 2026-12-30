"""Exercise the advertised installer with isolated homes and real skill contents."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts import distribute

ROOT = Path(__file__).resolve().parents[1]


class AgentInstallTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.home = Path(self.tmp.name).resolve() / "test home"
        self.home.mkdir()
        self.env = dict(os.environ, HOME=str(self.home), USERPROFILE=str(self.home))
        self.env["PYTHONUTF8"] = "1"
        for key in ("HERMES_HOME", "DSH_HOME", "DSH_AGENTS_HOME", "CLAUDE_CONFIG_DIR"):
            self.env.pop(key, None)

    def cli(self, *args: str, success: bool = True) -> str:
        result = subprocess.run(
            [sys.executable, "-B", str(ROOT / "install.py"), *args],
            env=self.env,
            cwd=self.home,
            capture_output=True,
            encoding="utf-8",
            timeout=30,
        )
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode == 0, success, output)
        return output

    def check_files(self, folder: Path) -> None:
        expected = distribute.collect(distribute.SKILL)
        actual = {
            p.relative_to(folder).as_posix(): p.read_bytes()
            for p in folder.rglob("*")
            if p.is_file()
        }
        self.assertEqual(actual, expected)
        self.assertEqual(folder.name, "pennybuff")
        self.assertIn(b"\nname: pennybuff\n", actual["SKILL.md"])

    def test_no_implicit_agent_or_write_on_bad_arguments(self) -> None:
        for args in (
            (),
            ("unknown",),
            ("workbuddy",),
            ("claude", "--parent", "elsewhere"),
            ("hermes", "--project", "."),
            ("workbuddy", "--project", "missing"),
        ):
            self.cli(*args, success=False)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_personal_install_and_shared_discovery(self) -> None:
        for agent, parent in (("claude", ".claude"), ("hermes", ".hermes"), ("codex", ".agents")):
            self.cli(agent)
            self.check_files(self.home / parent / "skills/pennybuff")
        self.assertIn("No files changed", self.cli("dsh"))
        self.assertFalse((self.home / ".dsh").exists())
        self.assertFalse((self.home / ".codex").exists())

    def test_dsh_without_shared_install(self) -> None:
        self.cli("dsh")
        self.check_files(self.home / ".dsh/skills/pennybuff")

    def test_overrides_and_custom_parent(self) -> None:
        for agent, var in (
            ("hermes", "HERMES_HOME"),
            ("claude", "CLAUDE_CONFIG_DIR"),
            ("dsh", "DSH_HOME"),
        ):
            root = self.home / ("custom " + agent)
            self.env[var] = str(root)
            self.cli(agent)
            self.check_files(root / "skills/pennybuff")
        self.cli("--parent", "custom skills")
        self.check_files(self.home / "custom skills/pennybuff")

    def test_project_only(self) -> None:
        for agent, directory in (
            ("claude", ".claude"),
            ("codex", ".agents"),
            ("dsh", ".dsh"),
            ("workbuddy", ".codebuddy"),
        ):
            project = self.home / (agent + " project")
            project.mkdir()
            self.cli(agent, "--project", str(project))
            self.check_files(project / directory / "skills/pennybuff")
            self.assertFalse((self.home / directory).exists())

    def test_no_overwrite_or_replacement(self) -> None:
        self.cli("shared")
        existing = self.home / ".agents/skills/pennybuff/SKILL.md"
        existing.write_bytes(b"Keep my changes")
        self.cli("codex", success=False)
        self.assertEqual(existing.read_bytes(), b"Keep my changes")

    def test_upload_matches_installed_skill_and_runs_offline(self) -> None:
        file = ROOT / distribute.DOWNLOAD
        self.assertEqual(file.read_bytes(), distribute.skill_download())
        with self.assertRaises(ValueError):
            distribute.safe_bytes(distribute.DOWNLOAD, file.read_bytes() + b"extra")
        with zipfile.ZipFile(file) as archive:
            self.assertIsNone(archive.testzip())
            self.assertEqual(set(archive.namelist()), {"pennybuff/" + p for p in distribute.SKILL})
            archive.extractall(self.home)
        folder = self.home / "pennybuff"
        self.check_files(folder)
        for method, data in (
            ("prepare", {"brief": "A floating village."}),
            (
                "finish",
                {
                    "brief": "A floating village.",
                    "draft": "Create a 3D model of a floating village.",
                },
            ),
        ):
            run = subprocess.run(
                [
                    sys.executable,
                    "-I",
                    "-B",
                    "-S",
                    str(folder / "scripts/agent.py"),
                    "call",
                    method,
                ],
                cwd=self.home,
                input=json.dumps(data).encode(),
                capture_output=True,
                check=True,
                timeout=30,
            )
            output = json.loads(run.stdout)
            if method == "prepare":
                self.assertIn("writer_input", output)
            else:
                self.assertEqual(output["prompt"], data["draft"])

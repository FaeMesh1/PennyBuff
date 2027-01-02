"""Keep the skill portable and the public bundles separate from the working directory."""

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import tomllib
import unittest
import zipfile
from importlib.util import find_spec
from pathlib import Path

from meshbrief import __version__
from scripts import distribute

ROOT = Path(__file__).resolve().parents[1]


class PackagingTests(unittest.TestCase):
    def test_core_has_no_dependencies_and_versions_agree(self):
        manifest = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
        self.assertEqual(__version__, manifest["project"]["version"])
        self.assertEqual(manifest["project"]["dependencies"], [])
        self.assertEqual(manifest["project"]["license"], "MIT")
        self.assertEqual(len(distribute.SOURCE), len(set(distribute.SOURCE)))
        self.assertEqual(set(distribute.collect(distribute.SKILL)), set(distribute.SKILL))
        config = json.loads((ROOT / "examples/mcp.json").read_text(encoding="utf-8"))
        self.assertIn(config["mcpServers"]["meshbrief"]["command"], manifest["project"]["scripts"])

    @unittest.skipUnless(find_spec("yaml"), "Install PyYAML to validate skill metadata.")
    def test_skill_metadata(self):
        import yaml

        skill = (ROOT / "SKILL.md").read_text(encoding="utf-8")
        _, front, _ = skill.split("---", 2)
        meta = yaml.safe_load(front)
        self.assertEqual(meta["name"], "pennybuff")
        self.assertIn("3D", meta["description"])
        ui = yaml.safe_load((ROOT / "agents/openai.yaml").read_text(encoding="utf-8"))
        self.assertIn("$pennybuff", ui["interface"]["default_prompt"])
        self.assertTrue(25 <= len(ui["interface"]["short_description"]) <= 64)
        self.assertTrue(ui["policy"]["allow_implicit_invocation"])

    def test_relative_documentation_links_resolve(self):
        for name in distribute.SOURCE:
            if name.endswith(".md"):
                path = ROOT / name
                for link in re.findall(r"\]\(([^)]+)\)", path.read_text(encoding="utf-8")):
                    if link.startswith(("#", "https://")):
                        continue
                    dest = (path.parent / link.split("#")[0].split("?")[0]).resolve()
                    self.assertIn(dest.relative_to(ROOT).as_posix(), distribute.SOURCE)

    def test_release_guard(self):
        for path in ("../record", ".git/HEAD", "data/api.log", "data/example.bin", "file.pyc"):
            with self.subTest(path=path), self.assertRaises(ValueError):
                distribute.safe_bytes(path, b"ok")
        for data in (
            b"\x00x",
            b"sk-" + b"q" * 20,
            chr(0x4E00).encode("utf-8"),
            b"/home/" + b"tester/sample",
        ):
            with self.assertRaises(ValueError):
                distribute.safe_bytes("sample.txt", data)

    def test_localized_readme_keeps_privacy_and_language_guards(self):
        page = "README.zh-CN.md"
        self.assertIn(page, distribute.SOURCE)
        self.assertNotIn(page, distribute.SKILL)
        label = distribute.LANGUAGE_LINK.encode()
        glyph = chr(0x4E00).encode()
        for prefix in ("", "PennyBuff-0.1.1/", "meshbrief-0.1.1/"):
            name = prefix + page
            self.assertEqual(distribute.safe_bytes(name, glyph), glyph)
            for private in (b"sk-" + b"q" * 20, b"/home/" + b"tester/sample", b"\0"):
                with self.subTest(name=name, data=private), self.assertRaises(ValueError):
                    distribute.safe_bytes(name, glyph + b" " + private)
        for name in ("README.md", "meshbrief.egg-info/PKG-INFO", "wheel.dist-info/METADATA"):
            self.assertEqual(distribute.safe_bytes(name, label), label)
            with self.assertRaises(ValueError):
                distribute.safe_bytes(name, label + glyph)
        for name in ("docs/" + page, "pennybuff/" + page, "SKILL.md"):
            with self.assertRaises(ValueError):
                distribute.safe_bytes(name, glyph)

    def test_install_is_isolated_and_preserves_existing_skill(self):
        with tempfile.TemporaryDirectory() as tmp:
            installed = distribute.install(Path(tmp) / "agent skills")
            self.assertTrue((installed / "SKILL.md").is_file())
            args = [
                sys.executable,
                "-I",
                "-B",
                "-S",
                str(installed / "scripts/agent.py"),
                "call",
                "prepare",
            ]
            result = subprocess.run(
                args,
                input=b'{"brief":"A village on a floating island."}',
                cwd=tmp,
                capture_output=True,
                check=True,
                timeout=30,
            )
            self.assertEqual(json.loads(result.stdout)["study_used"], "island-settlement")
            path = installed / "SKILL.md"
            path.write_bytes(b"User edits")
            with self.assertRaises(FileExistsError):
                distribute.install(installed.parent)
            self.assertEqual(path.read_bytes(), b"User edits")

    def test_download_checksum_pins_the_extracted_skill(self):
        archive = ROOT / distribute.DOWNLOAD
        digest = hashlib.sha256(archive.read_bytes()).hexdigest()
        self.assertEqual(
            (ROOT / distribute.CHECKSUM).read_text("ascii"), digest + "  pennybuff.zip\n"
        )
        with self.assertRaises(ValueError):
            distribute.safe_bytes(distribute.CHECKSUM, b"0" * 64 + b"  pennybuff.zip\n")
        with zipfile.ZipFile(archive) as skill:
            expected = distribute.collect(distribute.SKILL)
            self.assertEqual(skill.namelist(), sorted(f"pennybuff/{path}" for path in expected))
            for name, payload in expected.items():
                self.assertEqual(skill.read("pennybuff/" + name), payload)

    def test_bundles_are_clean_and_repeatable(self):
        with tempfile.TemporaryDirectory() as tmp:
            first = distribute.bundle(Path(tmp) / "one")
            second = distribute.bundle(Path(tmp) / "two")
            self.assertEqual(
                {p.name: p.read_bytes() for p in first}, {p.name: p.read_bytes() for p in second}
            )
            self.assertEqual(len(first), 3)
            manifest = (Path(tmp) / "one" / "SHA256SUMS").read_text(encoding="ascii")
            for p in first:
                if p.suffix != ".zip":
                    continue
                self.assertIn(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}", manifest)
                expected = distribute.SKILL if p.name.endswith("-skill.zip") else distribute.SOURCE
                with zipfile.ZipFile(p) as z:
                    actual = {s.split("/", 1)[1] for s in z.namelist()}
                    self.assertEqual(set(expected), actual)
                    self.assertIsNone(z.testzip())
            with self.assertRaises(FileExistsError):
                distribute.bundle(Path(tmp) / "one")

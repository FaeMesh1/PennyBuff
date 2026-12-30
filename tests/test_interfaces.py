"""CLI and tool-boundary checks. None of the calls need a model."""

import json
import subprocess
import sys
import tempfile
import unittest
from importlib.util import find_spec
from pathlib import Path
from typing import Any

from meshbrief import InvalidInput, call, finish, prepare, tool_specs
from meshbrief.validation import MAX_BRIEF, MAX_DRAFT, MAX_JSON, parse_json

ENTRY = Path(__file__).resolve().parents[1] / "scripts" / "agent.py"


class InputTests(unittest.TestCase):
    def test_json_transport(self):
        data = '{"brief":"A kiosk at the café."}'.encode("utf-8-sig")
        self.assertEqual(parse_json(data), {"brief": "A kiosk at the café."})
        for bad in (
            b"",
            b"[]",
            b"true",
            b"\xff",
            b'{"key":1,"key":2}',
            b'{"a":NaN}',
            b'{"a":Infinity}',
            b"{" * (MAX_JSON + 1),
            b"[" * 1400 + b"]" * 1400,
        ):
            with self.assertRaises(InvalidInput):
                parse_json(bad)

    def test_text_limits_and_controls(self):
        brief: Any
        for brief in (
            "\x00",
            "\x1b[31mtext",
            "\ud800",
            False,
            [],
            None,
            "  ",
            " " * (MAX_BRIEF + 1),
        ):
            with self.assertRaises(InvalidInput):
                prepare(brief)
        with self.assertRaises(InvalidInput):
            finish("A gate", "x" * (MAX_DRAFT + 1))
        self.assertEqual(prepare("x" * MAX_BRIEF)["scope"]["kind"], "open")

    def test_possible_credentials_are_refused_without_echo(self):
        token = "sk-" + "x" * 24
        params: Any
        for tool, params in [
            ("prepare", {"brief": token}),
            ("finish", {"brief": "Torch", "draft": token}),
            ("finish", {"brief": "Torch", "draft": "A torch.", "keep": token}),
            ("search", {"query": token}),
            ("blind", {"brief": "X", "drafts": {"A": "One", "B": token}}),
        ]:
            with self.subTest(tool=tool), self.assertRaises(InvalidInput) as cm:
                call(tool, params)
            self.assertNotIn(token, str(cm.exception))

    def test_dispatcher_rejects_unknown_fields_and_types(self):
        name: Any
        params: Any
        for name, params in [
            ("other", {}),
            ("search", {"limit": False}),
            ("search", {"limit": 25}),
            ("prepare", {"brief": "A", "file": "data"}),
            ("prepare", {"brief": {}}),
            ("finish", {"brief": "A"}),
            ("meshbrief_meshbrief_search", {}),
            ("search", []),
            (None, {}),
        ]:
            with self.subTest(name=name), self.assertRaises(InvalidInput):
                call(name, params)

    def test_schema_registry(self):
        first = tool_specs()
        expected = {"meshbrief_" + v for v in ("prepare", "finish", "search", "blind", "tally")}
        self.assertEqual({t["name"] for t in first}, expected)
        self.assertTrue(all(not t["inputSchema"]["additionalProperties"] for t in first))
        first[0]["inputSchema"].clear()
        self.assertTrue(tool_specs()[0]["inputSchema"])
        self.assertEqual(call("meshbrief_prepare", {"brief": "A lamp."}), prepare("A lamp."))

    @unittest.skipUnless(
        find_spec("jsonschema"), "Install the development extra for JSON Schema checks."
    )
    def test_tool_schemas(self):
        from jsonschema import Draft202012Validator

        for t in tool_specs():
            schema = t["inputSchema"]
            Draft202012Validator.check_schema(schema)
            self.assertFalse(Draft202012Validator(schema).is_valid({"undeclared": "field"}))
            if t["name"] == "meshbrief_prepare":
                self.assertTrue(
                    Draft202012Validator(schema).is_valid(
                        {"brief": "A teapot", "kind": "object", "references": True}
                    )
                )


def invoke(*args, raw=b""):
    # Match an agent running from a different directory with the normal user site disabled.
    with tempfile.TemporaryDirectory() as tmp:
        return subprocess.run(
            [sys.executable, "-I", "-B", str(ENTRY), *args],
            cwd=tmp,
            input=raw,
            capture_output=True,
            timeout=30,
            check=False,
        )


class CliTests(unittest.TestCase):
    def test_machine_readable_registry(self):
        result = invoke("tools")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout)["tools"], tool_specs())
        self.assertEqual(result.stderr, b"")

    def test_agent_invocation(self):
        brief = 'A café sign reading "Café 17".'
        data = json.dumps({"brief": brief}, ensure_ascii=False).encode("utf-8-sig")
        result = invoke("call", "meshbrief_prepare", raw=data)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), prepare(brief))
        handoff = invoke("prepare", brief, "--text")
        self.assertEqual(handoff.stdout.decode("utf-8").rstrip(), prepare(brief)["writer_input"])

    def test_delivery_is_plain(self):
        draft = "Create a 3D model of a lamp."
        result = invoke("finish", "A lamp", "--text", raw=draft.encode())
        self.assertEqual(result.stdout, draft.encode() + b"\n")
        self.assertFalse(result.stderr)

    def test_keep_survives_both_cli_entry_points(self):
        args = {"brief": "Add a light.", "keep": "6 seats, 2 lamps.", "draft": "2 seats, 6 lamps."}
        expected = finish(**args)
        self.assertTrue(expected["flags"])
        direct = invoke("finish", args["brief"], "--keep", args["keep"], raw=args["draft"].encode())
        self.assertEqual(json.loads(direct.stdout), expected)
        structured = invoke("call", "finish", raw=json.dumps(args).encode())
        self.assertEqual(json.loads(structured.stdout), expected)

    def test_error_exit_code_and_sanitized_stderr(self):
        for raw in (b"[]", b"{", b'{"unexpected":"an-unreported-value"}', b'{"brief":true}'):
            r = invoke("call", "prepare", raw=raw)
            self.assertEqual(r.returncode, 2)
            self.assertFalse(r.stdout)
            self.assertIn("error", json.loads(r.stderr))
            self.assertNotIn(b"an-unreported-value", r.stderr)
            self.assertNotIn(b"Traceback", r.stderr)

    def test_optional_dependency_error(self):
        p = subprocess.run(
            [sys.executable, "-I", "-S", "-B", str(ENTRY), "mcp"],
            input=b"",
            capture_output=True,
            timeout=20,
            check=False,
        )
        self.assertEqual(p.returncode, 2)
        self.assertIn(b".[mcp]", p.stderr)
        self.assertFalse(p.stdout)

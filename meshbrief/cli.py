"""Shell entry points. Structured calls use stdin and one JSON object on stdout."""

from __future__ import annotations

import argparse
import json
import sys

from . import __version__
from .compose import MODES
from .scope import KINDS
from .tools import FUNCTIONS, call, tool_specs
from .validation import MAX_JSON, InvalidInput, parse_json


def parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="meshbrief", description="Write better 3D modeling prompts with your own agent."
    )
    p.add_argument("--version", action="version", version="%(prog)s " + __version__)
    actions = p.add_subparsers(dest="command", required=True)
    a = actions.add_parser("prepare", help="Prepare the private writing task for your agent.")
    a.add_argument("brief", help="Text of the design request.")
    a.add_argument("--kind", choices=KINDS, default="auto")
    a.add_argument("--mode", choices=MODES, default="balanced")
    a.add_argument("--study", default="auto", help="auto, off or a study ID")
    a.add_argument("--palette", default="auto", help="auto, off or a palette ID")
    a.add_argument("--variation", default=0, type=int)
    a.add_argument(
        "--references",
        action="store_true",
        help="Include full optional studies and palettes in JSON.",
    )
    a.add_argument("--text", action="store_true", help="Print only the writing task.")
    a = actions.add_parser("search", help="Find studies or palettes.")
    a.add_argument("query", nargs="?", default="")
    a.add_argument("--section", choices=("studies", "palettes"), default="studies")
    a.add_argument("--kind", choices=KINDS, default="auto")
    a.add_argument("--limit", type=int, default=6)
    a = actions.add_parser(
        "finish", help="Add a modeling task to the final plain-text draft on stdin."
    )
    a.add_argument("brief")
    a.add_argument("--keep", default="", help="Recheck unchanged requirements on an edit.")
    a.add_argument("--text", action="store_true")
    a = actions.add_parser("call", help="Read JSON arguments on stdin for a local tool.")
    a.add_argument("tool", choices=[*FUNCTIONS, *("meshbrief_" + k for k in FUNCTIONS)])
    actions.add_parser("tools", help="List machine-readable tool names and JSON Schemas.")
    actions.add_parser("mcp", help="Run the local MCP server on standard input and output.")
    actions.add_parser("config", help="Print a stdio client configuration for this interpreter.")
    return p


def main(argv: list[str] | None = None) -> int:
    args = vars(parser().parse_args(argv))
    cmd = args.pop("command")
    plain = args.pop("text", False)
    try:
        if cmd == "mcp":
            from .server import main as start

            return start()
        if cmd == "config":
            from .server import client_config

            obj = client_config()
        elif cmd == "call":
            data = parse_json(sys.stdin.buffer.read(MAX_JSON + 1))
            obj = call(args["tool"], data)
        elif cmd == "tools":
            obj = {"tools": tool_specs()}
        else:
            if cmd == "finish":
                try:
                    args["draft"] = sys.stdin.buffer.read(MAX_JSON + 1).decode("utf-8-sig")
                except UnicodeError as exc:
                    raise InvalidInput("Expected a UTF-8 draft on stdin.") from exc
            obj = call(cmd, args)
        output = (
            obj["writer_input" if cmd == "prepare" else "prompt"]
            if plain
            else json.dumps(obj, ensure_ascii=False, allow_nan=False)
        )
        sys.stdout.buffer.write((output + "\n").encode("utf-8"))
    except InvalidInput as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2
    except BrokenPipeError:
        return 1
    except KeyboardInterrupt:
        return 130
    return 0

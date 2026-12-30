"""Replay PennyBuff's local steps on four recorded answers without calling a model."""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def call(tool: str, arguments: dict) -> dict:
    """Use the same isolated entry point bundled with the skill."""
    process = subprocess.run(
        [sys.executable, "-I", "-B", "-S", str(ROOT / "scripts/agent.py"), "call", tool],
        input=json.dumps(arguments).encode("utf-8"),
        capture_output=True,
        check=True,
        timeout=30,
    )
    return json.loads(process.stdout)


def replay(name: str, record: dict) -> str:
    args = record["prepare"]
    task = call("prepare", args)
    for field in ("study_used", "writer_input"):
        if task[field] != record[field]:
            raise ValueError(f"{name} differs from the archived {field}.")
    result = call("finish", {"brief": args["brief"], "draft": record["prompt"]})
    if result["prompt"] != record["prompt"] or result["flags"]:
        raise ValueError(f"Check the delivery of {name}.")
    return f"Writing task\n\n{task['writer_input']}\n\nArchived answer\n\n{result['prompt']}"


def main() -> int:
    data = json.loads((ROOT / "docs/gallery.json").read_text(encoding="utf-8"))
    scenes = data["scenes"]
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", nargs="?", choices=sorted(scenes), help="Print one full example.")
    selected = parser.parse_args().scene
    print(f"Archived answers by {data['writer']} using PennyBuff {data['pennybuff_version']}.")
    try:
        for name, record in scenes.items():
            if selected and name != selected:
                continue
            example = replay(name, record)
            print(f"{name}  |  {record['study_used'] or 'general guidance'}  |  matched")
            if selected:
                print(example)
    except (ValueError, subprocess.SubprocessError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

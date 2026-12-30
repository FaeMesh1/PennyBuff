"""Run the skill's own copy from an arbitrary directory, without a package install."""

import sys
from pathlib import Path


def run() -> int:
    if sys.version_info < (3, 11):  # noqa: UP036 - show a useful error before import
        print("MeshBrief requires Python 3.11 or newer.", file=sys.stderr)
        return 2
    root = Path(__file__).resolve().parents[1]
    if not (root / "meshbrief" / "__init__.py").is_file():
        print("The bundled MeshBrief package is missing.", file=sys.stderr)
        return 2
    sys.path.insert(0, str(root))
    from meshbrief.cli import main

    return main()


if __name__ == "__main__":
    raise SystemExit(run())

"""Install PennyBuff for one agent using the bundled standard-library installer."""

import sys
from pathlib import Path


def run() -> int:
    if sys.version_info < (3, 11):  # noqa: UP036 - show a useful error before import
        print("PennyBuff needs Python 3.11 or later for local tools.", file=sys.stderr)
        return 2
    root = Path(__file__).resolve().parent
    sys.path.insert(0, str(root))
    from scripts.distribute import install_cli

    return install_cli(sys.argv[1:])


if __name__ == "__main__":
    raise SystemExit(run())

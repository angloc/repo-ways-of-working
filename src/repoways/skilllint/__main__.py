"""Command line entry point of skilllint: `python -m repoways.skilllint <skills directory>`."""

import sys
from pathlib import Path

from repoways.skilllint import check


def main(argv: list[str]) -> int:
    if len(argv) != 1:
        print("usage: python -m repoways.skilllint <skills directory>", file=sys.stderr)
        return 2
    errors = check(Path(argv[0]))
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

"""Command line entry point of tagcheck: `python -m repoways.tagcheck <tag> <policy file>`."""

import sys
from pathlib import Path

from repoways.tagcheck import check


def main(argv: list[str]) -> int:
    if len(argv) != 2:
        print("usage: python -m repoways.tagcheck <tag> <policy file>", file=sys.stderr)
        return 2
    errors = check(argv[0], Path(argv[1]))
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

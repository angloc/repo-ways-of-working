"""Command line entry point of doccheck: `python -m repoways.doccheck <root> <dist> <version>`."""

import sys
from pathlib import Path

from repoways.doccheck import check


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(
            "usage: python -m repoways.doccheck <repository root> <dist directory> <version>",
            file=sys.stderr,
        )
        return 2
    errors = check(Path(argv[0]), Path(argv[1]), argv[2])
    for error in errors:
        print(error, file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

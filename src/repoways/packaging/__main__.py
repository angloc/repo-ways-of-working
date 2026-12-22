"""Command line entry point of packaging: `python -m repoways.packaging <root> <version> <out>`."""

import sys
from pathlib import Path

from repoways.packaging import PackagingError, build_all


def main(argv: list[str]) -> int:
    if len(argv) != 3:
        print(
            "usage: python -m repoways.packaging <repository root> <version> <output directory>",
            file=sys.stderr,
        )
        return 2
    try:
        build_all(Path(argv[0]), argv[1], Path(argv[2]))
    except PackagingError as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

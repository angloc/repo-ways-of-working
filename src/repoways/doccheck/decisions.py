"""Rule 7: decision records."""

import re
from collections import defaultdict
from pathlib import Path

from repoways.doccheck.common import Context
from repoways.markdown import headings

NAME = re.compile(r"^(\d{4})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
STATUS_LINE = re.compile(r"^#{1,6} Status[ \t]*\n+([^\n]+)", re.MULTILINE)
STATUS_VALUE = re.compile(r"^(Proposed|Accepted|Rejected|Withdrawn|Superseded by (\d{4}))$")
SECTIONS = ("Status", "Context", "Decision", "Consequences")


def _record_errors(ctx: Context, path: Path, numbers: set[str]) -> list[str]:
    text = path.read_text(encoding="utf-8")
    present = {h for _, h in headings(text)}
    errors = [
        ctx.fail(7, path, f"section {name} is missing") for name in SECTIONS if name not in present
    ]
    status = STATUS_LINE.search(text)
    if not status:
        return errors
    value = STATUS_VALUE.match(status.group(1).strip())
    if not value:
        errors.append(ctx.fail(7, path, f"Status is not valid: {status.group(1).strip()}"))
    elif value.group(2) and value.group(2) not in numbers:
        errors.append(ctx.fail(7, path, f"the superseding record {value.group(2)} does not exist"))
    return errors


def check(ctx: Context) -> list[str]:
    """Return the failures of rule 7."""
    files = ctx.markdown_files(ctx.root / "docs" / "decisions")
    errors, by_number = [], defaultdict(list)
    for path in files:
        match = NAME.match(path.name)
        if match:
            by_number[match.group(1)].append(path)
        else:
            errors.append(ctx.fail(7, path, "file name is not NNNN-slug.md"))
    errors += [
        ctx.fail(7, group[1], f"number {number} is used more than once")
        for number, group in sorted(by_number.items())
        if len(group) > 1
    ]
    numbers = set(by_number)
    return errors + [
        e for group in by_number.values() for p in group for e in _record_errors(ctx, p, numbers)
    ]

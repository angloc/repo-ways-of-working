"""Rule 12, and the ids of the use cases that rule 5 and rule 11 need."""

import os
import re
from dataclasses import dataclass
from pathlib import Path

from repoways.doccheck.common import Context
from repoways.markdown import links

HEADING = re.compile(r"^## (.+)$", re.MULTILINE)
ID_AND_TITLE = re.compile(r"^([a-z]+(?:-[a-z]+)*): \S")
STATUS = re.compile(r"^Status: (.+)$", re.MULTILINE)
HOW_TO = re.compile(r"^How-to: (.+)$", re.MULTILINE)


@dataclass(frozen=True)
class Section:
    """One `## <id>: <title>` section of the `use-cases` concept."""

    file: Path
    heading: str
    body: str

    @property
    def id(self) -> str | None:
        found = ID_AND_TITLE.match(self.heading)
        return found.group(1) if found else None


def sections(ctx: Context) -> list[Section]:
    files = [ctx.knowledge / "use-cases.md"]
    files += [p for p in ctx.markdown_files(ctx.knowledge / "use-cases") if p.name != "index.md"]
    found = []
    for file in (f for f in files if f.is_file()):
        text = file.read_text(encoding="utf-8")
        matches = list(HEADING.finditer(text))
        for current, following in zip(matches, [*matches[1:], None], strict=True):
            end = following.start() if following else len(text)
            found.append(Section(file, current.group(1), text[current.end() : end]))
    return found


def ids(ctx: Context) -> set[str]:
    return {s.id for s in sections(ctx) if s.id}


def _section_errors(ctx: Context, section: Section) -> list[str]:
    where = section.file
    if not section.id:
        return [ctx.fail(12, where, f"heading is not `## <id>: <title>`: {section.heading}")]
    status = STATUS.search(section.body)
    if not status or status.group(1).strip() not in ("delivered", "not yet built"):
        return [ctx.fail(12, where, f"{section.id}: Status is `delivered` or `not yet built`")]
    if status.group(1).strip() == "not yet built":
        return []
    how_to = HOW_TO.search(section.body)
    expected = ctx.root / "docs" / "user" / "how-to" / f"{section.id}.md"
    target = None
    if how_to and links(how_to.group(1)):
        target = Path(os.path.normpath(where.parent / links(how_to.group(1))[0].split("#")[0]))
    if target != expected or not expected.is_file():
        return [
            ctx.fail(
                12,
                where,
                f"{section.id}: How-to links to the existing docs/user/how-to/{section.id}.md",
            )
        ]
    return []


def check(ctx: Context) -> list[str]:
    """Return the failures of rule 12."""
    return [error for s in sections(ctx) for error in _section_errors(ctx, s)]

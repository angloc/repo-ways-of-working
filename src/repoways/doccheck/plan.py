"""Rule 5: the structure of PROJECT_PLAN.md."""

import re

from repoways.doccheck import usecases
from repoways.doccheck.common import Context
from repoways.markdown import links

FIELDS = ("Benefit", "Deliver", "Docs", "Use cases", "Publishes", "Acceptance", "Read first")
FIELD_LINE = re.compile(rf"^({'|'.join(FIELDS)}):[ \t]*(.*)$")
INCREMENT = re.compile(r"^## (\S+): (.+)$")
DOCS_ENTRY = re.compile(r"^(add|change) (\S+)$")


def _sections(text: str) -> list[tuple[str, dict[str, str]]]:
    """Return each level-2 heading with its fields. A field runs until the next field."""
    found: list[tuple[str, dict[str, str]]] = []
    field = None
    for line in text.splitlines():
        if line.startswith("## "):
            found.append((line, {}))
            field = None
        elif found and (match := FIELD_LINE.match(line)):
            field = match.group(1)
            found[-1][1][field] = match.group(2)
        elif found and field:
            found[-1][1][field] += "\n" + line
    return found


def _entries(value: str) -> list[str]:
    parts = (
        p.strip().removeprefix("* ").removeprefix("- ").strip("` ")
        for p in re.split(r"[,\n]", value)
    )
    return [p for p in parts if p]


def _increment_errors(
    ctx: Context, heading: str, fields: dict[str, str], known_ids: set[str], earlier_adds: set[str]
) -> list[str]:
    plan = ctx.root / "PROJECT_PLAN.md"
    errors = [
        ctx.fail(5, plan, f"{heading}: {name} is missing or empty")
        for name in FIELDS
        if not fields.get(name, "").strip()
    ]
    if fields.get("Read first", "").strip() and not links(fields["Read first"]):
        errors.append(ctx.fail(5, plan, f"{heading}: Read first has no link"))
    docs = _entries(fields.get("Docs", ""))
    for entry in [] if docs == ["none"] else docs:
        match = DOCS_ENTRY.match(entry)
        if not match:
            errors.append(
                ctx.fail(
                    5,
                    plan,
                    f"{heading}: Docs entry is `none`, `add <path>` or `change <path>`: {entry}",
                )
            )
        elif (
            match.group(1) == "change"
            and not (ctx.root / match.group(2)).exists()
            and match.group(2) not in earlier_adds
        ):
            errors.append(
                ctx.fail(
                    5, plan, f"{heading}: Docs changes a path that does not exist: {match.group(2)}"
                )
            )
    cases = [c for c in re.split(r"[\s,]+", fields.get("Use cases", "").replace("`", "")) if c]
    errors += [
        ctx.fail(5, plan, f"{heading}: unknown use case id: {case}")
        for case in ([] if cases == ["none"] else cases)
        if case not in known_ids
    ]
    return errors


def check(ctx: Context) -> list[str]:
    """Return the failures of rule 5."""
    plan = ctx.root / "PROJECT_PLAN.md"
    if not plan.is_file():
        return [ctx.fail(5, plan, "PROJECT_PLAN.md is missing")]
    known_ids = usecases.ids(ctx)
    errors: list[str] = []
    earlier_adds: set[str] = set()
    for heading, fields in _sections(plan.read_text(encoding="utf-8")):
        if heading == "## Deferred":
            continue
        if not INCREMENT.match(heading):
            errors.append(
                ctx.fail(
                    5, plan, f"section is neither `## <id>: <title>` nor `## Deferred`: {heading}"
                )
            )
            continue
        errors += _increment_errors(ctx, heading, fields, known_ids, earlier_adds)
        earlier_adds |= {
            m.group(2)
            for e in _entries(fields.get("Docs", ""))
            if (m := DOCS_ENTRY.match(e)) and m.group(1) == "add"
        }
    return errors

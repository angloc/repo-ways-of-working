"""Rule 9: `dist/` holds exactly the files that the `platforms` concept lists."""

import re

from repoways.doccheck.common import Context

ENTRY = re.compile(r"^\* `([^`]+)` - ", re.MULTILINE)
CHECKSUMS = "SHA256SUMS"


def _matches(entry: str, name: str) -> bool:
    """A directory entry (ending in `/`) stands for the files beneath the directory."""
    return name.startswith(entry) if entry.endswith("/") else name == entry


def _listed(ctx: Context) -> list[str] | None:
    files = [ctx.knowledge / "platforms.md"]
    files += [p for p in ctx.markdown_files(ctx.knowledge / "platforms") if p.name != "index.md"]
    existing = [f for f in files if f.is_file()]
    if not existing:
        return None
    entries = [e for f in existing for e in ENTRY.findall(f.read_text(encoding="utf-8"))]
    return [e.replace("<version>", ctx.version) for e in entries]


def check(ctx: Context) -> list[str]:
    """Return the failures of rule 9."""
    files = ctx.dist_files()
    entries = _listed(ctx)
    if entries is None:
        return (
            [ctx.fail(9, ctx.dist, "dist/ holds files but there is no platforms concept")]
            if files
            else []
        )
    actual = [f for f in files if f != CHECKSUMS]
    errors = []
    if actual and CHECKSUMS not in files:
        errors.append(ctx.fail(9, ctx.dist, f"{CHECKSUMS} is missing"))
    errors += [
        ctx.fail(9, ctx.dist / f, "the file is not listed in platforms")
        for f in actual
        if not any(_matches(e, f) for e in entries)
    ]
    errors += [
        ctx.fail(9, ctx.dist / e, "platforms lists a deliverable that dist/ lacks")
        for e in entries
        if not any(_matches(e, f) for f in actual)
    ]
    return errors

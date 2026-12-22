"""Rule 11: the audience documents."""

import os
import re
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse

from repoways.doccheck import usecases
from repoways.doccheck.common import Context
from repoways.markdown import links

TOP_LEVEL = {
    "user": {"README.md", "reference.md", "tutorial.md", "explanation.md"},
    "installer": {"README.md", "reference.md"},
    "developer": {"README.md", "reference.md"},
}
HOW_TO = {
    "installer": {"install", "upgrade", "uninstall"},
    "developer": {"set-up-environment", "protect-the-repository"},
}
VERIFIED = re.compile(r"^Verified by: (.+)$")
NOT_VERIFIED = re.compile(r"^Not verified: \S")


def _permitted(audience: str, relative: PurePosixPath, case_ids: set[str]) -> bool:
    if len(relative.parts) == 1:
        return relative.name in TOP_LEVEL[audience]
    if len(relative.parts) == 2 and relative.parts[0] == "how-to" and relative.suffix == ".md":
        stem = relative.stem
        return stem.startswith("fix-") or stem in HOW_TO.get(audience, case_ids)
    return False


def _closing_line_errors(ctx: Context, path: Path) -> list[str]:
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
    last = lines[-1] if lines else ""
    verified = VERIFIED.match(last)
    if verified:
        names = [n.strip().strip("`") for n in verified.group(1).split(",")]
        missing = [n for n in names if not (ctx.root / n).exists()]
        return [
            ctx.fail(11, path, f"Verified by names a path that does not exist: {n}")
            for n in missing
        ]
    if NOT_VERIFIED.match(last):
        return []
    return [
        ctx.fail(11, path, "the last line is `Verified by: <paths>` or `Not verified: <reason>`")
    ]


def _linked(readme: Path) -> set[Path]:
    found = set()
    for href in links(readme.read_text(encoding="utf-8")):
        parsed = urlparse(href)
        if parsed.path and not parsed.scheme and not parsed.netloc:
            found.add(Path(os.path.normpath(readme.parent / parsed.path)))
    return found


def _audience_errors(ctx: Context, audience: str, case_ids: set[str]) -> list[str]:
    base = ctx.root / "docs" / audience
    files = sorted(p for p in base.rglob("*") if p.is_file())
    if not files:
        return []
    errors = []
    readme = base / "README.md"
    linked = _linked(readme) if readme.is_file() else set()
    if not readme.is_file():
        errors.append(ctx.fail(11, readme, "the audience has documents but no README.md"))
    for path in files:
        relative = PurePosixPath(path.relative_to(base).as_posix())
        if not _permitted(audience, relative, case_ids):
            errors.append(ctx.fail(11, path, "the path is not permitted for this audience"))
            continue
        if path != readme and readme.is_file() and path not in linked:
            errors.append(ctx.fail(11, path, "README.md of the audience does not link to the file"))
        if relative.parts[0] == "how-to" or relative.name == "tutorial.md":
            errors += _closing_line_errors(ctx, path)
    return errors


def check(ctx: Context) -> list[str]:
    """Return the failures of rule 11."""
    case_ids = usecases.ids(ctx)
    return [e for audience in TOP_LEVEL for e in _audience_errors(ctx, audience, case_ids)]

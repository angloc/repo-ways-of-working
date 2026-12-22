"""Rule 3: every relative link, and every fragment, resolves."""

import os
from pathlib import Path
from urllib.parse import unquote, urlparse

from repoways.doccheck.common import Context
from repoways.markdown import anchors, links

AUDIENCES = ("user", "installer", "developer")


def _checked_files(ctx: Context) -> list[Path]:
    docs = ctx.root / "docs"
    files = ctx.markdown_files(ctx.knowledge) + ctx.markdown_files(docs / "decisions")
    files += [p for a in AUDIENCES for p in ctx.markdown_files(docs / a)]
    files += [ctx.root / n for n in ("AGENTS.md", "PROJECT_PLAN.md", "README.md")]
    return sorted(p for p in files if p.is_file())


def _link_errors(
    ctx: Context, path: Path, href: str, anchor_cache: dict[Path, set[str]]
) -> list[str]:
    parsed = urlparse(href)
    if parsed.scheme or parsed.netloc:
        return []
    target = Path(os.path.normpath(path.parent / unquote(parsed.path))) if parsed.path else path
    if not target.exists():
        return [ctx.fail(3, path, f"link does not resolve: {href}")]
    if parsed.fragment and target.is_file() and target.suffix == ".md":
        if target not in anchor_cache:
            anchor_cache[target] = anchors(target.read_text(encoding="utf-8"))
        if parsed.fragment not in anchor_cache[target]:
            return [ctx.fail(3, path, f"fragment matches no heading: {href}")]
    return []


def check(ctx: Context) -> list[str]:
    """Return the failures of rule 3."""
    anchor_cache: dict[Path, set[str]] = {}
    return [
        error
        for path in _checked_files(ctx)
        for href in dict.fromkeys(links(path.read_text(encoding="utf-8")))
        for error in _link_errors(ctx, path, href, anchor_cache)
    ]

"""Markdown parsing: the links and the headings of a document, and the anchors of the headings.

The parser is markdown-it-py. Anchors follow the GitHub rules: lower case, punctuation removed,
spaces turned into hyphens, and a numeric suffix for a repeated heading.

Architecture: docs/knowledge/architecture.md#markdown
"""

import re

from markdown_it import MarkdownIt
from markdown_it.token import Token

_PARSER = MarkdownIt("commonmark")


def _inline_tokens(text: str) -> list[Token]:
    return [t for t in _PARSER.parse(text) if t.type == "inline"]


def links(text: str) -> list[str]:
    """Return the target of each inline link, in document order."""
    found = []
    for inline in _inline_tokens(text):
        for child in inline.children or []:
            if child.type == "link_open":
                found.append(str(child.attrGet("href")))
    return found


def headings(text: str) -> list[tuple[int, str]]:
    """Return the level and the plain text of each heading, in document order."""
    tokens = _PARSER.parse(text)
    found = []
    for index, token in enumerate(tokens):
        if token.type == "heading_open":
            inline = tokens[index + 1]
            plain = "".join(
                c.content for c in inline.children or [] if c.type in ("text", "code_inline")
            )
            found.append((int(token.tag[1]), plain))
    return found


def _slug(heading: str) -> str:
    return re.sub(r"[^\w\- ]", "", heading.lower()).replace(" ", "-")


def anchors(text: str) -> set[str]:
    """Return the anchor of each heading, with the GitHub numeric suffix for repeats."""
    seen: dict[str, int] = {}
    found = set()
    for _, heading in headings(text):
        slug = _slug(heading)
        count = seen.get(slug, 0)
        seen[slug] = count + 1
        found.add(slug if count == 0 else f"{slug}-{count}")
    return found

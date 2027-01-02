"""Markdown parsing: the links of a document. The parser is markdown-it-py.

Architecture: docs/knowledge/architecture.md#packaging
"""

from markdown_it import MarkdownIt

_PARSER = MarkdownIt("commonmark")


def links(text: str) -> list[str]:
    """Return the target of each inline link, in document order."""
    found = []
    for token in _PARSER.parse(text):
        for child in token.children or []:
            if child.type == "link_open":
                found.append(str(child.attrGet("href")))
    return found

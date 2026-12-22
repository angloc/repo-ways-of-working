"""Behaviour of Markdown link, heading and anchor extraction."""

from repoways.markdown import anchors, headings, links

DOC = """# Title

See [a](a.md#frag), [web](https://example.org/x) and ![img](pic.png).

```
[not a link](ignored.md)
```

Inline `[also not](ignored2.md)` code. [second](b.md)

## Heading with `code` and 7. numbers

## Heading with `code` and 7. numbers

### Punctuation: (kept?) a_b
"""


def test_links_lists_inline_links_in_order_and_skips_code():
    assert links(DOC) == ["a.md#frag", "https://example.org/x", "b.md"]


def test_headings_give_level_and_plain_text():
    assert headings(DOC)[0] == (1, "Title")
    assert headings(DOC)[1] == (2, "Heading with code and 7. numbers")


def test_anchors_follow_the_github_rules_including_duplicates():
    found = anchors(DOC)
    assert {
        "title",
        "heading-with-code-and-7-numbers",
        "heading-with-code-and-7-numbers-1",
    } <= found
    assert "punctuation-kept-a_b" in found

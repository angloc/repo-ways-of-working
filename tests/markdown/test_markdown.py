"""Behaviour of Markdown link extraction."""

from repoways.markdown import links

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

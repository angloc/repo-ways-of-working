package markdown

import (
	"slices"
	"testing"
)

const doc = `# Title

See [a](a.md#frag), [web](https://example.org/x) and ![img](pic.png).

` + "```\n[not a link](ignored.md)\n```" + `

Inline ` + "`[also not](ignored2.md)`" + ` code. [second](b.md)

| Table | Cell |
| --- | --- |
| x | [in a table](c.md) |

## Heading with ` + "`code`" + ` and 7. numbers

## Heading with ` + "`code`" + ` and 7. numbers

### Punctuation: (kept?) a_b

### *Emphasis* & [link](d.md) \*escaped\* café
`

func TestLinksInOrderWithoutCodeOrImages(t *testing.T) {
	want := []string{"a.md#frag", "https://example.org/x", "b.md", "c.md", "d.md"}
	if got := Links(doc); !slices.Equal(got, want) {
		t.Errorf("Links = %q, want %q", got, want)
	}
}

func TestLinksIncludeReferencesAndAutolinks(t *testing.T) {
	want := []string{"x.md", "https://example.org"}
	if got := Links("[a][ref] <https://example.org>\n\n[ref]: x.md\n"); !slices.Equal(got, want) {
		t.Errorf("Links = %q, want %q", got, want)
	}
}

func TestHeadingsGiveThePlainText(t *testing.T) {
	want := []string{
		"Title",
		"Heading with code and 7. numbers",
		"Heading with code and 7. numbers",
		"Punctuation: (kept?) a_b",
		"Emphasis & link *escaped* café",
	}
	if got := Headings(doc); !slices.Equal(got, want) {
		t.Errorf("Headings = %q, want %q", got, want)
	}
}

func TestAnchorsFollowTheGitHubRules(t *testing.T) {
	got := Anchors(doc)
	for _, want := range []string{
		"title",
		"heading-with-code-and-7-numbers",
		"heading-with-code-and-7-numbers-1",
		"punctuation-kept-a_b",
		"emphasis--link-escaped-café",
	} {
		if !got[want] {
			t.Errorf("Anchors has no %q: %v", want, got)
		}
	}
}

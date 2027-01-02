// Package markdown reads the links and the headings of a Markdown document.
//
// The package hides the Markdown parser and the rule that turns a heading into an anchor. Anchors
// follow the GitHub rules: lower case, punctuation removed, spaces turned into hyphens, and a numeric
// suffix for a repeated heading.
//
// Architecture: docs/knowledge/architecture.md#markdown
package markdown

import (
	"regexp"
	"strconv"
	"strings"

	"github.com/yuin/goldmark"
	"github.com/yuin/goldmark/ast"
	"github.com/yuin/goldmark/text"
	"github.com/yuin/goldmark/util"
)

var notInAnchor = regexp.MustCompile(`[^\p{L}\p{N}_\- ]`)

// visit calls the function for each node of the document, in document order. The function returns
// false to skip the children of the node.
func visit(source []byte, node ast.Node, enter func(ast.Node) bool) {
	if !enter(node) {
		return
	}
	for child := node.FirstChild(); child != nil; child = child.NextSibling() {
		visit(source, child, enter)
	}
}

func parse(source []byte) ast.Node {
	return goldmark.DefaultParser().Parse(text.NewReader(source))
}

// Links returns the target of each link, in document order.
func Links(document string) []string {
	source := []byte(document)
	var found []string
	visit(source, parse(source), func(node ast.Node) bool {
		switch link := node.(type) {
		case *ast.Link:
			found = append(found, string(link.Destination))
		case *ast.AutoLink:
			found = append(found, string(link.URL(source)))
		}
		return true
	})
	return found
}

func plainText(source []byte, heading ast.Node) string {
	var plain strings.Builder
	visit(source, heading, func(node ast.Node) bool {
		switch part := node.(type) {
		case *ast.Image:
			return false
		case *ast.CodeSpan:
			for child := part.FirstChild(); child != nil; child = child.NextSibling() {
				if code, ok := child.(*ast.Text); ok {
					plain.Write(code.Segment.Value(source))
				}
			}
			return false
		case *ast.Text:
			value := util.UnescapePunctuations(part.Segment.Value(source))
			plain.Write(util.ResolveEntityNames(util.ResolveNumericReferences(value)))
		}
		return true
	})
	return plain.String()
}

// Headings returns the plain text of each heading, in document order.
func Headings(document string) []string {
	source := []byte(document)
	var found []string
	visit(source, parse(source), func(node ast.Node) bool {
		if node.Kind() == ast.KindHeading {
			found = append(found, plainText(source, node))
			return false
		}
		return true
	})
	return found
}

// Anchors returns the anchor of each heading.
func Anchors(document string) map[string]bool {
	seen := map[string]int{}
	found := map[string]bool{}
	for _, heading := range Headings(document) {
		anchor := strings.ReplaceAll(notInAnchor.ReplaceAllString(strings.ToLower(heading), ""), " ", "-")
		count := seen[anchor]
		seen[anchor]++
		if count > 0 {
			anchor += "-" + strconv.Itoa(count)
		}
		found[anchor] = true
	}
	return found
}

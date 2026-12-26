package doccheck

import (
	"net/url"
	"path"
	"strings"

	"github.com/angloc/repo-ways-of-working/internal/markdown"
)

// relativeTarget returns the file that a relative link names and the fragment. The last result is
// false for a link that leaves the repository on purpose, such as a web address.
func relativeTarget(file, href string) (target, fragment string, relative bool) {
	link, err := url.Parse(href)
	if err != nil {
		return "", "", true
	}
	if link.Scheme != "" || link.Host != "" {
		return "", "", false
	}
	switch {
	case link.Path == "":
		target = file
	case !strings.HasPrefix(link.Path, "/"):
		target = path.Join(path.Dir(file), link.Path)
	}
	return target, link.Fragment, true
}

// links applies rule 3.
func (c *checker) links() {
	files := append(c.markdownFiles(knowledgeDir), c.markdownFiles("docs/decisions")...)
	for _, audience := range audienceNames {
		files = append(files, c.markdownFiles("docs/"+audience)...)
	}
	anchors := map[string]map[string]bool{}
	for _, file := range append(files, agentsFile, planFile, "README.md") {
		text, _ := c.read(file)
		for _, href := range markdown.Links(text) {
			target, fragment, relative := relativeTarget(file, href)
			switch {
			case !relative:
			case !c.exists(target):
				c.fail(3, file, "link does not resolve: %s", href)
			case fragment != "" && path.Ext(target) == ".md":
				if anchors[target] == nil {
					document, _ := c.read(target)
					anchors[target] = markdown.Anchors(document)
				}
				if !anchors[target][fragment] {
					c.fail(3, file, "fragment matches no heading: %s", href)
				}
			}
		}
	}
}

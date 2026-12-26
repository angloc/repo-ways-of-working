package doccheck

import (
	"path"
	"regexp"
	"slices"
	"strings"

	"github.com/angloc/repo-ways-of-working/internal/markdown"
)

var (
	audienceNames = []string{"user", "installer", "developer"}
	documents     = map[string][]string{
		"user":      {"README.md", "reference.md", "tutorial.md", "explanation.md"},
		"installer": {"README.md", "reference.md"},
		"developer": {"README.md", "reference.md"},
	}
	howTos = map[string][]string{
		"installer": {"install", "upgrade", "uninstall"},
		"developer": {"set-up-environment", "protect-the-repository"},
	}
	notVerifiedLine = regexp.MustCompile(`^Not verified: \S`)
)

// audiences applies rule 11.
func (c *checker) audiences() {
	for _, audience := range audienceNames {
		c.audience(audience)
	}
}

func (c *checker) audience(audience string) {
	base := "docs/" + audience
	files := c.filesOf(c.repo, base)
	if len(files) == 0 {
		return
	}
	readme := path.Join(base, "README.md")
	text, hasReadme := c.read(readme)
	if !hasReadme {
		c.fail(11, readme, "the audience has documents but no README.md")
	}
	linked := map[string]bool{readme: true}
	for _, href := range markdown.Links(text) {
		if target, _, relative := relativeTarget(readme, href); relative {
			linked[target] = true
		}
	}
	for _, file := range files {
		name := strings.TrimPrefix(file, base+"/")
		if !c.permitted(audience, name) {
			c.fail(11, file, "the path is not permitted for this audience")
			continue
		}
		if hasReadme && !linked[file] {
			c.fail(11, file, "README.md of the audience does not link to the file")
		}
		if name == "tutorial.md" || strings.HasPrefix(name, "how-to/") {
			c.closingLine(file)
		}
	}
}

func (c *checker) permitted(audience, name string) bool {
	howTo, isHowTo := strings.CutPrefix(name, "how-to/")
	if !isHowTo {
		return slices.Contains(documents[audience], name)
	}
	id, isMarkdown := strings.CutSuffix(howTo, ".md")
	if !isMarkdown || strings.Contains(id, "/") {
		return false
	}
	return strings.HasPrefix(id, "fix-") || slices.Contains(howTos[audience], id) || audience == "user" && c.cases[id]
}

// closingLine checks that a document says how its steps are verified.
func (c *checker) closingLine(file string) {
	text, _ := c.read(file)
	all := lines(strings.TrimSpace(text))
	last := all[len(all)-1]
	tests, verified := strings.CutPrefix(last, "Verified by: ")
	switch {
	case verified:
		for _, name := range strings.Split(tests, ",") {
			if name = strings.Trim(name, "` "); !c.exists(name) {
				c.fail(11, file, "Verified by names a path that does not exist: %s", name)
			}
		}
	case !notVerifiedLine.MatchString(last):
		c.fail(11, file, "the last line is `Verified by: <paths>` or `Not verified: <reason>`")
	}
}

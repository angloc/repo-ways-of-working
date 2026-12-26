package doccheck

import (
	"regexp"
	"strings"

	"github.com/angloc/repo-ways-of-working/internal/markdown"
)

var (
	caseHeading = regexp.MustCompile(`(?m)^## (.+)$`)
	caseID      = regexp.MustCompile(`^([a-z]+(?:-[a-z]+)*): \S`)
	caseStatus  = regexp.MustCompile(`(?m)^Status: (.+)$`)
	caseHowTo   = regexp.MustCompile(`(?m)^How-to: (.+)$`)
)

// useCase is one `## <id>: <title>` section of the `use-cases` concept.
type useCase struct {
	file, heading, body string
	id                  string // empty when the heading is not valid
}

func (c *checker) useCaseSections() []useCase {
	var found []useCase
	for _, file := range c.conceptFiles("use-cases") {
		text, _ := c.read(file)
		starts := caseHeading.FindAllStringSubmatchIndex(text, -1)
		for i, at := range starts {
			end := len(text)
			if i+1 < len(starts) {
				end = starts[i+1][0]
			}
			section := useCase{file: file, heading: text[at[2]:at[3]], body: text[at[1]:end]}
			if match := caseID.FindStringSubmatch(section.heading); match != nil {
				section.id = match[1]
			}
			found = append(found, section)
		}
	}
	return found
}

func useCaseIDs(sections []useCase) map[string]bool {
	ids := map[string]bool{}
	for _, section := range sections {
		if section.id != "" {
			ids[section.id] = true
		}
	}
	return ids
}

// firstGroup returns the first group of the first match, without surrounding space.
func firstGroup(pattern *regexp.Regexp, text string) string {
	match := pattern.FindStringSubmatch(text)
	if match == nil {
		return ""
	}
	return strings.TrimSpace(match[1])
}

// useCases applies rule 12.
func (c *checker) useCases(sections []useCase) {
	for _, section := range sections {
		if section.id == "" {
			c.fail(12, section.file, "heading is not `## <id>: <title>`: %s", section.heading)
			continue
		}
		switch firstGroup(caseStatus, section.body) {
		case "not yet built":
		case "delivered":
			expected := "docs/user/how-to/" + section.id + ".md"
			target := ""
			if links := markdown.Links(firstGroup(caseHowTo, section.body)); len(links) > 0 {
				target, _, _ = relativeTarget(section.file, links[0])
			}
			if target != expected || !c.exists(expected) {
				c.fail(12, section.file, "%s: How-to links to the existing %s", section.id, expected)
			}
		default:
			c.fail(12, section.file, "%s: Status is `delivered` or `not yet built`", section.id)
		}
	}
}

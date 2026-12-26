package doccheck

import (
	"path"
	"regexp"
	"slices"
	"strings"

	"github.com/angloc/repo-ways-of-working/internal/markdown"
)

var (
	recordName  = regexp.MustCompile(`^(\d{4})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$`)
	statusLine  = regexp.MustCompile(`(?m)^#{1,6} Status[ \t]*\n+([^\n]+)`)
	statusValue = regexp.MustCompile(`^(?:Proposed|Accepted|Rejected|Withdrawn|Superseded by (\d{4}))$`)
)

// decisions applies rule 7.
func (c *checker) decisions() {
	numbers := map[string]bool{}
	var records []string
	for _, file := range c.markdownFiles("docs/decisions") {
		match := recordName.FindStringSubmatch(path.Base(file))
		if match == nil {
			c.fail(7, file, "file name is not NNNN-slug.md")
			continue
		}
		if numbers[match[1]] {
			c.fail(7, file, "number %s is used more than once", match[1])
		}
		numbers[match[1]] = true
		records = append(records, file)
	}
	for _, file := range records {
		c.record(file, numbers)
	}
}

func (c *checker) record(file string, numbers map[string]bool) {
	text, _ := c.read(file)
	present := markdown.Headings(text)
	for _, section := range []string{"Status", "Context", "Decision", "Consequences"} {
		if !slices.Contains(present, section) {
			c.fail(7, file, "section %s is missing", section)
		}
	}
	line := statusLine.FindStringSubmatch(text)
	if line == nil {
		return
	}
	status := strings.TrimSpace(line[1])
	value := statusValue.FindStringSubmatch(status)
	switch {
	case value == nil:
		c.fail(7, file, "Status is not valid: %s", status)
	case value[1] != "" && !numbers[value[1]]:
		c.fail(7, file, "the superseding record %s does not exist", value[1])
	}
}

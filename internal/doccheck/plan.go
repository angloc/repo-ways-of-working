package doccheck

import (
	"regexp"
	"slices"
	"strings"

	"github.com/angloc/repo-ways-of-working/internal/markdown"
)

var (
	planFields = []string{"Benefit", "Deliver", "Docs", "Use cases", "Publishes", "Acceptance", "Read first"}
	fieldLine  = regexp.MustCompile(`^(` + strings.Join(planFields, "|") + `):[ \t]*(.*)$`)
	increment  = regexp.MustCompile(`^## \S+: .+$`)
	docsEntry  = regexp.MustCompile(`^(add|change) (\S+)$`)
	separators = regexp.MustCompile(`[\s,]+`)
)

type planSection struct {
	heading string
	fields  map[string]string
}

// planSections returns each level-2 section with its fields. A field runs until the next field.
func planSections(text string) []planSection {
	var found []planSection
	field := ""
	for _, line := range lines(text) {
		if strings.HasPrefix(line, "## ") {
			found = append(found, planSection{line, map[string]string{}})
			field = ""
			continue
		}
		if len(found) == 0 {
			continue
		}
		fields := found[len(found)-1].fields
		if match := fieldLine.FindStringSubmatch(line); match != nil {
			field = match[1]
			fields[field] = match[2]
		} else if field != "" {
			fields[field] += "\n" + line
		}
	}
	return found
}

// docsEntries returns the entries of a `Docs:` field, and nothing for `none`.
func docsEntries(value string) []string {
	var found []string
	for _, part := range strings.FieldsFunc(value, func(r rune) bool { return r == ',' || r == '\n' }) {
		part = strings.TrimSpace(part)
		part = strings.TrimPrefix(strings.TrimPrefix(part, "* "), "- ")
		if part = strings.Trim(part, "` "); part != "" {
			found = append(found, part)
		}
	}
	if slices.Equal(found, []string{"none"}) {
		return nil
	}
	return found
}

// plan applies rule 5.
func (c *checker) plan() {
	text, ok := c.read(planFile)
	if !ok {
		c.fail(5, planFile, "PROJECT_PLAN.md is missing")
		return
	}
	added := map[string]bool{}
	for _, section := range planSections(text) {
		switch {
		case section.heading == "## Deferred":
		case increment.MatchString(section.heading):
			c.increment(section, added)
		default:
			c.fail(5, planFile, "section is neither `## <id>: <title>` nor `## Deferred`: %s", section.heading)
		}
	}
}

// increment checks one increment and records the documents that the increment adds.
func (c *checker) increment(section planSection, added map[string]bool) {
	for _, field := range planFields {
		if strings.TrimSpace(section.fields[field]) == "" {
			c.fail(5, planFile, "%s: %s is missing or empty", section.heading, field)
		}
	}
	first := section.fields["Read first"]
	if strings.TrimSpace(first) != "" && len(markdown.Links(first)) == 0 {
		c.fail(5, planFile, "%s: Read first has no link", section.heading)
	}
	var adds []string
	for _, entry := range docsEntries(section.fields["Docs"]) {
		match := docsEntry.FindStringSubmatch(entry)
		switch {
		case match == nil:
			c.fail(5, planFile, "%s: Docs entry is `none`, `add <path>` or `change <path>`: %s", section.heading, entry)
		case match[1] == "add":
			adds = append(adds, match[2])
		case !added[match[2]] && !c.exists(match[2]):
			c.fail(5, planFile, "%s: Docs changes a path that does not exist: %s", section.heading, match[2])
		}
	}
	for _, name := range adds {
		added[name] = true
	}
	cases := strings.Trim(separators.ReplaceAllString(strings.ReplaceAll(section.fields["Use cases"], "`", ""), " "), " ")
	if cases == "none" {
		return
	}
	for _, id := range strings.Fields(cases) {
		if !c.cases[id] {
			c.fail(5, planFile, "%s: unknown use case id: %s", section.heading, id)
		}
	}
}

package doccheck

import (
	"io/fs"
	"maps"
	"path"
	"regexp"
	"slices"
	"strings"

	"go.yaml.in/yaml/v3"

	"github.com/angloc/repo-ways-of-working/internal/markdown"
)

const (
	knowledgeCap = 20_480
	agentsCap    = 12_288
	logFile      = "log.md"
)

var (
	year       = regexp.MustCompile(`\b(19|20)\d{2}\b`)
	indexEntry = regexp.MustCompile(`^\* \[[^\]]+\]\(([^)\s]+)\) - \S`)
)

// parseFrontmatter returns whether the text opens with frontmatter, the mapping and a problem.
func parseFrontmatter(text string) (present bool, data map[string]any, problem string) {
	if !strings.HasPrefix(text, "---\n") {
		return false, nil, ""
	}
	body, _, closed := strings.Cut(text[len("---"):], "\n---\n")
	if !closed {
		body, closed = strings.CutSuffix(text[len("---"):], "\n---")
	}
	if !closed {
		return true, nil, "frontmatter is not closed"
	}
	var parsed any
	if err := yaml.Unmarshal([]byte(body), &parsed); err != nil {
		return true, nil, "frontmatter is not valid YAML"
	}
	data, ok := parsed.(map[string]any)
	if !ok {
		return true, nil, "frontmatter is not a mapping"
	}
	return true, data, ""
}

// frontmatter applies rule 1.
func (c *checker) frontmatter() {
	for _, file := range c.markdownFiles(knowledgeDir) {
		text, _ := c.read(file)
		switch path.Base(file) {
		case logFile:
			c.fail(1, file, "log.md is not allowed")
		case indexFile:
			c.indexFrontmatter(file, text)
		default:
			c.conceptFrontmatter(file, text)
		}
	}
}

func (c *checker) indexFrontmatter(file, text string) {
	present, data, problem := parseFrontmatter(text)
	switch {
	case path.Dir(file) != knowledgeDir:
		if present {
			c.fail(1, file, "an index has no frontmatter")
		}
	case problem != "":
		c.fail(1, file, "%s", problem)
	case !maps.Equal(data, map[string]any{"okf_version": "0.2"}):
		c.fail(1, file, `the root index has only okf_version: "0.2"`)
	}
}

func (c *checker) conceptFrontmatter(file, text string) {
	present, data, problem := parseFrontmatter(text)
	if !present {
		problem = "a concept opens with frontmatter"
	}
	if problem != "" {
		c.fail(1, file, "%s", problem)
		return
	}
	for _, key := range []string{"type", "title", "description"} {
		value, _ := data[key].(string)
		if strings.TrimSpace(value) == "" {
			c.fail(1, file, "%s must be a non-empty string", key)
		}
	}
	if description, _ := data["description"].(string); strings.Contains(strings.TrimSpace(description), "\n") {
		c.fail(1, file, "description must be one line")
	}
	if tags, found := data["tags"]; found && !isListOfStrings(tags) {
		c.fail(1, file, "tags must be a list of strings")
	}
	if _, found := data["timestamp"]; found {
		c.fail(1, file, "timestamp is not allowed; Git holds dates")
	}
}

func isListOfStrings(value any) bool {
	list, ok := value.([]any)
	return ok && !slices.ContainsFunc(list, func(item any) bool {
		_, isString := item.(string)
		return !isString
	})
}

// indexes applies rule 2 to each directory of the knowledge base.
func (c *checker) indexes() {
	c.noteError(fs.WalkDir(c.repo, knowledgeDir, func(name string, entry fs.DirEntry, err error) error {
		if err == nil && entry.IsDir() {
			c.index(name)
		}
		return err
	}))
}

func (c *checker) index(dir string) {
	file := path.Join(dir, indexFile)
	text, ok := c.read(file)
	if !ok {
		c.fail(2, dir, "the directory has no index.md")
		return
	}
	listed := map[string]bool{}
	for _, line := range lines(text) {
		if !strings.HasPrefix(line, "* [") {
			continue
		}
		entry := indexEntry.FindStringSubmatch(line)
		if entry == nil {
			c.fail(2, file, "entry is not `* [Title](file.md) - description`: %s", line)
			continue
		}
		listed[entry[1]] = true
		if !c.exists(path.Join(dir, entry[1])) {
			c.fail(2, file, "entry does not resolve: %s", entry[1])
		}
	}
	entries, err := fs.ReadDir(c.repo, dir)
	c.noteError(err)
	for _, entry := range entries {
		name := entry.Name()
		if entry.IsDir() {
			name = path.Join(name, indexFile)
		} else if path.Ext(name) != ".md" || name == indexFile || name == logFile {
			continue
		}
		if !listed[name] {
			c.fail(2, file, "%s is not listed", name)
		}
	}
}

// sizes applies rule 4.
func (c *checker) sizes() {
	for _, file := range c.filesOf(c.repo, knowledgeDir) {
		c.size(file, knowledgeCap)
	}
	c.size(agentsFile, agentsCap)
}

func (c *checker) size(file string, limit int) {
	if text, _ := c.read(file); len(text) > limit {
		c.fail(4, file, "larger than %d bytes", limit)
	}
}

// headingYears applies rule 6.
func (c *checker) headingYears() {
	for _, file := range c.markdownFiles(knowledgeDir) {
		text, _ := c.read(file)
		for _, heading := range markdown.Headings(text) {
			if year.MatchString(heading) {
				c.fail(6, file, "heading contains a year: %s", heading)
			}
		}
	}
}

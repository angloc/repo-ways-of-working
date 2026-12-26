package doccheck

import (
	"maps"
	"path"
	"regexp"
	"slices"
	"strings"
)

var (
	contentLine  = regexp.MustCompile(`(?m)^Content:[ \t]*(.*)$`)
	languageType = regexp.MustCompile(`^code:([a-z]+)$`)
)

// elements are what one content type adds. A path in allowed may come later than the type.
type elements struct {
	policy, concepts, paths, allowed []string
}

// The table of policy/content.md, as data.
var (
	baseSet = elements{
		policy:   []string{"bash", "ci", "content", "docs", "knowledge", "pull-request"},
		concepts: []string{"open-questions"},
	}
	codeConcepts = []string{"architecture", "tech-stack"}
	contentTypes = map[string]elements{
		"product": {concepts: []string{"use-cases"}, allowed: []string{"docs/user"}},
		"release": {
			policy:   []string{"release"},
			concepts: []string{"platforms"},
			paths:    []string{".github/workflows/release.yml"},
		},
		"install":    {allowed: []string{"docs/installer"}},
		"skill":      {policy: []string{"skills"}, paths: []string{"skills"}},
		"pages":      {policy: []string{"web"}},
		"analysis":   {policy: []string{"rap"}},
		"experiment": {policy: []string{"research"}},
	}
	typeNeeds = map[string]string{"install": "product", "experiment": "analysis"}
)

func elementsOf(name string) (elements, bool) {
	if language := languageType.FindStringSubmatch(name); language != nil {
		return elements{policy: language[1:], concepts: codeConcepts}, true
	}
	found, ok := contentTypes[name]
	return found, ok
}

// declaredTypes returns the content types of AGENTS.md, and false when the declaration is not valid.
func (c *checker) declaredTypes() ([]string, bool) {
	text, _ := c.read(agentsFile)
	found := contentLine.FindAllStringSubmatch(text, -1)
	if len(found) != 1 {
		c.fail(15, agentsFile, "has one line `Content: <types>` or `Content: none`")
		return nil, false
	}
	declaration := strings.TrimSpace(found[0][1])
	if declaration == "none" {
		return nil, true
	}
	valid := true
	problem := func(format string, args ...any) {
		c.fail(15, agentsFile, format, args...)
		valid = false
	}
	var names []string
	for _, name := range strings.Split(declaration, ",") {
		name = strings.TrimSpace(name)
		if _, ok := elementsOf(name); !ok {
			problem("unknown content type: %q", name)
		}
		if slices.Contains(names, name) {
			problem("%s is declared twice", name)
		}
		names = append(names, name)
	}
	for _, name := range names {
		if other := typeNeeds[name]; other != "" && !slices.Contains(names, other) {
			problem("%s needs %s", name, other)
		}
	}
	return names, valid
}

type pathSet map[string]bool

func (s pathSet) add(names []string, form func(string) string) {
	for _, name := range names {
		s[form(name)] = true
	}
}

// compare reports each required path that is absent and each present path that nothing requires.
func (c *checker) compare(rule int, required, allowed, present pathSet) {
	for _, name := range slices.Sorted(maps.Keys(required)) {
		if !present[name] {
			c.fail(rule, name, "a declared content type or the base set requires this")
		}
	}
	for _, name := range slices.Sorted(maps.Keys(present)) {
		if !required[name] && !allowed[name] {
			c.fail(rule, name, "no declared content type requires this")
		}
	}
}

// contentTypes applies rules 8 and 15.
func (c *checker) contentTypes() {
	names, ok := c.declaredTypes()
	if !ok {
		return
	}
	asIs := func(name string) string { return name }
	asPolicy := func(name string) string { return policyDir + "/" + name + ".md" }
	asConcept := func(name string) string { return knowledgeDir + "/" + name }

	policy, concepts, paths, allowed := pathSet{}, pathSet{}, pathSet{}, pathSet{}
	declare := func(e elements) {
		policy.add(e.policy, asPolicy)
		concepts.add(e.concepts, asConcept)
		paths.add(e.paths, asIs)
		allowed.add(e.allowed, asIs)
	}
	declare(baseSet)
	for _, name := range names {
		found, _ := elementsOf(name)
		declare(found)
	}

	presentConcepts, presentPaths, presentPolicy := pathSet{}, pathSet{}, pathSet{}
	known := []elements{baseSet, {concepts: codeConcepts}}
	for _, e := range append(known, slices.Collect(maps.Values(contentTypes))...) {
		for _, name := range e.concepts {
			if concept := asConcept(name); c.exists(concept) || c.exists(concept+".md") {
				presentConcepts[concept] = true
			}
		}
		for _, name := range append(slices.Clone(e.paths), e.allowed...) {
			if c.exists(name) {
				presentPaths[name] = true
			}
		}
	}
	for _, file := range c.markdownFiles(policyDir) {
		presentPolicy[path.Clean(file)] = true
	}
	c.compare(8, concepts, pathSet{}, presentConcepts)
	c.compare(15, policy, pathSet{}, presentPolicy)
	c.compare(15, paths, allowed, presentPaths)
}

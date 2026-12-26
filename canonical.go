// Package waysofworking holds the canonical text of the way of working.
//
// The package hides where the skill keeps each file that a repository installs verbatim. The text
// is embedded at build time, so a build of the documentation check knows the text of one edition.
//
// Architecture: docs/knowledge/architecture.md#canonical
package waysofworking

import (
	"embed"
	"regexp"
	"strings"
)

//go:embed skills/repo-way-of-working/references
//go:embed skills/repo-way-of-working/assets/templates/protect-repository.sh
var skill embed.FS

const (
	policy     = "skills/repo-way-of-working/references/policy.md"
	addons     = "skills/repo-way-of-working/references/addons/"
	profiles   = "skills/repo-way-of-working/references/profiles/"
	settings   = "skills/repo-way-of-working/assets/templates/protect-repository.sh"
	policyRoot = "policy/"
)

var editionLine = regexp.MustCompile(`\AWay-of-working edition: (\S+)\n`)

// Installed returns the canonical content of a file that a repository installs verbatim. The name is
// the path in the repository. The second result is false when the way of working has no such file.
func Installed(name string) ([]byte, bool) {
	var sources []string
	switch {
	case name == "POLICY.md":
		sources = []string{policy}
	case name == "scripts/protect-repository.sh":
		sources = []string{settings}
	case strings.HasPrefix(name, policyRoot):
		file := strings.TrimPrefix(name, policyRoot)
		sources = []string{addons + file, profiles + file}
	}
	for _, source := range sources {
		if content, err := skill.ReadFile(source); err == nil {
			return content, true
		}
	}
	return nil, false
}

// Edition returns the edition of the embedded text.
func Edition() string {
	content, _ := Installed("POLICY.md")
	match := editionLine.FindSubmatch(content)
	if match == nil {
		return ""
	}
	return string(match[1])
}

package doccheck

import (
	"path"
	"regexp"
	"strings"

	waysofworking "github.com/angloc/repo-ways-of-working"
)

const (
	policyFile     = "POLICY.md"
	policyDir      = "policy"
	settingsScript = "scripts/protect-repository.sh"
	codeowners     = ".github/CODEOWNERS"
)

const (
	number     = `(?:0|[1-9]\d*)`
	identifier = `(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)`
	semver     = number + `\.` + number + `\.` + number +
		`(?:-` + identifier + `(?:\.` + identifier + `)*)?(?:\+[0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*)?`
)

var (
	editionLine      = regexp.MustCompile(`\AWay-of-working edition: (` + semver + `)(?:\n|\z)`)
	releaseCandidate = regexp.MustCompile(`-rc\.[1-9]\d*$`)
	protected        = []string{"/POLICY.md", "/policy/", "/AGENTS.md", "/Makefile", "/.github/"}
	rulesets         = []string{".github/rulesets/default-branch.json", ".github/rulesets/tags.json"}
)

// withoutEdition removes the first line, which shows the full tag in a release candidate.
func withoutEdition(text string) string {
	_, rest, _ := strings.Cut(text, "\n")
	return rest
}

// installedPolicy applies rules 10 and 13. A repository at another edition gets one finding: the
// text of this edition says nothing about the files of the other edition.
func (c *checker) installedPolicy() {
	policy, ok := c.read(policyFile)
	if !ok {
		c.fail(13, policyFile, "POLICY.md is missing")
		return
	}
	line := editionLine.FindStringSubmatch(policy)
	if line == nil {
		c.fail(13, policyFile, "the first line is `Way-of-working edition: <SemVer>`")
		return
	}
	if edition := waysofworking.Edition(); releaseCandidate.ReplaceAllString(line[1], "") != edition {
		c.fail(13, policyFile, "the edition is %s, and this doccheck checks edition %s: use the doccheck of the edition", line[1], edition)
		return
	}
	canonical, _ := waysofworking.Installed(policyFile)
	if withoutEdition(policy) != withoutEdition(string(canonical)) {
		c.fail(10, policyFile, "the text differs from the text of the edition")
	}
	for _, file := range append(c.markdownFiles(policyDir), settingsScript) {
		c.installedCopy(file)
	}
}

func (c *checker) installedCopy(file string) {
	canonical, known := waysofworking.Installed(path.Clean(file))
	text, found := c.read(file)
	switch {
	case !known:
		c.fail(10, file, "the way of working has no such file")
	case !found:
		c.fail(10, file, "the file is missing")
	case text != string(canonical):
		c.fail(10, file, "the text differs from the text of the edition")
	}
}

// controls applies rule 14.
func (c *checker) controls() {
	text, ok := c.read(codeowners)
	if !ok {
		c.fail(14, codeowners, "CODEOWNERS is missing")
	} else {
		owned := ownedPatterns(text)
		for _, pattern := range protected {
			if !owned[pattern] {
				c.fail(14, codeowners, "no owner for %s", pattern)
			}
		}
	}
	for _, file := range rulesets {
		if !c.exists(file) {
			c.fail(14, file, "the ruleset definition is missing")
		}
	}
}

// ownedPatterns returns the patterns that have an owner. The last line for a pattern decides.
func ownedPatterns(text string) map[string]bool {
	owned := map[string]bool{}
	for _, line := range lines(text) {
		rule, _, _ := strings.Cut(line, "#")
		if fields := strings.Fields(rule); len(fields) > 0 {
			owned[fields[0]] = strings.Contains(strings.Join(fields[1:], " "), "@")
		}
	}
	return owned
}

package doccheck

import (
	"fmt"
	"io/fs"
	"maps"
	"slices"
	"strconv"
	"strings"
	"testing"
	"testing/fstest"

	waysofworking "github.com/angloc/repo-ways-of-working"
)

const content = "Content: code:python, product"

// tree is a repository in memory that one test changes.
type tree struct {
	t     *testing.T
	files fstest.MapFS
}

func concept(kind, title string) string {
	return fmt.Sprintf("---\ntype: %s\ntitle: %s\ndescription: %s of the demonstration.\n---\n\n# %s\n\n## tagcheck\n\nText.\n",
		kind, title, title, title)
}

// valid returns a new repository that breaks no rule.
func valid(t *testing.T) *tree {
	t.Helper()
	r := &tree{t: t, files: fstest.MapFS{}}
	for name, text := range map[string]string{
		"AGENTS.md":                            "# Agent rules\n\nRead POLICY.md.\n\n" + content + "\n",
		"README.md":                            "# Demo\n",
		".github/CODEOWNERS":                   "/POLICY.md @owner\n/policy/ @owner\n/AGENTS.md @owner\n/Makefile @owner\n/.github/ @owner\n",
		".github/rulesets/default-branch.json": "{}\n",
		".github/rulesets/tags.json":           "{}\n",
		"PROJECT_PLAN.md": "# Project plan\n\n## first-release: First release\n" +
			"Benefit: Users can install the skill.\nDeliver: The release.\n" +
			"Docs: add docs/user/README.md\nUse cases: install-skill\nPublishes: none\n" +
			"Acceptance: The release exists.\n" +
			"Read first: [Architecture](docs/knowledge/architecture.md)\n\n" +
			"## Deferred\n\n* Nothing.\n",
		"docs/knowledge/index.md": "---\nokf_version: \"0.2\"\n---\n\n# Knowledge base\n\n" +
			"* [Architecture](architecture.md) - How the parts fit together.\n" +
			"* [Open questions](open-questions.md) - Unresolved questions.\n" +
			"* [Tech stack](tech-stack.md) - Tools chosen.\n" +
			"* [Use cases](use-cases.md) - What users do.\n",
		"docs/knowledge/architecture.md":   concept("architecture", "Architecture"),
		"docs/knowledge/open-questions.md": concept("open-questions", "Open questions"),
		"docs/knowledge/tech-stack.md":     concept("reference", "Tech stack"),
		"docs/knowledge/use-cases.md": "---\ntype: use-cases\ntitle: Use cases\ndescription: What users do.\n---\n\n" +
			"# Use cases\n\n## install-skill: Install the skill\n\nA user installs the skill.\n\n" +
			"Motivation: The skill cannot be used before it is installed.\n\nStatus: not yet built\n",
		"docs/decisions/0001-demo.md": record("0001"),
	} {
		r.put(name, text)
	}
	r.install("POLICY.md", "scripts/protect-repository.sh")
	for _, name := range []string{"bash", "ci", "content", "docs", "knowledge", "pull-request", "python"} {
		r.install("policy/" + name + ".md")
	}
	return r
}

func record(number string) string {
	return "# " + number + ": Demo\n\n## Status\n\nAccepted\n\n## Context\n\nWhy.\n\n## Decision\n\nWhat.\n\n## Consequences\n\nProject-wide.\n"
}

// install copies canonical files into the repository.
func (r *tree) install(names ...string) {
	r.t.Helper()
	for _, name := range names {
		text, ok := waysofworking.Installed(name)
		if !ok {
			r.t.Fatalf("the way of working has no %s", name)
		}
		r.put(name, string(text))
	}
}

func (r *tree) put(name, text string) {
	r.files[name] = &fstest.MapFile{Data: []byte(text)}
}

func (r *tree) remove(names ...string) {
	r.t.Helper()
	for _, name := range names {
		if _, ok := r.files[name]; !ok {
			r.t.Fatalf("%s does not exist", name)
		}
		delete(r.files, name)
	}
}

// edit replaces the first occurrence of a text that must be present.
func (r *tree) edit(name, before, after string) {
	r.t.Helper()
	text := string(r.files[name].Data)
	if !strings.Contains(text, before) {
		r.t.Fatalf("%q is not in %s", before, name)
	}
	r.put(name, strings.Replace(text, before, after, 1))
}

func (r *tree) add(name, text string) {
	r.put(name, string(r.files[name].Data)+text)
}

func (r *tree) declare(types string) {
	r.t.Helper()
	r.edit("AGENTS.md", content, "Content: "+types)
}

// release declares `release`, with a `platforms` concept and a matching `dist/`.
func (r *tree) release() {
	r.t.Helper()
	r.declare("code:python, product, release")
	r.install("policy/release.md")
	r.put(".github/workflows/release.yml", "name: release\n")
	r.put("docs/knowledge/platforms.md", strings.Replace(concept("reference", "Platforms"),
		"## tagcheck\n\nText.",
		"## All platforms\n\n* `demo_<version>.zip` - The package.\n* `site/` - The site.\n\nTested by: the `test` CI job.", 1))
	r.edit("docs/knowledge/index.md", "* [Tech stack]", "* [Platforms](platforms.md) - Deliverables.\n* [Tech stack]")
	for _, name := range []string{"demo_1.0.0.zip", "SHA256SUMS", "site/a.html", "site/b/c.html"} {
		r.put("dist/"+name, "x\n")
	}
}

// userDocs adds a user audience with one delivered use case.
func (r *tree) userDocs() {
	r.t.Helper()
	r.put("docs/user/README.md", "# User\n\n* [Reference](reference.md) - Look up.\n* [Install](how-to/install-skill.md) - Install.\n")
	r.put("docs/user/reference.md", "# Reference\n")
	r.put("docs/user/how-to/install-skill.md", "# Install the skill\n\n1. Do it.\n"+notVerified)
	r.edit("docs/knowledge/use-cases.md", "Status: not yet built", "Status: delivered\n\nHow-to: [Install](../user/how-to/install-skill.md)")
}

const notVerified = "\nNot verified: needs a chat platform.\n"

func (r *tree) check(version string) []string {
	r.t.Helper()
	dist, err := fs.Sub(r.files, "dist")
	if err != nil {
		r.t.Fatal(err)
	}
	found, err := Check(r.files, dist, version)
	if err != nil {
		r.t.Fatal(err)
	}
	return found
}

// rules returns the numbers of the rules that fail, in order.
func rules(t *testing.T, found []string) []int {
	t.Helper()
	set := map[int]bool{}
	for _, line := range found {
		number, err := strconv.Atoi(strings.TrimPrefix(strings.SplitN(line, ":", 2)[0], "rule "))
		if err != nil {
			t.Fatalf("not a finding: %q", line)
		}
		set[number] = true
	}
	return slices.Sorted(maps.Keys(set))
}

func (r *tree) wantClean() {
	r.t.Helper()
	if found := r.check("1.0.0"); len(found) != 0 {
		r.t.Errorf("unexpected findings:\n%s", strings.Join(found, "\n"))
	}
}

// wantRule checks that the rule fails. Other rules may fail as well.
func (r *tree) wantRule(rule int) {
	r.t.Helper()
	found := r.check("1.0.0")
	if !slices.Contains(rules(r.t, found), rule) {
		r.t.Errorf("rule %d does not fail. Findings:\n%s", rule, strings.Join(found, "\n"))
	}
}

// wantOnly checks that the rule fails and that no other rule fails.
func (r *tree) wantOnly(rule int) {
	r.t.Helper()
	found := r.check("1.0.0")
	if !slices.Equal(rules(r.t, found), []int{rule}) {
		r.t.Errorf("want only rule %d. Findings:\n%s", rule, strings.Join(found, "\n"))
	}
}

// wantFinding checks that one finding starts with the first text and contains the second text.
func (r *tree) wantFinding(start, part string) {
	r.t.Helper()
	found := r.check("1.0.0")
	if !slices.ContainsFunc(found, func(f string) bool {
		return strings.HasPrefix(f, start) && strings.Contains(f, part)
	}) {
		r.t.Errorf("no finding %q ... %q. Findings:\n%s", start, part, strings.Join(found, "\n"))
	}
}

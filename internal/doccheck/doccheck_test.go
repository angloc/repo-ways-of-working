package doccheck

import (
	"errors"
	"io/fs"
	"slices"
	"strings"
	"testing"
	"testing/fstest"

	waysofworking "github.com/angloc/repo-ways-of-working"
)

func TestValidRepositoryPasses(t *testing.T) { valid(t).wantClean() }

func TestFindingsAreOrderedByRule(t *testing.T) {
	r := valid(t)
	r.add("README.md", "\n[x](missing.md)\n")
	r.remove(".github/CODEOWNERS", "docs/knowledge/use-cases.md")
	numbers := make([]int, 0)
	for _, line := range r.check("1.0.0") {
		numbers = append(numbers, rules(t, []string{line})...)
	}
	if !slices.IsSorted(numbers) || len(numbers) < 3 {
		t.Errorf("rule numbers = %v", numbers)
	}
}

type unreadable struct{ fstest.MapFS }

func (u unreadable) Open(name string) (fs.File, error) {
	if name == "README.md" {
		return nil, fs.ErrPermission
	}
	return u.MapFS.Open(name)
}

func (u unreadable) ReadFile(name string) ([]byte, error) {
	if name == "README.md" {
		return nil, fs.ErrPermission
	}
	return u.MapFS.ReadFile(name)
}

func TestUnreadableFileIsAnError(t *testing.T) {
	_, err := Check(unreadable{valid(t).files}, fstest.MapFS{}, "1.0.0")
	if !errors.Is(err, fs.ErrPermission) {
		t.Errorf("err = %v", err)
	}
}

const techStack = "docs/knowledge/tech-stack.md"
const front = "---\ntype: reference\ntitle: Tech stack\ndescription: Tech stack of the demonstration.\n---\n"

func TestRule1ConceptFrontmatter(t *testing.T) {
	for name, after := range map[string]string{
		"no frontmatter":        "# Tech stack\n",
		"not closed":            "---\ntype: reference\n",
		"bad yaml":              "---\ntype: [unclosed\n---\n",
		"no description":        "---\ntype: reference\ntitle: Tech stack\n---\n",
		"empty title":           strings.Replace(front, "title: Tech stack", "title: ''", 1),
		"type not a string":     strings.Replace(front, "type: reference", "type: 3", 1),
		"multiline description": strings.Replace(front, "description: Tech stack of the demonstration.", "description: |\n  a\n  b", 1),
		"tags not a list":       strings.Replace(front, "---\ntype", "---\ntags: one\ntype", 1),
		"tags not strings":      strings.Replace(front, "---\ntype", "---\ntags: [1]\ntype", 1),
		"timestamp":             strings.Replace(front, "---\ntype", "---\ntimestamp: x\ntype", 1),
		"not a mapping":         "- a\n- b\n",
		"list in frontmatter":   "---\n- a\n---\n",
	} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.edit(techStack, front, after)
			r.wantRule(1)
		})
	}
}

func TestRule1AcceptsAListOfTags(t *testing.T) {
	r := valid(t)
	r.edit(techStack, "---\ntype", "---\ntags: [a, b]\ntype")
	r.wantClean()
}

func TestRule1RootIndexFrontmatter(t *testing.T) {
	for name, after := range map[string]string{
		"wrong version":       "---\nokf_version: \"0.1\"\n---\n",
		"number not a string": "---\nokf_version: 0.2\n---\n",
		"extra key":           "---\nokf_version: \"0.2\"\ntitle: x\n---\n",
		"missing":             "",
		"not a mapping":       "---\n- a\n---\n",
		"bad yaml":            "---\n[\n---\n",
	} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.edit("docs/knowledge/index.md", "---\nokf_version: \"0.2\"\n---\n", after)
			r.wantRule(1)
		})
	}
}

const topicEntry = "* [Topic](topic/index.md) - A topic.\n* [Use"

func TestRule1OtherIndexHasNoFrontmatter(t *testing.T) {
	r := valid(t)
	r.put("docs/knowledge/topic/index.md", "---\ntitle: x\n---\n")
	r.edit("docs/knowledge/index.md", "* [Use", topicEntry)
	r.wantOnly(1)
}

func TestRule1RejectsALogFile(t *testing.T) {
	r := valid(t)
	r.put("docs/knowledge/log.md", "log\n")
	r.wantOnly(1)
}

func TestRule2Index(t *testing.T) {
	extra := strings.ReplaceAll(front, "Tech stack", "Extra") + "\n# Extra\n"
	for name, change := range map[string]func(*tree){
		"unlisted concept":        func(r *tree) { r.put("docs/knowledge/extra.md", extra) },
		"unlisted subdirectory":   func(r *tree) { r.put("docs/knowledge/topic/index.md", "# Topic\n") },
		"directory without index": func(r *tree) { r.put("docs/knowledge/topic/deep.md", extra) },
		"entry does not resolve": func(r *tree) {
			r.edit("docs/knowledge/index.md", "* [Use", "* [Gone](gone.md) - Missing.\n* [Use")
		},
		"malformed entry": func(r *tree) {
			r.edit("docs/knowledge/index.md", "* [Use", "* [No description](architecture.md)\n* [Use")
		},
	} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			change(r)
			r.wantRule(2)
		})
	}
}

func TestRule2ListedSubdirectoryPasses(t *testing.T) {
	r := valid(t)
	r.put("docs/knowledge/topic/index.md", "# Topic\n\n* [Deep](deep.md) - Deep concept.\n")
	r.put("docs/knowledge/topic/deep.md", strings.ReplaceAll(front, "Tech stack", "Deep")+"\n# Deep\n")
	r.edit("docs/knowledge/index.md", "* [Use", topicEntry)
	r.wantClean()
}

func TestRule3BrokenLinkInEachCheckedDocument(t *testing.T) {
	for _, name := range []string{"README.md", "AGENTS.md", "PROJECT_PLAN.md", "docs/decisions/0001-demo.md", techStack} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.add(name, "\n[x](missing.md)\n")
			r.wantOnly(3)
		})
	}
}

func TestRule3BrokenTargets(t *testing.T) {
	for _, target := range []string{"docs/knowledge/architecture.md#nope", "#nope", "../outside.md", "/README.md", "%zz.md"} {
		t.Run(target, func(t *testing.T) {
			r := valid(t)
			r.add("README.md", "\n[x]("+target+")\n")
			r.wantOnly(3)
		})
	}
}

func TestRule3ValidAndIgnoredLinks(t *testing.T) {
	r := valid(t)
	r.put("src/a b.txt", "x\n")
	r.put("wip/notes.md", "[x](missing.md)\n")
	r.add("README.md", "\n# Top\n\n[a](docs/knowledge/architecture.md#tagcheck) [b](#top) [c](src/) [d](src/a%20b.txt) "+
		"[w](https://example.org/x) [m](mailto:a@b.c)\n\n```\n[x](missing.md)\n```\n")
	r.wantClean()
}

func TestRule3AudienceDocumentsAreChecked(t *testing.T) {
	r := valid(t)
	r.put("docs/developer/README.md", "# Developer\n\n[x](missing.md)\n")
	r.wantOnly(3)
}

func TestRule4SizeCaps(t *testing.T) {
	for name, size := range map[string]int{techStack: 20_480, "AGENTS.md": 12_288} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.add(name, strings.Repeat("x", size-len(r.files[name].Data)-1)+"\n")
			r.wantClean()
			r.add(name, "x")
			r.wantOnly(4)
		})
	}
}

func TestRule5MissingField(t *testing.T) {
	for _, line := range []string{
		"Benefit: Users can install the skill.\n", "Deliver: The release.\n", "Docs: add docs/user/README.md\n",
		"Use cases: install-skill\n", "Publishes: none\n", "Acceptance: The release exists.\n",
		"Read first: [Architecture](docs/knowledge/architecture.md)\n",
	} {
		t.Run(line, func(t *testing.T) {
			r := valid(t)
			r.edit("PROJECT_PLAN.md", line, "")
			r.wantOnly(5)
		})
	}
}

const secondIncrement = "## second: Second\nBenefit: b\nDeliver: d\nDocs: DOCS\nUse cases: none\nPublishes: none\nAcceptance: a\n" +
	"Read first: [Architecture](docs/knowledge/architecture.md)\n\n## Deferred"

func TestRule5Plan(t *testing.T) {
	const docs = "add docs/user/README.md"
	for name, c := range map[string]struct {
		before, after string
		clean         bool
	}{
		"read first without a link":  {"[Architecture](docs/knowledge/architecture.md)", "the architecture", false},
		"values over several lines":  {"Deliver: The release.\n", "Deliver:\n* one\n* two\n", true},
		"docs verb":                  {docs, "edit docs/user/README.md", false},
		"docs without a path":        {docs, "add", false},
		"docs with two paths":        {docs, "add a b", false},
		"docs none and a path":       {docs, "none, add x.md", false},
		"change of a missing path":   {docs, "change docs/user/README.md", false},
		"change of an existing path": {docs, "change README.md", true},
		"change of an earlier add":   {"## Deferred", strings.Replace(secondIncrement, "DOCS", "change docs/user/README.md, add x.md", 1), true},
		"unknown use case":           {"Use cases: install-skill", "Use cases: no-such-case", false},
		"no use case":                {"Use cases: install-skill", "Use cases: none", true},
		"section of another kind":    {"## Deferred", "## Notes\n\nx\n", false},
	} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.edit("PROJECT_PLAN.md", c.before, c.after)
			if c.clean {
				r.wantClean()
			} else {
				r.wantOnly(5)
			}
		})
	}
}

func TestRule5ChangeOfALaterAdd(t *testing.T) {
	r := valid(t)
	r.edit("PROJECT_PLAN.md", "add docs/user/README.md", "change later.md")
	r.edit("PROJECT_PLAN.md", "## Deferred", strings.Replace(secondIncrement, "DOCS", "add later.md", 1))
	r.wantOnly(5)
}

func TestRule5MissingPlan(t *testing.T) {
	r := valid(t)
	r.remove("PROJECT_PLAN.md")
	r.wantOnly(5)
}

func TestRule6YearInHeading(t *testing.T) {
	r := valid(t)
	r.edit(techStack, "# Tech stack\n", "# Tech stack\n\n## Section 12345\n")
	r.wantClean()
	r.edit(techStack, "# Tech stack\n", "# Tech stack\n\n## Plan for 2026\n")
	r.wantOnly(6)
}

const demoRecord = "docs/decisions/0001-demo.md"

func TestRule7FileNames(t *testing.T) {
	for _, name := range []string{"1-x.md", "0002_x.md", "0002.md", "notes.md", "0001-other.md"} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.put("docs/decisions/"+name, record("0001"))
			r.wantOnly(7)
		})
	}
}

func TestRule7MissingSection(t *testing.T) {
	for _, section := range []string{"Status", "Context", "Decision", "Consequences"} {
		t.Run(section, func(t *testing.T) {
			r := valid(t)
			r.edit(demoRecord, "## "+section, "## Other")
			r.wantOnly(7)
		})
	}
}

func TestRule7Status(t *testing.T) {
	for status, clean := range map[string]bool{
		"Proposed": true, "Rejected": true, "Withdrawn": true, "Superseded by 0002": true,
		"Maybe": false, "Accepted on a day": false, "Superseded by 12": false, "Superseded by 0009": false,
	} {
		t.Run(status, func(t *testing.T) {
			r := valid(t)
			r.put("docs/decisions/0002-new.md", record("0002"))
			r.edit(demoRecord, "## Status\n\nAccepted", "## Status\n\n"+status)
			if clean {
				r.wantClean()
			} else {
				r.wantOnly(7)
			}
		})
	}
}

func TestRule8Concepts(t *testing.T) {
	for _, name := range []string{"architecture", "tech-stack", "open-questions", "use-cases"} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.remove("docs/knowledge/" + name + ".md")
			r.wantRule(8)
		})
	}
}

func TestRule8AcceptsATopicDirectory(t *testing.T) {
	r := valid(t)
	r.remove("docs/knowledge/open-questions.md")
	r.put("docs/knowledge/open-questions/index.md", "# Open questions\n")
	r.edit("docs/knowledge/index.md", "(open-questions.md)", "(open-questions/index.md)")
	r.wantClean()
}

func TestRule8ConceptOfAnUndeclaredType(t *testing.T) {
	r := valid(t)
	r.declare("code:python")
	r.wantOnly(8)
}

func TestRule8ReleaseNeedsPlatforms(t *testing.T) {
	r := valid(t)
	r.release()
	r.remove("docs/knowledge/platforms.md")
	r.wantRule(8)
}

func TestRule9Deliverables(t *testing.T) {
	for name, change := range map[string]func(*tree){
		"unlisted file":     func(r *tree) { r.put("dist/extra.txt", "x\n") },
		"listed file":       func(r *tree) { r.remove("dist/demo_1.0.0.zip") },
		"empty directory":   func(r *tree) { r.remove("dist/site/a.html", "dist/site/b/c.html") },
		"missing checksums": func(r *tree) { r.remove("dist/SHA256SUMS") },
	} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.release()
			r.wantClean()
			change(r)
			r.wantOnly(9)
		})
	}
}

func TestRule9SubstitutesTheVersion(t *testing.T) {
	r := valid(t)
	r.release()
	if got := rules(t, r.check("2.0.0")); !slices.Equal(got, []int{9}) {
		t.Errorf("rules = %v", got)
	}
}

func TestRule9AcceptsATopicDirectory(t *testing.T) {
	r := valid(t)
	r.release()
	text := string(r.files["docs/knowledge/platforms.md"].Data)
	r.remove("docs/knowledge/platforms.md")
	r.put("docs/knowledge/platforms/all.md", text)
	r.put("docs/knowledge/platforms/index.md", "# Platforms\n\n* [All](all.md) - Every platform.\n")
	r.edit("docs/knowledge/index.md", "(platforms.md)", "(platforms/index.md)")
	r.wantClean()
}

func TestRule9DistWithoutPlatforms(t *testing.T) {
	r := valid(t)
	r.put("dist/x.zip", "x\n")
	r.wantOnly(9)
}

func TestRule10InstalledTextDiffers(t *testing.T) {
	for _, name := range []string{"POLICY.md", "policy/python.md", "scripts/protect-repository.sh"} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.add(name, "local edit\n")
			r.wantOnly(10)
		})
	}
}

func TestRule10MissingSettingsScript(t *testing.T) {
	r := valid(t)
	r.remove("scripts/protect-repository.sh")
	r.wantOnly(10)
}

func TestRule10FileThatTheWayOfWorkingLacks(t *testing.T) {
	r := valid(t)
	r.put("policy/extra.md", "# Extra\n")
	r.wantRule(10)
}

func TestRule13FirstLine(t *testing.T) {
	for _, first := range []string{"", "# Policy\n", "Way-of-working edition: 0.2\n", "\nWay-of-working edition: 0.2.0\n", "Way-of-working edition: 01.2.0\n"} {
		t.Run(first, func(t *testing.T) {
			r := valid(t)
			r.put("POLICY.md", first)
			r.wantRule(13)
		})
	}
}

func TestRule13MissingPolicy(t *testing.T) {
	r := valid(t)
	r.remove("POLICY.md")
	r.wantOnly(13)
}

func TestRule13AnotherEditionIsOneFinding(t *testing.T) {
	r := valid(t)
	r.edit("POLICY.md", "edition: "+waysofworking.Edition(), "edition: 99.0.0")
	r.add("policy/docs.md", "text of the other edition\n")
	r.wantOnly(13)
	r.wantFinding("rule 13: POLICY.md", "99.0.0")
}

func TestRule13AcceptsAReleaseCandidateOfTheEdition(t *testing.T) {
	r := valid(t)
	r.edit("POLICY.md", "edition: "+waysofworking.Edition(), "edition: "+waysofworking.Edition()+"-rc.2")
	r.wantClean()
}

func TestRule14RepositoryControls(t *testing.T) {
	for name, change := range map[string]func(*tree){
		"no CODEOWNERS":  func(r *tree) { r.remove(".github/CODEOWNERS") },
		"no owner":       func(r *tree) { r.edit(".github/CODEOWNERS", "/Makefile @owner", "/Makefile") },
		"owner comment":  func(r *tree) { r.edit(".github/CODEOWNERS", "/Makefile @owner", "/Makefile # @owner") },
		"no branch rule": func(r *tree) { r.remove(".github/rulesets/default-branch.json") },
		"no tag rule":    func(r *tree) { r.remove(".github/rulesets/tags.json") },
	} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			change(r)
			r.wantOnly(14)
		})
	}
	for _, pattern := range []string{"/POLICY.md", "/policy/", "/AGENTS.md", "/Makefile", "/.github/"} {
		t.Run(pattern, func(t *testing.T) {
			r := valid(t)
			r.edit(".github/CODEOWNERS", pattern+" @owner\n", "")
			r.wantOnly(14)
		})
	}
}

package doccheck

import (
	"strings"
	"testing"
)

const howTo = "docs/user/how-to/install-skill.md"

func TestRule11CompleteUserAudiencePasses(t *testing.T) {
	r := valid(t)
	r.userDocs()
	r.wantClean()
}

func TestRule11PathNotPermitted(t *testing.T) {
	for _, name := range []string{
		"docs/user/notes.md", "docs/user/how-to/random.md", "docs/user/how-to/deep/fix-x.md",
		"docs/installer/tutorial.md", "docs/installer/explanation.md", "docs/installer/how-to/set-up-environment.md",
		"docs/developer/tutorial.md", "docs/developer/explanation.md", "docs/developer/how-to/install.md",
	} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.userDocs()
			r.put(name, "# x\n"+notVerified)
			r.wantFinding("rule 11: "+name, "not permitted")
		})
	}
}

func TestRule11PermittedPathLinkedFromTheReadme(t *testing.T) {
	for _, name := range []string{
		"docs/installer/how-to/install.md", "docs/installer/how-to/fix-no-network.md",
		"docs/developer/how-to/set-up-environment.md", "docs/developer/how-to/protect-the-repository.md",
		"docs/developer/how-to/fix-slow-tests.md", "docs/user/how-to/fix-error-12.md",
		"docs/user/tutorial.md", "docs/user/explanation.md",
	} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.declare("code:python, product, install")
			r.userDocs()
			r.put(name, "# x\n"+notVerified)
			parts := strings.SplitN(name, "/", 3)
			readme := "docs/" + parts[1] + "/README.md"
			if parts[1] != "user" {
				r.put(readme, "# Readme\n")
			}
			r.add(readme, "\n* [x]("+parts[2]+") - x.\n")
			r.wantClean()
		})
	}
}

func TestRule11Documents(t *testing.T) {
	for name, change := range map[string]func(*tree){
		"not linked from the readme": func(r *tree) { r.put("docs/user/how-to/fix-error-12.md", "# Fix\n"+notVerified) },
		"no readme":                  func(r *tree) { r.remove("docs/user/README.md") },
		"no closing line":            func(r *tree) { r.put(howTo, "# Install\n\n1. Do it.\n") },
		"closing line not last":      func(r *tree) { r.put(howTo, "# Install\n\nNot verified: x.\n\nMore text.\n") },
		"empty how-to":               func(r *tree) { r.put(howTo, "\n") },
		"verified by a missing path": func(r *tree) { r.put(howTo, "# Install\n\nVerified by: tests/missing.py\n") },
		"tutorial without the line": func(r *tree) {
			r.put("docs/user/tutorial.md", "# Tutorial\n")
			r.add("docs/user/README.md", "\n* [Tutorial](tutorial.md) - t.\n")
		},
	} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.userDocs()
			change(r)
			r.wantOnly(11)
		})
	}
}

func TestRule11VerifiedByExistingPaths(t *testing.T) {
	r := valid(t)
	r.userDocs()
	r.put("tests/a.py", "x\n")
	r.put("tests/b.py", "x\n")
	r.put(howTo, "# Install\n\nVerified by: tests/a.py, `tests/b.py`\n")
	r.wantClean()
}

func TestRule12UseCases(t *testing.T) {
	const cases = "docs/knowledge/use-cases.md"
	for name, change := range map[string]func(*tree){
		"bad id":                   func(r *tree) { r.edit(cases, "## install-skill: Install", "## Install Skill: Install") },
		"no status":                func(r *tree) { r.edit(cases, "Status: not yet built\n", "") },
		"bad status":               func(r *tree) { r.edit(cases, "Status: not yet built", "Status: done") },
		"delivered without how-to": func(r *tree) { r.edit(cases, "Status: not yet built", "Status: delivered") },
		"how-to file missing": func(r *tree) {
			r.userDocs()
			r.remove(howTo)
		},
		"how-to names another file": func(r *tree) {
			r.userDocs()
			r.edit(cases, "install-skill.md)", "reference.md)")
		},
	} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			change(r)
			r.wantRule(12)
		})
	}
}

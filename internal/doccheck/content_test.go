package doccheck

import "testing"

func TestRule15ContentLine(t *testing.T) {
	for _, line := range []string{
		"", "Content:", "Content: software", "Content: code:", "Content: product, product",
		"Content: product\nContent: product",
	} {
		t.Run(line, func(t *testing.T) {
			r := valid(t)
			r.edit("AGENTS.md", content, line)
			r.wantOnly(15)
		})
	}
}

func TestRule15TypeThatNeedsAnotherType(t *testing.T) {
	for name, other := range map[string]string{"experiment": "analysis", "install": "product"} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.declare("code:python, " + name)
			r.wantFinding("rule 15:", name+" needs "+other)
		})
	}
}

func TestRule15ElementOfADeclaredTypeIsMissing(t *testing.T) {
	for name, path := range map[string]string{
		"release": "policy/release.md", "skill": "policy/skills.md", "pages": "policy/web.md",
		"analysis": "policy/rap.md", "code:go": "policy/go.md",
	} {
		t.Run(name, func(t *testing.T) {
			r := valid(t)
			r.declare("code:python, product, " + name)
			r.wantFinding("rule 15: "+path, "requires")
		})
	}
	for name, path := range map[string]string{"release": ".github/workflows/release.yml", "skill": "skills"} {
		t.Run(path, func(t *testing.T) {
			r := valid(t)
			r.declare("code:python, product, " + name)
			r.wantFinding("rule 15: "+path, "requires")
		})
	}
}

func TestRule15ElementOfTheBaseSetIsMissing(t *testing.T) {
	r := valid(t)
	r.remove("policy/docs.md")
	r.wantOnly(15)
}

func TestRule15ElementOfAnUndeclaredType(t *testing.T) {
	for _, path := range []string{".github/workflows/release.yml", "skills/demo/SKILL.md", "docs/installer/README.md"} {
		t.Run(path, func(t *testing.T) {
			r := valid(t)
			r.put(path, "x\n")
			r.wantFinding("rule 15:", "no declared content type")
		})
	}
	t.Run("policy file", func(t *testing.T) {
		r := valid(t)
		r.install("policy/web.md")
		r.wantOnly(15)
	})
	t.Run("user documents", func(t *testing.T) {
		r := valid(t)
		r.declare("code:python")
		r.put("docs/user/README.md", "x\n")
		r.wantFinding("rule 15: docs/user", "no declared content type")
	})
}

// removeConcept removes a concept and the index entry of the concept.
func removeConcept(r *tree, name, entry string) {
	r.remove("docs/knowledge/" + name + ".md")
	r.edit("docs/knowledge/index.md", entry, "")
}

const useCasesEntry = "* [Use cases](use-cases.md) - What users do.\n"

func TestRule15ExperimentalAnalysis(t *testing.T) {
	r := valid(t)
	r.declare("code:python, analysis, experiment")
	r.install("policy/rap.md", "policy/research.md")
	removeConcept(r, "use-cases", useCasesEntry)
	r.edit("PROJECT_PLAN.md", "Use cases: install-skill", "Use cases: none")
	r.wantClean()
}

func TestRule15NoContentType(t *testing.T) {
	r := valid(t)
	r.declare("none")
	removeConcept(r, "architecture", "* [Architecture](architecture.md) - How the parts fit together.\n")
	removeConcept(r, "tech-stack", "* [Tech stack](tech-stack.md) - Tools chosen.\n")
	removeConcept(r, "use-cases", useCasesEntry)
	r.remove("policy/python.md")
	r.edit("PROJECT_PLAN.md", "Use cases: install-skill", "Use cases: none")
	r.edit("PROJECT_PLAN.md", "[Architecture](docs/knowledge/architecture.md)", "[Knowledge](docs/knowledge/index.md)")
	r.wantClean()
}

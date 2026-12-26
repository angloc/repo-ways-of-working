package waysofworking

import (
	"os"
	"regexp"
	"testing"
)

func TestInstalledReturnsTheSourceOfEachKindOfFile(t *testing.T) {
	const root = "skills/repo-way-of-working/"
	for name, source := range map[string]string{
		"POLICY.md":                     root + "references/policy.md",
		"policy/docs.md":                root + "references/addons/docs.md",
		"policy/go.md":                  root + "references/profiles/go.md",
		"scripts/protect-repository.sh": root + "assets/templates/protect-repository.sh",
	} {
		want, err := os.ReadFile(source)
		if err != nil {
			t.Fatal(err)
		}
		got, ok := Installed(name)
		if !ok || string(got) != string(want) {
			t.Errorf("Installed(%q) differs from %s", name, source)
		}
	}
}

func TestInstalledRejectsAnUnknownFile(t *testing.T) {
	for _, name := range []string{"policy/cobol.md", "README.md", "policy/../policy.md"} {
		if _, ok := Installed(name); ok {
			t.Errorf("Installed(%q) found a file", name)
		}
	}
}

func TestEditionIsASemanticVersion(t *testing.T) {
	if !regexp.MustCompile(`^\d+\.\d+\.\d+$`).MatchString(Edition()) {
		t.Errorf("Edition() = %q", Edition())
	}
}

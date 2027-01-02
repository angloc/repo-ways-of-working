package main

import (
	"bytes"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
	"testing"

	waysofworking "github.com/angloc/repo-ways-of-working"
)

// deliverable runs the built binary that the Makefile names, and returns its output and exit status.
func deliverable(t *testing.T, args ...string) (stdout, stderr string, status int) {
	t.Helper()
	binary := os.Getenv("DOCCHECK")
	if binary == "" {
		t.Fatal("DOCCHECK does not name the built binary: run make test")
	}
	command := exec.Command(binary, args...)
	command.Dir = t.TempDir()
	var out, problems bytes.Buffer
	command.Stdout, command.Stderr = &out, &problems
	if err := command.Run(); err != nil && command.ProcessState == nil {
		t.Fatal(err)
	}
	return out.String(), problems.String(), command.ProcessState.ExitCode()
}

// minimal writes a repository without content types that breaks no rule.
func minimal(t *testing.T) string {
	t.Helper()
	root := t.TempDir()
	files := map[string]string{
		"AGENTS.md":                            "# Agent rules\n\nContent: none\n",
		"PROJECT_PLAN.md":                      "# Project plan\n\n## Deferred\n",
		".github/CODEOWNERS":                   "/POLICY.md @o\n/policy/ @o\n/AGENTS.md @o\n/Makefile @o\n/.github/ @o\n",
		".github/rulesets/default-branch.json": "{}\n",
		".github/rulesets/tags.json":           "{}\n",
		"docs/knowledge/index.md":              "---\nokf_version: \"0.2\"\n---\n\n* [Open questions](open-questions.md) - None yet.\n",
		"docs/knowledge/open-questions.md":     "---\ntype: open-questions\ntitle: Open questions\ndescription: None yet.\n---\n\n# Open questions\n",
	}
	for _, name := range []string{"POLICY.md", "scripts/protect-repository.sh", "policy/bash.md", "policy/ci.md",
		"policy/content.md", "policy/docs.md", "policy/knowledge.md", "policy/pull-request.md"} {
		content, _ := waysofworking.Installed(name)
		files[name] = string(content)
	}
	for name, content := range files {
		path := filepath.Join(root, name)
		if err := os.MkdirAll(filepath.Dir(path), 0o750); err != nil {
			t.Fatal(err)
		}
		if err := os.WriteFile(path, []byte(content), 0o600); err != nil {
			t.Fatal(err)
		}
	}
	return root
}

func TestVersionIsTheVersionOfTheBuild(t *testing.T) {
	stdout, _, status := deliverable(t, "--version")
	want := os.Getenv("VERSION")
	if want == "" || status != 0 || strings.TrimSpace(stdout) != want {
		t.Errorf("--version = %q, status %d, want %q", stdout, status, want)
	}
}

func TestAcceptsAValidRepositoryWithoutADistDirectory(t *testing.T) {
	root := minimal(t)
	stdout, stderr, status := deliverable(t, root, filepath.Join(root, "dist"), "1.0.0")
	if status != 0 || stdout+stderr != "" {
		t.Errorf("status %d, output:\n%s%s", status, stdout, stderr)
	}
}

func TestReportsTheViolatedRule(t *testing.T) {
	root := minimal(t)
	if err := os.WriteFile(filepath.Join(root, "README.md"), []byte("[x](missing.md)\n"), 0o600); err != nil {
		t.Fatal(err)
	}
	_, stderr, status := deliverable(t, root, filepath.Join(root, "dist"), "1.0.0")
	if status != 1 || !strings.HasPrefix(stderr, "rule 3: README.md: ") {
		t.Errorf("status %d, stderr %q", status, stderr)
	}
}

func TestUsage(t *testing.T) {
	if _, stderr, status := deliverable(t); status != 2 || !strings.Contains(stderr, "usage: doccheck") {
		t.Errorf("without arguments: status %d, stderr %q", status, stderr)
	}
	if stdout, _, status := deliverable(t, "--help"); status != 0 || !strings.Contains(stdout, "usage: doccheck") {
		t.Errorf("--help: status %d, stdout %q", status, stdout)
	}
	if _, stderr, status := deliverable(t, "/no/such/repository", "dist", "1.0.0"); status != 2 || !strings.Contains(stderr, "/no/such/repository") {
		t.Errorf("missing repository: status %d, stderr %q", status, stderr)
	}
}

func TestRunInProcess(t *testing.T) {
	root := minimal(t)
	for _, c := range []struct {
		args   []string
		status int
	}{
		{[]string{"--version"}, 0},
		{[]string{"--help"}, 0},
		{nil, 2},
		{[]string{filepath.Join(root, "absent"), "dist", "1.0.0"}, 2},
		{[]string{root, filepath.Join(root, "dist"), "1.0.0"}, 0},
		{[]string{root, filepath.Join(root, "policy"), "1.0.0"}, 1},
	} {
		var stdout, stderr bytes.Buffer
		if status := run(c.args, &stdout, &stderr); status != c.status {
			t.Errorf("run(%q) = %d, want %d: %s", c.args, status, c.status, stderr.String())
		}
	}
}

func TestUnreadableFileIsAnError(t *testing.T) {
	root := minimal(t)
	if err := os.Mkdir(filepath.Join(root, "README.md"), 0o750); err != nil {
		t.Fatal(err)
	}
	var stdout, stderr bytes.Buffer
	if status := run([]string{root, filepath.Join(root, "dist"), "1.0.0"}, &stdout, &stderr); status != 2 {
		t.Errorf("status %d, stderr %q", status, stderr.String())
	}
}

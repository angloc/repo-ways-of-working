// Package doccheck applies the mechanical rules of the documentation policy to a repository.
//
// The package hides the list of rules and the way that each rule reads the repository. A caller
// passes the repository, the built deliverables and the version, and receives the findings, each
// starting with `rule N:`. Rules that need judgement stay with the reviewer.
//
// Architecture: docs/knowledge/architecture.md#doccheck
package doccheck

import (
	"errors"
	"fmt"
	"io/fs"
	"path"
	"slices"
	"strings"
)

const (
	knowledgeDir = "docs/knowledge"
	agentsFile   = "AGENTS.md"
	planFile     = "PROJECT_PLAN.md"
	indexFile    = "index.md"
)

type finding struct {
	rule int
	text string
}

// checker holds the repository under check, what the rules share, and the findings so far.
type checker struct {
	repo     fs.FS
	dist     []string // the files of `dist/`, relative to `dist/`
	version  string
	cases    map[string]bool // the ids of the use cases
	findings []finding
	err      error // the first file that could not be read
}

// Check returns the findings, ordered by rule number. The error reports a file or a directory that
// exists and cannot be read.
func Check(repo, dist fs.FS, version string) ([]string, error) {
	c := &checker{repo: repo, version: version}
	c.dist = c.filesOf(dist, ".")
	sections := c.useCaseSections()
	c.cases = useCaseIDs(sections)
	c.frontmatter()
	c.indexes()
	c.links()
	c.sizes()
	c.plan()
	c.headingYears()
	c.decisions()
	c.deliverables()
	c.installedPolicy()
	c.audiences()
	c.useCases(sections)
	c.controls()
	c.contentTypes()
	if c.err != nil {
		return nil, c.err
	}
	slices.SortStableFunc(c.findings, func(a, b finding) int { return a.rule - b.rule })
	lines := make([]string, 0, len(c.findings))
	for _, f := range c.findings {
		lines = append(lines, f.text)
	}
	return lines, nil
}

func (c *checker) fail(rule int, file, format string, args ...any) {
	text := fmt.Sprintf("rule %d: %s: %s", rule, file, fmt.Sprintf(format, args...))
	c.findings = append(c.findings, finding{rule, text})
}

// noteError keeps the first error. A missing file is not an error: the rules decide what is required.
func (c *checker) noteError(err error) {
	if err != nil && c.err == nil && !errors.Is(err, fs.ErrNotExist) {
		c.err = err
	}
}

// read returns the text of a file, and false when the file does not exist.
func (c *checker) read(file string) (string, bool) {
	content, err := fs.ReadFile(c.repo, file)
	c.noteError(err)
	return string(content), err == nil
}

// exists reports whether a file or a directory exists. A path outside the repository does not exist.
func (c *checker) exists(name string) bool {
	if !fs.ValidPath(name) {
		return false
	}
	_, err := fs.Stat(c.repo, name)
	c.noteError(err)
	return err == nil
}

// filesOf returns every file beneath a directory, sorted by path.
func (c *checker) filesOf(tree fs.FS, dir string) []string {
	var files []string
	c.noteError(fs.WalkDir(tree, dir, func(name string, entry fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if !entry.IsDir() {
			files = append(files, name)
		}
		return nil
	}))
	return files
}

// markdownFiles returns every Markdown file beneath a directory, sorted by path.
func (c *checker) markdownFiles(dir string) []string {
	return slices.DeleteFunc(c.filesOf(c.repo, dir), func(name string) bool {
		return path.Ext(name) != ".md"
	})
}

// conceptFiles returns the files of a concept: one file, or the files of a topic directory.
func (c *checker) conceptFiles(name string) []string {
	file := path.Join(knowledgeDir, name+".md")
	if _, ok := c.read(file); ok {
		return []string{file}
	}
	return slices.DeleteFunc(c.markdownFiles(path.Join(knowledgeDir, name)), func(name string) bool {
		return path.Base(name) == indexFile
	})
}

// lines splits a text into lines without the line ends.
func lines(text string) []string { return strings.Split(strings.TrimSuffix(text, "\n"), "\n") }

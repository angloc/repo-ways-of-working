// Command doccheck checks a repository against the documentation rules of the way of working.
//
// Architecture: docs/knowledge/architecture.md#doccheck
package main

import (
	"fmt"
	"io"
	"io/fs"
	"os"

	"github.com/angloc/repo-ways-of-working/internal/doccheck"
)

const usage = `usage: doccheck <repository> <dist directory> <version>
       doccheck --version | --help

Checks a repository against the documentation rules of one edition of the way of working. The version
stands for <version> in the file names of the platforms concept. Each finding is one line on standard
error, starting with the number of the rule.

Exit status: 0 no finding, 1 at least one finding, 2 the check could not run.
`

// Version is the version of the release. The build sets the value.
var Version = "unset"

func run(args []string, stdout, stderr io.Writer) int {
	switch {
	case len(args) == 1 && args[0] == "--version":
		_, _ = fmt.Fprintln(stdout, Version)
		return 0
	case len(args) == 1 && args[0] == "--help":
		_, _ = fmt.Fprint(stdout, usage)
		return 0
	case len(args) != 3:
		_, _ = fmt.Fprint(stderr, usage)
		return 2
	}
	repository := os.DirFS(args[0])
	if _, err := fs.Stat(repository, "."); err != nil {
		_, _ = fmt.Fprintf(stderr, "doccheck: %s: %v\n", args[0], err)
		return 2
	}
	findings, err := doccheck.Check(repository, os.DirFS(args[1]), args[2])
	if err != nil {
		_, _ = fmt.Fprintln(stderr, "doccheck:", err)
		return 2
	}
	for _, finding := range findings {
		_, _ = fmt.Fprintln(stderr, finding)
	}
	if len(findings) > 0 {
		return 1
	}
	return 0
}

func main() { os.Exit(run(os.Args[1:], os.Stdout, os.Stderr)) }

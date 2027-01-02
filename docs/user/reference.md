# Reference

## repo-way-of-working

The skill has no commands and no settings. You ask the agent in plain words, and each how-to gives the request to use.

## doccheck

`doccheck` applies the documentation rules of one edition to a repository. It runs on Linux on amd64 and never changes a file.

### doccheck <repository> <dist directory> <version>

Checks the repository.

* `<repository>` - The root directory of the repository.
* `<dist directory>` - The directory of built deliverables. The directory may be absent when the repository delivers no files.
* `<version>` - The version that stands for `<version>` in the file names of the `platforms` concept, without a leading `v`.

### doccheck --version

Prints the version of the program, which is the edition that the program checks.

### doccheck --help

Prints the usage.

### Output

Each finding is one line on standard error: `rule <number>: <file>: <problem>`. [The rules](../../skills/repo-way-of-working/references/docs-check-spec.md) explain each number. Without a finding, `doccheck` prints nothing.

### Exit status

* 0 - No finding.
* 1 - At least one finding.
* 2 - The check could not run: the arguments are wrong, or a file or directory cannot be read. Standard error gives the usage, or a line that starts with `doccheck:` and names the cause.

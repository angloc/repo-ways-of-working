# Check a repository

You need:

* a repository that follows the way of working;
* Linux on amd64, in the devcontainer or in a dedicated virtual machine where `make install` has run.

1. Run `make docs-check`.
2. Read the findings. Each finding is one line that starts with `rule`, the number of the rule and the file. [The rules](../../../skills/repo-way-of-working/references/docs-check-spec.md) explain each number.
3. Correct each file. Where the finding names `POLICY.md` or a file in `policy/`, restore the installed text: those files are copies, and [a policy change](change-policy.md) starts in the source.
4. Run `make docs-check` again.

The repository follows the rules when `doccheck` prints no finding and `make docs-check` succeeds.

To run `doccheck` without Make, see the [reference](../reference.md).

Verified by: cmd/doccheck/main_test.go

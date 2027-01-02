# Propagate a policy change

You need:

* [the installed skill](install-skill.md), at the edition that you want to propagate, which must be released;
* push access for the agent to each repository that you want to change.

1. Ask the agent: "Use repo-way-of-working to propagate the current edition to" and name each repository. The agent changes only the repositories that you name.
2. If the agent reports gaps or asks questions, answer before the agent changes files.
3. Review the pull request in each repository, then merge the pull request.

The change worked when, in each repository, `make verify` passes and the first line of `POLICY.md` shows the new edition.

Not verified: the steps need a remote model and a GitHub account, and the `evaluate` target that would test them is not built.

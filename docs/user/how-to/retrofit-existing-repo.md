# Retrofit an existing repository

You need:

* [the installed skill](install-skill.md);
* a GitHub repository that the agent can push to;
* a container or a dedicated virtual machine where the agent can run `make`.

1. Ask the agent: "Use repo-way-of-working to retrofit `<owner>/<name>` to the current edition."
2. Read the proposed content types, the list of gaps and the proposed use cases. Answer each question. The agent changes no file before you see the list.
3. Confirm what the pull request should add.
4. Review the pull request, then merge the pull request.

The retrofit worked when `make verify` passes and the first line of `POLICY.md` shows the edition of your installed skill.

Not verified: the steps need a remote model and a GitHub account, and the `evaluate` target that would test them is not built.

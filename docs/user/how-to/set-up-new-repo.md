# Set up a new repository

You need:

* [the installed skill](install-skill.md);
* an empty GitHub repository that the agent can push to;
* a container or a dedicated virtual machine where the agent can run `make`;
* your source documents, such as specifications and notes;
* administration rights on the repository.

1. Ask the agent: "Use repo-way-of-working to set up `<owner>/<name>` from these documents." Attach the documents.
2. Answer the questions about languages, licence, content types, platforms, code owners and the account that the agent pushes as. The content types decide which documents and controls the repository gets.
3. Check the table that shows where each passage of your documents will go. Confirm the table, or ask for changes. The agent writes no file before you confirm.
4. Answer the questions about gaps in your documents, and check the list of use cases.
5. When the agent has pushed, run `scripts/protect-repository.sh` as an administrator. The new repository describes the steps in `docs/developer/how-to/protect-the-repository.md`.

The set-up worked when the `ci` check on GitHub is green and `make verify` passes from a clean clone.

Not verified: the steps need a remote model and a GitHub account, and the `evaluate` target that would test them is not built.

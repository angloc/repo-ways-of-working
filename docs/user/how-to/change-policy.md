# Change the policy

You need:

* [the installed skill](install-skill.md);
* write access to `angloc/repo-ways-of-working`;
* administration rights on that repository, to release the change.

1. Ask the agent: "Use repo-way-of-working to change the policy:" and describe the change.
2. Review the pull request. Check that the edition on the first line of `POLICY.md` has gone up. Merge the pull request.
3. Tag the merged commit `v<edition>` and push the tag. If GitHub asks, approve the publish job.
4. [Upgrade your installed skill](install-skill.md#upgrade).

The change worked when the release holds `repo-way-of-working_<edition>.zip`, `doccheck_<edition>_linux_amd64` and `SHA256SUMS`.

Not verified: the steps need a remote model and a GitHub account, and the `evaluate` target that would test them is not built.

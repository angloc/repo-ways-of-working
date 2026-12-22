# Protect the repository

Prerequisite: administration rights on `angloc/repo-ways-of-working`, and the GitHub CLI signed in (`gh auth status`).

1. Apply the default-branch ruleset: `gh api repos/angloc/repo-ways-of-working/rulesets --method POST --input .github/rulesets/default-branch.json`.
2. Apply the tag ruleset: `gh api repos/angloc/repo-ways-of-working/rulesets --method POST --input .github/rulesets/tags.json`.
3. Create the `release` environment with the owner as reviewer: `gh api repos/angloc/repo-ways-of-working/environments/release --method PUT --input - <<<"{\"reviewers\":[{\"type\":\"User\",\"id\":$(gh api users/angloc --jq .id)}]}"`.
4. Make the default token read-only: `gh api repos/angloc/repo-ways-of-working/actions/permissions/workflow --method PUT -f default_workflow_permissions=read -F can_approve_pull_request_reviews=false`.
5. Turn on secret scanning with push protection: `gh api repos/angloc/repo-ways-of-working --method PATCH --input - <<<'{"security_and_analysis":{"secret_scanning":{"status":"enabled"},"secret_scanning_push_protection":{"status":"enabled"}}}'`.
6. Turn on private vulnerability reporting: `gh api repos/angloc/repo-ways-of-working/private-vulnerability-reporting --method PUT`.

Check each setting:

1. `gh api repos/angloc/repo-ways-of-working/rulesets --jq '.[].name'` lists `default branch` and `release tags`.
2. `gh api repos/angloc/repo-ways-of-working/environments/release --jq '.protection_rules'` lists a required reviewer.
3. On a scratch branch, change `AGENTS.md` and open a pull request: the pull request must not merge without review by a code owner. Change `README.md` on another scratch branch: that pull request must not merge without one approval.

The default-branch ruleset lists the repository administrator as a bypass actor for pull requests, as [decision 0009](../../decisions/0009-agents-push-as-the-owner.md) records. Remove the entry when a separate agent identity exists.

Not verified: the commands need administration rights, and no administrator has run them from this repository yet.

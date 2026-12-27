# Protect the repository

Prerequisite: administration rights on `angloc/repo-ways-of-working`, and a terminal in a clone of the repository. A Codespace or the devcontainer works. You need a browser once, to enter a code at github.com.

1. Check out the default branch and pull it. The script applies the ruleset files of the checkout.
2. Run `bash scripts/protect-repository.sh`.
3. If the script prints a link and a one-time code, open the link and enter the code. The script installs `gh` when `gh` is missing, and it ignores the token of the Codespace, which has no administration permission.
4. Read the output. Each setting gets one line that starts `ok`, and the script ends with `All settings are in place`.
5. Run `gh auth logout`. The login that the script created is stored in plain text in the Codespace.
6. On a scratch branch, change `AGENTS.md` and open a pull request: the pull request must not merge without review by a code owner. Change `README.md` on another scratch branch: that pull request must not merge without one approval. This repository waives the check under [decision 0015](../../decisions/0015-no-approval-gate-until-policy-bot.md): both pull requests merge once `ci` passes.

The script is safe to run again. It sets:

- the two rulesets of `.github/rulesets/`, updating a ruleset of the same name in place;
- the `release` environment, with the person who runs the script as the required reviewer;
- a read-only default token for workflows;
- secret scanning with push protection;
- private vulnerability reporting;
- Dependabot alerts and security updates.

It then reads every setting back and compares the setting with the repository files. A line that starts `FAIL` shows what GitHub holds and what the files expect, and the script exits with status 1.

Run the script before the first tag. A tag run of the release workflow creates the `release` environment without a reviewer when the environment does not exist.

The default-branch ruleset of this repository requires no approval, no code-owner review and has no bypass actor, as [decision 0015](../../decisions/0015-no-approval-gate-until-policy-bot.md) records. The template ruleset still requires one approval and review by a code owner.

If a step fails, read the fix that matches the message: [Resource not accessible by integration](fix-resource-not-accessible-by-integration.md), [gh: command not found](fix-gh-command-not-found.md) or [no such file or directory](fix-ruleset-file-not-found.md).

Not verified: `tests/scripts/test_protect_repository.py` runs the script against a fake `gh`, and no run against GitHub has happened yet. The scratch-branch check needs a person.

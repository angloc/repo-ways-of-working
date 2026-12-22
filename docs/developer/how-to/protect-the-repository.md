# Protect the repository

Prerequisite: administration rights on `angloc/repo-ways-of-working`, and a terminal in a clone of the repository. A Codespace or the devcontainer works. You need a browser once, to enter a code at github.com.

1. Check out the default branch and pull it. The script applies the ruleset files of the checkout.
2. Run `bash scripts/protect-repository.sh`.
3. If the script prints a link and a one-time code, open the link and enter the code. The script installs `gh` when `gh` is missing, and it ignores the token of the Codespace, which has no administration permission.
4. Read the output. Each setting gets one line that starts `ok`, and the script ends with `All settings are in place`.
5. Run `gh auth logout`. The login that the script created is stored in plain text in the Codespace.
6. On a scratch branch, change `AGENTS.md` and open a pull request: the pull request must not merge without review by a code owner. Change `README.md` on another scratch branch: that pull request must not merge without one approval.

The script is safe to run again. It sets:

- the two rulesets of `.github/rulesets/`, updating a ruleset of the same name in place;
- the `release` environment, with the person who runs the script as the required reviewer;
- a read-only default token for workflows;
- secret scanning with push protection;
- private vulnerability reporting.

It then reads every setting back and compares the setting with the repository files. A line that starts `FAIL` shows what GitHub holds and what the files expect, and the script exits with status 1.

Run the script before the first tag. A tag run of the release workflow creates the `release` environment without a reviewer when the environment does not exist.

The default-branch ruleset lists the repository administrator as a bypass actor for pull requests, as [decision 0009](../../decisions/0009-agents-push-as-the-owner.md) records. Remove the entry when a separate agent identity exists: [give agents their own account](#give-agents-their-own-account).

If a step fails, read the fix that matches the message: [Resource not accessible by integration](fix-resource-not-accessible-by-integration.md), [gh: command not found](fix-gh-command-not-found.md) or [no such file or directory](fix-ruleset-file-not-found.md).

## Give agents their own account

You need a second GitHub account that you control and that GitHub's terms allow for automation, and a terminal where you can sign in to GitHub, such as a Codespace. Connecting Claude Code on the web also needs the Claude Code command line (`claude`).

1. Create the agent account. Do not make the account an owner or a member of anything else that it does not need.
2. On the repository, open Settings, Collaborators, and invite the agent account. A personal repository gives a collaborator write access and never administration. An organisation repository needs the Write role.
3. Sign in as the agent account and accept the invitation.
4. Connect agents to the account:
   - Chat and web sessions: in a terminal run `unset GITHUB_TOKEN GH_TOKEN`, then `gh auth login --hostname github.com --git-protocol https --web` and sign in as the agent account. Run `claude`, then `/web-setup`. The connection applies to every repository that your sessions use. Invite the agent account to each repository that sessions should reach, with write access only.
   - Standalone agent sessions (a Codespace or a dedicated machine): create a fine-grained token for the agent account, limited to this repository, with write access to contents and pull requests, and set the token as `GH_TOKEN` for the agent.
5. Check that the agent account has no administration rights: signed in as the agent account, `gh api repos/<owner>/<name> --jq .permissions.admin` prints `false`.
6. Ask an agent to open a pull request that changes `README.md`. The author of the pull request is the agent account.
7. Signed in as the owner, approve the pull request. Once `ci` passes, the pull request merges without the bypass.
8. Ask an agent to open a pull request that changes `AGENTS.md`. The pull request does not merge until a code owner approves it.

The setup worked when steps 5 to 8 behave as described. Then end the exception of [decision 0009](../../decisions/0009-agents-push-as-the-owner.md) in an ordinary pull request: remove the bypass entry from `.github/rulesets/default-branch.json`, the exception from `AGENTS.md` and the bypass paragraph from the bypass paragraph of this document, accept [decision 0015](../../decisions/0015-agents-work-through-a-separate-account.md) and supersede decision 0009. Then run `bash scripts/protect-repository.sh` as the owner, which updates the ruleset on GitHub from the file.

Not verified: `tests/scripts/test_protect_repository.py` runs the script against a fake `gh`, and no run against GitHub has happened yet. The scratch-branch check needs a person. The agent account steps need two GitHub accounts and a Claude account, and no one has run them; `/web-setup` has not been tried with a second account, and the documentation does not say whether `/web-setup` replaces an existing connection.

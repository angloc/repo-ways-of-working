# Fix "Resource not accessible by integration"

Symptom: a `gh api` command that changes repository settings, such as creating a ruleset, ends with `gh: Resource not accessible by integration (HTTP 403)`.

Cause: a Codespace sets `GITHUB_TOKEN` to a token that belongs to the Codespace. The token has no administration permission, and `gh` uses the token before any login of your own.

Steps:

1. Run `bash scripts/protect-repository.sh`. The script ignores the token and signs in for you. Stop here if the script ends with `All settings are in place`.
2. To run a `gh` command by hand, run `unset GITHUB_TOKEN GH_TOKEN` in the same terminal. The `unset` lasts for that terminal only.
3. Run `gh auth login --hostname github.com --git-protocol https --web`. Open the link and enter the code.
4. Run `gh auth status`.

The fix worked when `gh auth status` shows your own GitHub account, and the command no longer ends with a 403.

Not verified: the failure and the fix happen in a Codespace. `tests/scripts/test_protect_repository.py` checks that the script ignores the token, against a fake `gh`.

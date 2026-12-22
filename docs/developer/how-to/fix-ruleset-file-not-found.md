# Fix "no such file or directory" for a ruleset file

Symptom: `gh api ... --input .github/rulesets/default-branch.json` ends with `open .github/rulesets/default-branch.json: no such file or directory`.

Cause: the terminal is not in the root of the repository, so the relative path points nowhere.

Steps:

1. Run `bash scripts/protect-repository.sh` with the path of the script from any directory, for example `bash /workspaces/repo-ways-of-working/scripts/protect-repository.sh`. The script finds the root of the repository from the place where the script lives.
2. To run a command by hand, run `cd "$(git rev-parse --show-toplevel)"` first.

The fix worked when `ls .github/rulesets` lists `default-branch.json` and `tags.json`, or the script ends with `All settings are in place`.

Not verified: `tests/scripts/test_protect_repository.py` runs the script from another directory, against a fake `gh`.

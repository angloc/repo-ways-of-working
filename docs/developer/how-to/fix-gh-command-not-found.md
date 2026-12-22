# Fix "gh: command not found"

Symptom: a command that starts with `gh` ends with `bash: gh: command not found`.

Cause: the Codespace was built from an image without the GitHub CLI. The devcontainer installs `gh` through a devcontainer feature, so a Codespace that was built before the feature, or that did not use the devcontainer, has no `gh`.

Steps:

1. Run `bash scripts/protect-repository.sh`. The script installs `gh` with `apt-get` when `gh` is missing. Stop here if the script ends with `All settings are in place`.
2. To install `gh` by hand, run `apt-get update && apt-get install -y gh` as root, or put `sudo` in front of both commands.
3. To get `gh` in every new Codespace, open the command palette and choose `Codespaces: Rebuild Container`.

The fix worked when `gh --version` prints a version.

Not verified: the failure happens in a Codespace. `tests/scripts/test_protect_repository.py` checks that the script installs `gh`, with a fake `apt-get`.

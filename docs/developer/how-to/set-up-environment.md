# Set up the environment

Prerequisite: Docker with a devcontainer client, or a dedicated Debian-based virtual machine with `python3`, `pip`, `git` and `make`. `make install` installs `jq`, `shellcheck` and Go with `apt-get`.

1. Clone `angloc/repo-ways-of-working`.
2. In the devcontainer: open the folder in the devcontainer client and wait for the image to build. The build runs `make install`, and the devcontainer adds the GitHub CLI (`gh`).
3. In a virtual machine: run `DEDICATED_ENVIRONMENT=1 make install`.
4. Run `make verify`.

The set-up worked when `make verify` ends without a failure and `uv run python --version` prints 3.13 or later.

Not verified: the devcontainer and virtual machine steps depend on the environment; CI runs `make install` and each target on every pull request.

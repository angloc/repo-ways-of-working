# 0014: Apply the repository settings with a Bash script

## Status

Accepted

## Context

The first application of the repository settings ran by hand, from a list of `gh api` commands. The run met five problems: the Codespace token overrode the login of `gh` and had no administration permission; the devcontainer had no `gh`; a command ran outside the repository root; a re-run of a ruleset command would create a duplicate; and the first tag run created the `release` environment without a reviewer. A ruleset with zero required approvals also went unnoticed, because no step read the settings back. The owner asked for one script that runs in a Codespace and copes with these problems. The owner chose Bash and asked for `gh` in the devcontainer template. Date: 2026-12-22.

## Decision

Ship `scripts/protect-repository.sh` as a file of the skill (`assets/templates/protect-repository.sh`), copied verbatim into every repository. The script needs only `gh`. It installs `gh` when missing, signs in when no login exists, runs `gh` without the Codespace token, updates each ruleset by name instead of creating it again, sets the `release` environment, the workflow token, secret scanning and private vulnerability reporting, and reads each setting back. Every repository therefore installs the Bash profile and runs `shellcheck`. The devcontainer template installs `gh` through the `github-cli` devcontainer feature.

## Consequences

Project-wide: the script is repository tooling, and the architecture concept lists it as `protect-repository`. The tests live in this repository and run the script against a fake `gh` (`tests/scripts/`); a repository that installs the script does not get the tests. `make install` installs `jq` and `shellcheck` with `apt-get`, so the devcontainer base image must be Debian-based. A change to the script is a change to the skill, and the repository copy must match the file of the skill byte for byte (rule 10 of the documentation check).

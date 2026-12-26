# Developer reference

Each target is a Make target. `VERSION_TAG` sets the version for `package` (default `v0.0.0`). `DEDICATED_ENVIRONMENT=1` allows `install` outside CI and containers.

## install

Installs `jq`, `shellcheck` and Go with `apt-get` when missing, installs `uv` at the pinned version, syncs the locked environment and downloads the Go modules. Run once in a new environment. Needs `python3` with `pip`, `apt-get`, and refuses to run unless `CI` is `true`, `/.dockerenv` exists, or `DEDICATED_ENVIRONMENT` is `1`.

## verify

Runs `check-format`, `lint`, `vulnerability-check`, `test` and `docs-check`. Run before every commit. Never rewrites tracked files.

## check-format

Runs `ruff format --check` over `src` and `tests`, and `gofmt` over the Go code.

## lint

Runs `ruff check` with the static security rules, `go vet`, `staticcheck` and `gosec`, validates each skill with `skills-ref`, runs `skilllint` for the size caps, the paths in `SKILL.md` and the action pins in the templates, runs `shellcheck` over `scripts/`, and runs `zizmor` over `.github/` and the templates of workflows and Dependabot.

## vulnerability-check

Exports the locked dependencies, without `skills-ref`, and audits them with `pip-audit`. Runs `govulncheck` over the Go code. Needs network access to the vulnerability service.

## package

Builds `dist/<skill>_<version>.zip` for each skill under `skills/`, `dist/doccheck_<version>_linux_amd64` and `dist/SHA256SUMS`. Deletes `dist/` first.

## test

Runs `package`, then every Python test once under coverage.py and every Go test once with a coverage profile. The Go tests of the program run the built `doccheck`. A skipped test fails the run. Coverage below 95 per cent in either language fails the run.

## fmt

Runs `ruff format` over `src` and `tests`, and `gofmt` over the Go code. Rewrites files.

## docs-check

Runs `package`, then the built `doccheck` over the repository and `dist/`. A finding starts with `rule N:`; [the rules](../../skills/repo-way-of-working/references/docs-check-spec.md) explain the number.

## scripts/protect-repository.sh

Applies the repository settings of `policy/pull-request.md` and reads each setting back. Run `bash scripts/protect-repository.sh [OWNER/NAME]` as a repository administrator, from any directory. Without an argument, the script takes `OWNER/NAME` from the origin remote. The script is safe to run again. Procedure: [protect the repository](how-to/protect-the-repository.md).

The script installs `gh` with `apt-get` when `gh` is missing, signs in through the browser when no login exists, and runs `gh` without `GITHUB_TOKEN` and `GH_TOKEN`. It sets two rulesets from `.github/rulesets/`, the `release` environment with the signed-in user as the required reviewer, a read-only default workflow token, secret scanning with push protection, and private vulnerability reporting.

Exit status 0 means that every setting matches. Exit status 1 means that a step failed, the login has no administration rights, or a setting that GitHub holds differs from the repository files; a line that starts `FAIL` names the setting. Messages that need an action: `Resource not accessible by integration` ([fix](how-to/fix-resource-not-accessible-by-integration.md)), `gh: command not found` ([fix](how-to/fix-gh-command-not-found.md)) and `no such file or directory` for a ruleset file ([fix](how-to/fix-ruleset-file-not-found.md)).

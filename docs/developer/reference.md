# Developer reference

Each target is a Make target. `VERSION_TAG` sets the version for `package` (default `v0.0.0`). `DEDICATED_ENVIRONMENT=1` allows `install` outside CI and containers.

## install

Installs `uv` at the pinned version and syncs the locked environment. Run once in a new environment. Needs `python3` with `pip`, and refuses to run unless `CI` is `true`, `/.dockerenv` exists, or `DEDICATED_ENVIRONMENT` is `1`.

## verify

Runs `check-format`, `lint`, `vulnerability-check`, `test` and `docs-check`. Run before every commit. Never rewrites tracked files.

## check-format

Runs `ruff format --check` over `src` and `tests`.

## lint

Runs `ruff check`, validates each skill with `skills-ref`, and runs `skilllint` for the size caps, the paths in `SKILL.md` and the action pins in the templates.

## vulnerability-check

Exports the locked dependencies, without `skills-ref`, and audits them with `pip-audit`. Needs network access to the vulnerability service.

## package

Builds `dist/<skill>_<version>.zip` for each skill under `skills/`, and `dist/SHA256SUMS`. Deletes `dist/` first.

## test

Runs `package`, then every test once under coverage.py. A skipped test fails the run. The coverage report fails below 95 per cent.

## fmt

Runs `ruff format` over `src` and `tests`. Rewrites files.

## docs-check

Runs `package`, then the rules of the documentation check over the repository and `dist/`. A failure starts with `rule N:`.

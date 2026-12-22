# 0004: Control the supply chain of dependencies

## Status

Accepted

## Context

The owner asked for uv only in Python, explicit `.npmrc` controls in npm and weekly grouped update pull requests. Date: unknown.

## Decision

The Python profile uses `uv` as the only environment tool, with a committed lock file, and audits the output of `uv export --locked` with `pip-audit` until `uv audit` leaves preview. The JavaScript profile sets the controls in an explicit `.npmrc`. Dependabot proposes the updates of each language and of the actions once a week, as one grouped pull request for minor and patch updates.

## Consequences

Project-wide. The language profiles and `.github/dependabot.yml` carry the controls. This repository follows the Python profile.

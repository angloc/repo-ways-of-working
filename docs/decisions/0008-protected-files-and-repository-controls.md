# 0008: Protect the files that decide what the policy does

## Status

Accepted

## Context

The files that decide what the policy, CI and releases do must not change without review by a human owner. Date: unknown.

## Decision

`.github/CODEOWNERS` names an owner for `POLICY.md`, `policy/`, `AGENTS.md`, the Makefile, `.github/` and the configuration of the documentation check. A default-branch ruleset requires a pull request, the `ci` check and review by a code owner. A tag ruleset limits `v*` tags to administrators. The `release` environment requires a human reviewer. The default token of workflows is read-only. Agents use a separate identity. No file sets the repository settings: an administrator applies them, with the commands of the developer how-to.

## Consequences

Project-wide. Rule 14 of the documentation check tests that the files exist.

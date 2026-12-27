# 0023: Propose no routine updates and require no platform release

## Status

Accepted

## Context

[Decision 0004](0004-supply-chain-controls.md) asked for weekly update pull requests in every repository. The aim of the owner is a repository that needs minimal or no attention once the repository is set up, and weekly pull requests continue whether or not anyone works on the repository. The first requests proposed Python 3.15 for the devcontainer, which the owner judged too new for the ecosystem. The way of working is about method, not about platforms, but the profiles named minimum releases of Go, npm and Cargo, and the templates carried releases of actions that went stale. Date: 2026-12-27.

## Decision

- The weekly updates of decision 0004 end. The policy and the templates have no `dependabot.yml`. The settings script turns on Dependabot security updates, which act only on a known vulnerability.
- Versions change on purpose, when someone works on the repository.
- The policy, the profiles and the templates name no release of a language, a runtime, a platform or an action. A profile may name a setting that a tool must support. The templates carry placeholders, and Procedure A fills the placeholders with the choice of the user or the current release.

## Consequences

Project-wide. `skilllint` rejects a template that names the release of an action, so no template needs a refresh before a release. An action that is pinned to a commit gets no alert for a vulnerability, and an old pin can stop working when GitHub retires a runtime: a deliberate update repairs both. The other controls of decision 0004 stand. The edition is 0.5.1. The security updates are a new setting, but no other repository follows edition 0.5.0, so no compliant repository can fail.

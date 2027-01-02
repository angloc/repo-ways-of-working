# 0017: Accept an exception: one user how-to covers installation

## Status

Superseded by 0021

## Context

A user installs the skill by adding one zip file to a chat platform or agent tool. The use case `install-skill` needs a user how-to. Separate installer documents and an installer skill would repeat that how-to. Date: 2026-12-24.

## Decision

Accept the exception. Within the scope below, this record overrides the rule.

## Consequences

Rule: the installer documents of `policy/docs.md`, and the installer row of the audience table in section 4 of `POLICY.md`.

Scope: this repository only. `docs/user/how-to/install-skill.md`, not yet built, covers installation, upgrade and removal. The repository has no `docs/installer/` and no installer skill.

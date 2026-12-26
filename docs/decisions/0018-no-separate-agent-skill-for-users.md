# 0018: Accept an exception: no separate agent skill for users

## Status

Superseded by 0021

## Context

Section 4 of `POLICY.md` pairs the user documents with an agent skill `<product>-operate`. The product of this repository is itself an agent skill, so a second skill would largely repeat the first. Date: 2026-12-24.

## Decision

Accept the exception. Within the scope below, this record overrides the rule.

## Consequences

Rule: the user row of the audience table in section 4 of `POLICY.md`, which names `skills/<product>-operate/SKILL.md`.

Scope: this repository only. `skills/repo-way-of-working/SKILL.md` is the agent document for users.

# 0016: Change the policy by pull request in the source repository

## Status

Accepted

## Context

Procedure B of the skill told the agent to edit the skill and to propose an update that the user saves. This repository is the source of the skill, and `AGENTS.md` says to edit the source here. The two instructions gave two sources of truth. Date: 2026-12-24.

## Decision

Procedure B changes the source in `angloc/repo-ways-of-working` by pull request. The agent propagates a change only after the pull request is merged.

## Consequences

The `repo-way-of-working` module holds the procedure. The user gets a changed skill from a release of this repository.

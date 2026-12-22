# 0009: Accept an exception: agents push as the owner

## Status

Superseded by 0015

## Context

The pull-request add-on says that an agent never pushes as an identity that can approve or merge a change to a protected file. Agents currently authenticate as the owner, `angloc`, and no separate agent identity exists. The owner approved recording this as an exception. Date: unknown.

## Decision

Accept the exception. Within the scope below, this record overrides the rule.

## Consequences

Rule: the section Protected files of `policy/pull-request.md`, which forbids an agent to push as an identity that can approve or merge a change to a protected file or change a ruleset.

Scope: this repository only, until a separate agent account or app without administration permission exists. The owner holds a bypass on the default-branch ruleset, limited to pull requests, so that the sole owner can merge a pull request that a code owner must review. The exception ends when the owner creates the separate identity and removes the bypass.

The exception is project-wide.

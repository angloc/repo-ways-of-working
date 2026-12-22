# 0015: Accept an exception: no approval gate until policy-bot

## Status

Accepted

## Context

The pull-request add-on requires one approving review and review by a code owner for each protected file, and forbids an agent to push as an identity that can approve or merge such a change. On this repository the platform cannot express "no approval for most paths, one approval for protected paths". The ruleset has one approval count for every pull request, and a count of 0 switches off the code-owner requirement. GitHub also does not count the author's own approval, and agents push as the owner, so a count of 1 makes the owner merge every pull request through a bypass. The owner wants agents to open and merge pull requests freely, and plans to restore the gate for the protected files with policy-bot, a GitHub App that posts a required check outside the repository. Date: 2026-12-22.

## Decision

Accept the exception. Within the scope below, this record overrides the rule. This record replaces [decision 0009](0009-agents-push-as-the-owner.md).

## Consequences

Rule: the section Protected files of `policy/pull-request.md`: the approving review, the review by a code owner for each protected file, and the ban on an agent that pushes as an identity that can approve or merge a protected change.

Scope: this repository only, until a policy-bot check enforces approval for the protected files. The default-branch ruleset of this repository requires a pull request and the `ci` check, with an approval count of 0, no code-owner requirement and no bypass actor. `.github/CODEOWNERS` stays for the documentation check and for policy-bot. The tag ruleset and the `release` environment reviewer are unchanged, so a release still needs an administrator to tag and a human to approve the publish jobs.

Until the gate returns, a pull request that changes a protected file (`POLICY.md`, `policy/`, `AGENTS.md`, the Makefile, `.github/`, the configuration of the documentation check) merges without human review. [Decision 0008](0008-protected-files-and-repository-controls.md) otherwise stands. The exception is project-wide.

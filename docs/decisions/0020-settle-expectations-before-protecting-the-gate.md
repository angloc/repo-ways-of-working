# 0020: Settle the expectations before protecting the gate

## Status

Accepted

## Context

A pull request can weaken the checks that judge the pull request: the coverage floor, the lint rules and the settings script are not protected files, and [decision 0015](0015-no-approval-gate-until-policy-bot.md) suspends approval in this repository. The owner wants to settle what the policy expects before making the protections hard to change. Date: 2026-12-26.

## Decision

State the expectations in the policy now, and defer their protection. The protection of this repository will use policy-bot, not a separate GitHub identity for agents, to avoid further dependence on GitHub.

## Consequences

Project-wide. The policy says that an expected failure is never a pass and that an inline comment never excludes code from coverage, and a reviewer enforces both rules until a tool does. `PROJECT_PLAN.md` lists the deferred protections. Decision 0015 stands.

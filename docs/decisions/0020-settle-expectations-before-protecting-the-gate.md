# 0020: Settle the expectations before protecting the gate

## Status

Accepted

## Context

A pull request can weaken the checks that judge the pull request: the coverage floor, the lint rules and the settings script are not protected files, and [decision 0015](0015-no-approval-gate-until-policy-bot.md) suspends approval in this repository. The owner wants to settle what the policy expects before making the protections hard to change. Date: 2026-12-26.

## Decision

State the expectations in the policy now, and defer their protection. An external GitHub App will protect this repository. The choice between policy-bot and a small custom app stays open until the gate is built. Agents keep pushing as the owner for now.

## Consequences

Project-wide. The policy says that an expected failure is never a pass and that an inline comment never excludes code from coverage, and a reviewer enforces both rules until a tool does. `PROJECT_PLAN.md` lists the deferred protections. Decision 0015 stands, and its exception ends when the external app enforces approval, whichever app is chosen. While agents push as the owner, no app can tell the approval of the owner from the approval of an agent, so the gate cannot start before agents have an identity of their own.

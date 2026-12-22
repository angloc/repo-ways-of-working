# Pull requests and decisions

Read before opening or reviewing a pull request, recording a decision or taking an exception.

## Pull requests

Every pull request leaves the repository working, coherent and releasable. Each pull request delivers one observable increment from the plan, or one maintenance change: a dependency update, a bug fix, or a correction to tooling or documents. Keep each increment as small as practical. Do not merge partial implementation, knowingly broken behaviour or speculative scaffolding that has no current use. The pull request leaves PROJECT_PLAN.md accurate.

The pull request description states the increment (or the maintenance reason), the red/green evidence, and, for a new dependency, the alternatives considered (including the standard library and existing dependencies), the maintenance state and the compatibility of the licence with the licence of the repository.

A pull request that changes a deliverable for a platform that CI cannot test merges only after a human reviewer approves the pull request, having tested the build from the pull request on that platform.

Each dependency update, and each weekly group of minor and patch updates, is an ordinary pull request. The pull request passes `make verify` and review, and changes `tech-stack` where a recorded version moves.

## Protected files

These files decide what the policy, CI and releases do: `POLICY.md`, `policy/`, `AGENTS.md`, the `Makefile`, `.github/` (workflows, `CODEOWNERS`, ruleset definitions, `dependabot.yml`) and the configuration of the documentation check. `.github/CODEOWNERS` names a human owner for each of them. A pull request that changes a protected file merges only after review by one of those owners.

Repository settings enforce this rule and the other rules of this policy:

- The default-branch ruleset (`.github/rulesets/default-branch.json`) requires a pull request, the `ci` check, one approving review and review by a code owner for each protected file, and blocks force-pushes and deletion. The approval count is at least 1: a count of 0 switches off the code-owner requirement.
- The tag ruleset (`.github/rulesets/tags.json`) limits the creation, change and deletion of `v*` tags to administrators.
- The environment `release` requires a human reviewer. Each publish job of the release workflow uses the environment.
- The default token of workflows is read-only. Secret scanning with push protection, and private vulnerability reporting, are on.

An agent never pushes as an identity that can approve or merge a change to a protected file, or change a ruleset. Give agents a separate account or app without administration permission. A repository whose agents still push as the owner records the interim as an exception (see below), with the bypass that the owner holds.

`scripts/protect-repository.sh` applies these settings, reads each setting back and is safe to run again. An administrator runs the script (`docs/developer/how-to/protect-the-repository.md`) before the first tag, because the first run of the release workflow creates the `release` environment without a reviewer. The administrator then confirms the settings on a scratch branch: a change to a protected file must not merge without review by a code owner, and a change to no protected file must not merge without one approval.

## Decisions

Record each significant decision in `docs/decisions/NNNN-slug.md`. Take the number after the highest number in use. Numbers may have gaps. Never reuse a number. Each record has the sections Status (`Proposed`, `Accepted`, `Rejected`, `Withdrawn` or `Superseded by NNNN`), Context, Decision and Consequences. The Consequences section names the module that encapsulates the decision, or states that the decision is project-wide.

Never edit an accepted record except the status, and except to repair a link or a clerical error that leaves the decision unchanged. A reversed decision gets a new record, and the old record is marked superseded. A decision record explains why; the knowledge base states the current result. Delivery history belongs to Git: commits, pull requests and release notes.

## Exceptions

An exception to the policy needs the approval of the user and an Accepted decision record. The Consequences section of the record names the policy rule and the scope of the exception. Within that scope, the record overrides the policy. AGENTS.md links to each such record.

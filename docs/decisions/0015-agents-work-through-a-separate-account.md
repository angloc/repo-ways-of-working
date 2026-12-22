# 0015: Do all agent work through a separate account

## Status

Proposed

## Context

Agents authenticate as the owner, under the exception of [decision 0009](0009-agents-push-as-the-owner.md). GitHub does not count the approval of a pull request by its author, so the owner can merge any pull request only through the bypass of the default-branch ruleset, and the bypass makes the approval requirement a click-through. The owner chose a second GitHub account that is not an owner, and wants all agent work to go through that account. The owner's own account stays the owner, the administrator and the only approver. Date: 2026-12-22.

## Decision

Register a separate agent account, invite the account to the repository as a collaborator without administration permission, and connect agents to the account. Chat and web sessions use the account that `/web-setup` connects, and the access of that account to several repositories is accepted. A standalone agent session uses a fine-grained token of the agent account, limited to one repository. The owner approves each pull request of the agent account as code owner. When the arrangement works, a new change ends decision 0009: the bypass entry leaves `.github/rulesets/default-branch.json`, the exception leaves `AGENTS.md`, and decision 0009 becomes `Superseded by 0015`.

## Consequences

Project-wide. The agent account can push branches and open pull requests. The agent account cannot change a ruleset, create a `v*` tag, run `scripts/protect-repository.sh` or approve its own pull request.

Not yet verified: the way to connect Claude Code on the web to another account. No test has tried `/web-setup` with a second account, and the documentation does not say whether `/web-setup` replaces an existing connection. Until the owner confirms that the agent account works, decision 0009 stays in force and this record stays `Proposed`. The [how-to](../developer/how-to/protect-the-repository.md#give-agents-their-own-account) gives the steps.

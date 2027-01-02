---
type: use-cases
title: Use cases
description: What a user of the skill does, and which use cases exist yet. Read before planning an increment or a user document.
---

# Use cases

## install-skill: Install the skill

A user adds the released zip to a chat platform or agent tool, so that the agent can follow the procedures.

Motivation: The skill cannot be used before the skill is installed, so this use case comes first.

Status: delivered

How-to: [Install the skill](../user/how-to/install-skill.md)

## set-up-new-repo: Set up a new repository

A user asks the agent to populate an empty repository with the policy, the documents, the tooling and the controls (Procedure A of the skill).

Motivation: A new repository starts compliant, with the source documents refactored into the structure and the gaps in the sources reported.

Status: delivered

How-to: [Set up a new repository](../user/how-to/set-up-new-repo.md)

## retrofit-existing-repo: Retrofit an existing repository

A user asks the agent to bring an existing repository to the current edition, treating the existing documents, code and tests as the sources, and to report the gaps first.

Motivation: Repositories that predate the way of working need the same structure without losing content.

Status: delivered

How-to: [Retrofit an existing repository](../user/how-to/retrofit-existing-repo.md)

## change-policy: Change the policy

A user changes the canonical text of the skill, raises the edition and releases a new version of the skill (Procedure B of the skill).

Motivation: The policy improves with use, and each change needs one place to be made and one number to identify the result.

Status: delivered

How-to: [Change the policy](../user/how-to/change-policy.md)

## propagate-policy: Propagate a policy change

A user names repositories, and the agent opens one pull request in each repository that brings the repository to the new edition.

Motivation: Repositories stay in step with the policy, and only the repositories that the user names change.

Status: delivered

How-to: [Propagate a policy change](../user/how-to/propagate-policy.md)

## check-repo: Check a repository

A user runs `doccheck` on a repository, usually through `make docs-check`, and gets the documentation rules that the repository breaks.

Motivation: Every repository follows the same rules without its own copy of the check, and a local edit of the policy shows.

Status: delivered

How-to: [Check a repository](../user/how-to/check-repo.md)

## audit-repo: Audit a repository

A user asks the agent to compare a repository with the current edition and to report the differences, without changing any file.

Motivation: The user learns how far a repository has drifted before deciding on a retrofit.

Status: not yet built

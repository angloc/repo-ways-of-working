# Project plan

## first-release: Release the skill

Benefit: A user can install the skill from one zip file and follow its procedures.
Deliver:
* Tag `v0.5.1-rc.1`, then `v0.5.1`, with `repo-way-of-working_<version>.zip`, `doccheck_<version>_linux_amd64` and `SHA256SUMS` on the release.
* User documents for each use case that the skill covers.
* A trial of the release candidate: install the zip on one major MCP client platform, then set up one new repository with the skill. The pull request records the platform and the result.
Docs: add docs/user/README.md, add docs/user/reference.md, add docs/user/how-to/check-repo.md, add docs/user/how-to/install-skill.md, add docs/user/how-to/set-up-new-repo.md, add docs/user/how-to/retrofit-existing-repo.md, add docs/user/how-to/change-policy.md, add docs/user/how-to/propagate-policy.md
Use cases: install-skill, set-up-new-repo, retrofit-existing-repo, change-policy, propagate-policy, check-repo
Publishes: the skill package `repo-way-of-working_<version>.zip` and `doccheck_<version>_linux_amd64`, with `SHA256SUMS`
Acceptance:
* The release candidate publishes a pre-release that holds the zip, `doccheck` and `SHA256SUMS`, with a provenance attestation.
* `make verify` passes, and the first line of the packaged `references/policy.md` equals the tag version.
* Each of the six use cases has its how-to and the status `delivered`.
* The result of the trial is recorded, and `open-questions` names each procedure that is released without a trial.
* A repository in another language runs the released `doccheck` through `make docs-check`.
Read first: [Architecture](docs/knowledge/architecture.md), [Platforms](docs/knowledge/platforms.md), [Use cases](docs/knowledge/use-cases.md)

## dev-image: Publish the shared development image

Benefit: A developer in any repository starts from a prebuilt image, so set-up takes minutes less.
Deliver:
* An image for amd64 as a manifest list, tagged with the edition (0.6.0), pinned by digest in the devcontainers, with `install` already run.
* Devcontainers that build from the image.
Docs: change docs/developer/how-to/set-up-environment.md
Use cases: none
Publishes: the development image
Acceptance:
* The image is published for amd64 under the edition tag, and the digest is recorded.
* A devcontainer built from the image passes `make verify`.
Read first: [Architecture](docs/knowledge/architecture.md), [Platforms](docs/knowledge/platforms.md)

## pr-review: Review pull requests against the policy

Benefit: Every pull request gets a review that names the policy rules that the pull request breaks.
Deliver:
* An agentic review workflow with its own identity, which cannot approve or merge a protected file.
Docs: change docs/developer/how-to/protect-the-repository.md
Use cases: none
Publishes: none
Acceptance:
* A pull request that breaks a policy rule receives a review comment that names the rule.
* The review identity has no permission to approve or merge a change to a protected file.
Read first: [Architecture](docs/knowledge/architecture.md), [Open questions](docs/knowledge/open-questions.md)

## Deferred

* The protection of the gate, once the expectations of the policy are settled ([decision 0020](docs/decisions/0020-settle-expectations-before-protecting-the-gate.md)):
  * an identity for agents that is not the owner, for example a second account;
  * an external GitHub App, policy-bot or a small custom app, that requires approval of the owner for the protected files, with `scripts/protect-repository.sh`, `skills/` and the lint and coverage configuration added to those files;
  * the coverage floor in the Makefile, and coverage that ignores inline exclusion comments;
  * a test run that fails on a test marked as an expected failure;
  * a settings script that compares every parameter of each ruleset with the ruleset file.
* Support for arm64.
* Switch the vulnerability check to `uv audit` when uv no longer marks the command as a preview.
* A script that shares build results between CI jobs, once the cumulative CI time exceeds about ten minutes.
* Criteria for browser coverage.
* An `evaluate` target that runs an agent on fixture tasks and checks the results, so that the how-tos of agent procedures can be verified (`policy/skills.md`).
* The `audit-repo` use case, as a read-only comparison of a repository with the current edition.

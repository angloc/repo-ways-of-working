---
type: open-questions
title: Open questions
description: Unresolved questions and known risks, with what each affects. Read before relying on a claim that nothing has tested.
---

# Open questions

## skills-ref is a demonstration

The validator `skills-ref` is not on PyPI, and its README says that the validator is for demonstration only. The repository pins a commit and runs the validator in `lint`. A defect in the validator could pass an invalid skill or reject a valid skill. Watch for a released validator and replace the pin.

## Ruleset behaviour is partly untested

Both rulesets are active on GitHub. The default-branch ruleset requires one approving review, because a count of 0 does not enforce `require_code_owner_review`. `scripts/protect-repository.sh` has run only against a fake `gh`, not against GitHub. Open: whether the script applies each setting on GitHub as the tests expect, whether the bypass entry of the default-branch ruleset lets the sole owner merge a pull request, and whether the tag ruleset limits `v*` tags to administrators. The scratch-branch check in [protect the repository](../developer/how-to/protect-the-repository.md) answers the second.

## The release environment has no reviewer yet

The `release` environment exists with no required reviewer, so the publish job of the release workflow runs without a human gate. Running `scripts/protect-repository.sh` sets the reviewer.

## Agents push as the owner

Until a separate agent identity exists, agents push as the owner, which breaks the policy rule that no agent can approve or merge a protected change. GitHub does not count the author's own approval, so the owner merges every pull request through the bypass of the default-branch ruleset. [Decision 0015](../decisions/0015-agents-work-through-a-separate-account.md) proposes a separate agent account, and the [how-to](../developer/how-to/protect-the-repository.md#give-agents-their-own-account) has not been run. [Decision 0009](../decisions/0009-agents-push-as-the-owner.md) records the exception. Ending the exception needs a separate account or app without administration permission.

## No platform has loaded the package yet

No test uploads the zip to a chat platform or an agent tool, and the manual evaluation before a release is not defined. Until then, the claim that the zip installs rests on the layout that the platforms document.

## Action pins in templates may go stale

The templates under `skills/repo-way-of-working/assets/templates/` pin actions to commit SHAs. `skilllint` checks the format of each pin and cannot tell whether the pin is current. Open: whether Dependabot proposes updates for files outside `.github/workflows/`. If not, a pin goes stale until someone updates the pin by hand.

## Dependabot configuration is unrun

The grouped weekly updates in `.github/dependabot.yml` have not run. The syntax follows the documentation of the `groups` option.

## npm settings come from search results

The controls in the JavaScript profile (`.npmrc` settings) name settings and versions that were read from search results, not run. No repository tests them yet.

## Where install documents belong

Rule 12 of the documentation check ties the how-to of each use case to `docs/user/how-to/<id>.md`. The `install-skill` use case concerns installing, which the audience rules otherwise place under `docs/installer/`. Until the owner decides, the how-to sits under user documents.

## The devcontainer image is not built in CI

CI does not build the devcontainer image, and no build of the image is confirmed. The `github-cli` feature that adds `gh` has not been tried. A broken `Dockerfile` or feature shows only when a developer opens the container.

## Other languages have no documentation check

This repository implements the documentation check in Python. A repository in another language builds its own check from the specification in the skill. A shared implementation is deferred.

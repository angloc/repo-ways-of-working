---
type: open-questions
title: Open questions
description: Unresolved questions and known risks, with what each affects. Read before relying on a claim that nothing has tested.
---

# Open questions

## skills-ref is a demonstration

The validator `skills-ref` is not on PyPI, and its README says that the validator is for demonstration only. The repository pins a commit and runs the validator in `lint`. A defect in the validator could pass an invalid skill or reject a valid skill. Watch for a released validator and replace the pin.

## Ruleset behaviour is partly untested

Both rulesets are active on GitHub. A count of 0 does not enforce `require_code_owner_review`, so the default-branch ruleset of this repository sets no approval (decision 0015). `scripts/protect-repository.sh` applies every setting on GitHub and reads each setting back. Open: whether the tag ruleset limits `v*` tags to administrators. The read-back compares only the state, the rule types and the approval count of a ruleset: a live ruleset without code-owner review, with an added bypass or without the `ci` check still passes.

## No approval gate on protected files

The default-branch ruleset of this repository requires no approval, so a pull request that changes a protected file merges without human review, and agents push as the owner. [Decision 0015](../decisions/0015-no-approval-gate-until-policy-bot.md) records the exception. An external GitHub App that posts a required check would restore approval for the protected paths ([decision 0020](../decisions/0020-settle-expectations-before-protecting-the-gate.md)). Open:

* Which app: policy-bot, or a small custom app. Policy-bot needs a public webhook address, and its README does not say that it supports personal accounts. A custom app could poll GitHub instead, and could run the checks with the Makefile and the lint configuration of the default branch, so that a pull request cannot weaken its own checks.
* Which identity agents use. By default policy-bot refuses the approval of the author, which refuses the owner while agents push as the owner. With `allow_author`, an agent could approve its own pull request.
* Where the app runs, and how the required check is tied to the app.

## No platform has loaded the package yet

No test uploads the zip to a chat platform or an agent tool, and the manual evaluation before a release is not defined. Until then, the claim that the zip installs rests on the layout that the platforms document.

## Some procedures are released without a trial

The release waits for a trial of `install-skill` and `set-up-new-repo` from a release candidate, on one platform and one new repository. The owner accepted that `retrofit-existing-repo`, `change-policy` and `propagate-policy` are released before anyone has run their how-tos from a released package. Until a trial, expect gaps in those three how-tos, and report each gap here.

## No security update has arrived yet

Dependabot security updates are on, and Dependabot has not yet proposed one. Open: whether Dependabot can propose a security fix while `exclude-newer` delays new versions in `uv`.

## Security settings of other languages are tried only on fixtures

The static security rules and the update delay of the Go, JavaScript and Rust profiles worked on small fixtures, except the npm delay (see the npm section). No repository uses the settings yet, so the number of false reports on real code is unknown. A first run of `gosec` compiles for one to two minutes, and the release workflow, which uses no cache, pays this cost each time.

## npm settings come from search results

The controls in the JavaScript profile (`.npmrc` settings) name settings and versions that were read from search results, not run. No repository tests them yet.

## The devcontainer image is not built in CI

CI does not build the devcontainer image, and no build of the image is confirmed. The `github-cli` feature that adds `gh` has not been tried. A broken `Dockerfile` or feature shows only when a developer opens the container.

## No repository runs the released doccheck yet

The template Makefile downloads `doccheck` from a release. The pre-release holds `doccheck`, and the published program passes on this repository, but no other repository has run the download through `make install` yet. The devcontainer of this repository takes Go from Debian and relies on `GOTOOLCHAIN=auto` to fetch the toolchain of `go.mod`; no build of the image confirms this.

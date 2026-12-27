---
type: architecture
title: Architecture
description: The modules, the design decision that each module hides, and how the release flows. Read before changing code or the layout of the skill.
---

# Architecture

The repository delivers one agent skill, `repo-way-of-working`. The skill holds the canonical policy text and the procedures that install the policy into other repositories. The repository also delivers `doccheck`, a Go program that applies the documentation rules of the policy to any repository. Python tooling checks the skill and packages the skill as a zip. The Makefile wires the tooling, CI runs the Makefile, and the release workflow publishes the zip.

Each module below hides one design decision. The decision records give the reasons.

```mermaid
flowchart LR
  skill["repo-way-of-working (skill text)"]
  doccheck --> markdown
  doccheck -->|compares installed copies| canonical
  canonical -->|embeds| skill
  packaging -->|reads| skill
  skilllint -->|reads| skill
  tagcheck -->|reads edition line| skill
```

Caption: The Python tooling reads the skill; `doccheck` carries the text of the skill inside the program.

## repo-way-of-working

* **Hides:** the canonical text of the policy, the add-ons, the language profiles, the templates and the two procedures, kept as one unit that other repositories install.
* **Role:** the source of truth. The root `POLICY.md` and `policy/` are installed copies of `references/`.
* **Interface:** the `description` and the instructions of `SKILL.md`; the files under `references/` and `assets/templates/`.
* **Decisions:** [0001](../decisions/0001-split-skill-into-references.md), [0002](../decisions/0002-edition-and-semantic-versioning.md), [0012](../decisions/0012-references-are-the-policy-source.md).
* **Code:** [skills/repo-way-of-working/](../../skills/repo-way-of-working/)

## tagcheck

* **Hides:** the tag format and the rule that the tag version equals the edition line of `POLICY.md`.
* **Role:** the one tag script. The release workflow and the tests call it.
* **Interface:** `check(tag, policy_file)` returns the errors; `python -m repoways.tagcheck <tag> <policy file>` exits 0, 1 or 2.
* **Decision:** [0003](../decisions/0003-tag-equals-edition.md).
* **Code:** [src/repoways/tagcheck/](../../src/repoways/tagcheck/)

## packaging

* **Hides:** the zip layout (one top-level directory, sorted entries, fixed timestamps) and the rewrites that make a skill self-contained: the version in `metadata.version` and in the edition line, and the copies of linked human documents.
* **Role:** `make package` builds each skill into `dist/<name>_<version>.zip`.
* **Interface:** `build_all(repo_root, version, out_dir)`; `python -m repoways.packaging <root> <version> <out>`.
* **Decisions:** [0003](../decisions/0003-tag-equals-edition.md), [0010](../decisions/0010-skill-naming-and-document-copies.md), [0011](../decisions/0011-zip-release-format.md).
* **Code:** [src/repoways/packaging/](../../src/repoways/packaging/), and [src/repoways/markdown/](../../src/repoways/markdown/), which finds the links of a document for `packaging`

## skilllint

* **Hides:** the mechanical checks that the Agent Skills validator does not make: size caps, paths that `SKILL.md` names, and the placeholders of actions in templates.
* **Role:** part of `make lint`.
* **Interface:** `check(skills_dir)` returns the errors; `python -m repoways.skilllint <skills directory>`.
* **Decision:** [0001](../decisions/0001-split-skill-into-references.md).
* **Code:** [src/repoways/skilllint/](../../src/repoways/skilllint/)

## canonical

* **Hides:** where the skill keeps each file that a repository installs verbatim.
* **Role:** gives `doccheck` the text of one edition. The text is embedded when the program is built.
* **Interface:** `Installed(name)` returns the canonical content of an installed file; `Edition()` returns the edition of the text.
* **Decisions:** [0012](../decisions/0012-references-are-the-policy-source.md), [0022](../decisions/0022-release-one-documentation-check.md).
* **Code:** [canonical.go](../../canonical.go), at the root of the repository, because Go embeds only files beneath the directory of the source file

## doccheck

* **Hides:** the rules of the documentation check and the way that each rule reads the repository.
* **Role:** `make docs-check`, here and in every repository that follows the policy. One source file for each area of rules. The file `content.go` holds the table of `policy/content.md` as data.
* **Interface:** `doccheck <repository> <dist directory> <version>` prints one line for each finding, starting with `rule N:`; exit status 0, 1 for findings and 2 when the check could not run. `Check(repo, dist, version)` is the same for Go code.
* **Decisions:** [0007](../decisions/0007-verified-examples.md), [0021](../decisions/0021-content-types-decide-the-elements.md), [0022](../decisions/0022-release-one-documentation-check.md).
* **Code:** [internal/doccheck/](../../internal/doccheck/), with the program in [cmd/doccheck/](../../cmd/doccheck/)

## markdown

* **Hides:** the Markdown parser and the rule that turns a heading into an anchor.
* **Role:** gives `doccheck` the links, the headings and the anchors of a document.
* **Interface:** `Links(document)`, `Headings(document)`, `Anchors(document)`.
* **Decision:** [0022](../decisions/0022-release-one-documentation-check.md).
* **Code:** [internal/markdown/](../../internal/markdown/)

## protect-repository

* **Hides:** the GitHub API calls, and the order and checks, that apply and confirm the repository settings of `policy/pull-request.md`: rulesets, the `release` environment, the workflow token, secret scanning, private vulnerability reporting and Dependabot security updates.
* **Role:** the one way to protect a repository. An administrator runs the script once in a Codespace, and again after a change to the ruleset files.
* **Interface:** `scripts/protect-repository.sh [OWNER/NAME]`; exit status 0 when every setting matches the repository files, 1 otherwise. The file is an installed copy of `assets/templates/protect-repository.sh`.
* **Decision:** [0014](../decisions/0014-bash-script-applies-repository-settings.md).
* **Code:** [scripts/](../../scripts/)

## Trust boundaries

### Released skill to the agent of a user

* **Crosses:** the skill text, which an agent follows with the permissions of the user, and the settings script, which the user runs as an administrator.
* **Risk:** a changed zip makes the agent or the script act against the user.
* **Control:** the publish job attests the checksums of the files that `build` tested.
* **Checked by:** no test. A user can compare the zip with `SHA256SUMS` and verify the attestation.

### Released doccheck to other repositories

* **Crosses:** a program that `make install` downloads and that CI runs on every pull request of the repository.
* **Risk:** a changed program hides findings, or acts with the rights of the CI job.
* **Control:** the Makefile of each repository pins the version and the SHA-256 of the program. The publish job attests the checksums.
* **Checked by:** no test in this repository. `make install` of each repository stops when the checksum differs.

### Settings script to the GitHub settings

* **Crosses:** the login of an administrator, which can change every setting of the repository.
* **Risk:** the script applies a weaker setting, or reports a weaker setting as correct.
* **Control:** the script stops without administration rights, ignores the integration token and reads settings back. The read-back does not compare every parameter ([open question](open-questions.md#ruleset-behaviour-is-partly-untested)).
* **Tested by:** `tests/scripts/test_protect_repository.py`, against a fake `gh`.

### Pull request to the protected files

* **Crosses:** changes from an agent that pushes as the owner.
* **Risk:** a change weakens the policy, the checks or the release.
* **Control:** none beyond the `ci` check, which the same pull request can change ([open question](open-questions.md#no-approval-gate-on-protected-files)). This departs from the policy ([decision 0015](../decisions/0015-no-approval-gate-until-policy-bot.md)).

## Release flow

A tag starts the release workflow. The `validate` job runs `tagcheck`. The `build` job runs `make verify`, which packages once and tests the result, and uploads `dist/`. The `publish-github-release` job needs the `release` environment, which waits for a human reviewer, attests the files and creates the release.

```mermaid
sequenceDiagram
  actor Owner
  participant Tag as v* tag
  participant V as validate
  participant B as build
  participant P as publish-github-release
  Owner->>Tag: push
  Tag->>V: tagcheck the tag against POLICY.md
  V->>B: make verify with VERSION_TAG
  B->>B: upload dist/ as an artifact
  B->>P: wait for the release environment
  Owner->>P: approve
  P->>P: attest dist/SHA256SUMS, then gh release create
```

Caption: The release publishes the bytes that `build` tested; a release candidate becomes a pre-release.

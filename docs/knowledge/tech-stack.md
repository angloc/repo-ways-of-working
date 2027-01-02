---
type: reference
title: Tech stack
description: The language, tools and services chosen for each component, with the reason. Read before adding a dependency or a tool.
---

# Tech stack

The manifests (`pyproject.toml`, `uv.lock`) and the Makefile hold versions and dependencies. This concept states choices and reasons only.

## Deliverable

* **Agent skill, in the Agent Skills format.** A directory with `SKILL.md`, `references/` and `assets/`. The open specification defines the format, and chat platforms and agent tools read the format.
* **Zip file.** The release format of a skill. Chat platforms take a zip with the skill folder at its root ([decision 0011](../decisions/0011-zip-release-format.md)).
* **Go, for `doccheck`.** One small static program runs in every repository without a language runtime ([decision 0022](../decisions/0022-release-one-documentation-check.md)).
* **goldmark.** Parses Markdown for `doccheck`. The standard library has no Markdown parser.
* **go.yaml.in/yaml.** Reads YAML frontmatter for `doccheck`. The standard library has no YAML parser.

## Tooling

* **Python, run through `uv`.** The repository owner chose the language. `uv` gives one locked environment ([decision 0013](../decisions/0013-python-uv-tooling.md)).
* **markdown-it-py.** Finds the links of a document for `packaging`. The standard library has no Markdown parser.
* **PyYAML.** Reads and writes the YAML frontmatter of a skill.
* **skills-ref.** The reference validator of the Agent Skills specification, taken from a pinned commit because PyPI does not carry the validator. Its README calls the validator a demonstration ([open question](open-questions.md#skills-ref-is-a-demonstration)).
* **Bash and shellcheck.** One supporting script applies the repository settings ([decision 0014](../decisions/0014-bash-script-applies-repository-settings.md)). The script needs only `gh`, and `shellcheck` lints the script.
* **ruff.** Formats, lints and applies the static security rules.
* **zizmor.** Checks the workflows and the workflow templates for security faults ([decision 0019](../decisions/0019-security-rules-extend-the-existing-policy.md)).
* **pytest, pytest-timeout and coverage.py.** Run the tests with a timeout, and measure statement coverage.
* **pip-audit and govulncheck.** Check the locked dependencies for known vulnerabilities.
* **staticcheck and gosec.** Lint the Go code and apply the static security rules.
* **jq.** Reads the report of `go test`. The tests of the script use `jq` to evaluate the filters that the script passes to `gh`.

## Delivery

* **GNU Make.** The one interface for developers, agents and CI.
* **GitHub Actions.** CI and the release workflow, with every action pinned to a commit SHA.
* **GitHub artifact attestations.** Provenance for released files.
* **Dependabot security updates.** Propose a fix for a dependency with a known vulnerability. No tool proposes other updates ([decision 0023](../decisions/0023-no-routine-updates-and-no-required-releases.md)).
* **Devcontainer on the official `python` image, with the GitHub CLI.** The place where developers run `make install`. The `github-cli` devcontainer feature adds `gh`.
* **GitHub CLI (`gh`).** Calls the GitHub API from the settings script and from the developer documents.

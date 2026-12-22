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

## Tooling

* **Python, run through `uv`.** The repository owner chose the language. `uv` gives one locked environment ([decision 0013](../decisions/0013-python-uv-tooling.md)).
* **markdown-it-py.** Parses Markdown for links and headings. The standard library has no Markdown parser.
* **PyYAML.** Reads YAML frontmatter and the configuration of the documentation check.
* **skills-ref.** The reference validator of the Agent Skills specification, taken from a pinned commit because PyPI does not carry the validator. Its README calls the validator a demonstration ([open question](open-questions.md#skills-ref-is-a-demonstration)).
* **ruff.** Formats and lints.
* **pytest, pytest-timeout and coverage.py.** Run the tests with a timeout, and measure statement coverage.
* **pip-audit.** Checks the locked dependencies for known vulnerabilities.

## Delivery

* **GNU Make.** The one interface for developers, agents and CI.
* **GitHub Actions.** CI and the release workflow, with every action pinned to a commit SHA.
* **GitHub artifact attestations.** Provenance for released files.
* **Dependabot.** Weekly grouped update pull requests for the actions and for the Python dependencies.
* **Devcontainer on the official `python` image.** The place where developers run `make install`.

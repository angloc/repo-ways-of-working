# 0013: Write the tooling in Python with uv

## Status

Accepted

## Context

The repository needs tooling for the documentation check, the tag check, packaging and the skill lint. The owner chose Python with uv. The reference validator of the Agent Skills specification is not on PyPI, and its README calls the validator a demonstration. Date: unknown.

## Decision

Write the tooling in Python under `src/repoways/`, with `uv` and a committed lock file. Reuse markdown-it-py to parse Markdown and PyYAML to read YAML. Pin `skills-ref` to a commit of the specification repository, because no released validator exists. Run each tool as `python -m repoways.<module>`, because the project is not installed (`package = false`) and no Python application is delivered. The version mapping of the Python profile applies to applications, so it does not apply here.

## Consequences

Project-wide. The risk of the demonstration validator is tracked in [open questions](../knowledge/open-questions.md#skills-ref-is-a-demonstration).

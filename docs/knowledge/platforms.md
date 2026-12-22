---
type: reference
title: Platforms
description: The files that a release delivers, and how each platform is tested. Read before changing the package target or the release workflow.
---

# Platforms

## All platforms

A skill is text, so one file serves every platform.

* `repo-way-of-working_<version>.zip` - The skill package: one top-level directory `repo-way-of-working/` with `SKILL.md`, `references/` and `assets/`, and the version in `metadata.version` and in the edition line of `references/policy.md`.

Tested by: the `lint` and `test` jobs of CI check the structure of the zip. A manual evaluation on at least one major MCP client platform, before each release and recorded in the pull request, checks that an agent follows the instructions. The evaluation is manual and not yet defined ([open question](open-questions.md#no-platform-has-loaded-the-package-yet)).

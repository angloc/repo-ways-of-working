# 0010: Name skills by product and copy linked documents into the package

## Status

Accepted

## Context

Users install the skills of many products into one platform, so names must not collide. An installed skill has no repository, so a link to a repository document breaks. Date: unknown.

## Decision

Name each skill `<product>-<purpose>` (for example `recli-operate`), with the name equal to the directory name. `package` copies each Markdown document that a skill links to, and each document that a copied document links to, into `references/` of the packaged skill, rewrites each link to the copy, and fails on a link to a file that is not a Markdown document under `docs/`. Section 4 of the policy names the agent documents `skills/<product>-operate/SKILL.md` and `skills/<product>-install/SKILL.md`.

## Consequences

The `packaging` module implements the copy and the failure.

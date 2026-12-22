# 0001: Split the skill into SKILL.md, references and assets

## Status

Accepted

## Context

The skill started as one `SKILL.md` of about 100 KB, which is about 25 to 29 thousand tokens. The Agent Skills specification recommends under 5,000 tokens and 500 lines for the body. The owner asked for the canonical text to move into separate files. An earlier split into separate skills had been merged into one skill, and this decision keeps one skill. Date: unknown.

## Decision

`SKILL.md` holds the preamble, the install tables, Procedure A, Procedure B and the section on analytical projects. The policy, the add-ons, the language profiles and the specification of the documentation check sit in `references/`. The templates sit in `assets/templates/` with flat names and no hidden directories, and a table in `SKILL.md` maps each template to its destination. Files are installed with `cp` and never retyped. `SKILL.md` stays within 500 lines and 20,480 bytes, each file under `references/` within 20,480 bytes, and a reference file of more than 100 lines opens with a list of contents.

## Consequences

The `repo-way-of-working` module (the skill) holds the split. The `skilllint` module enforces the size caps.

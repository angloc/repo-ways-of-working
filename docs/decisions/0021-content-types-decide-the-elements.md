# 0021: Let declared content types decide the elements of a repository

## Status

Accepted

## Context

The policy asked every repository for elements that only some repositories need: a release workflow with nothing to release, use cases without a product, and agent skills for every audience. The conditions that limited an element were spread over six files of the skill. Three repositories were compared with a draft table: farmgate (a released product), recli (a service that is deployed from source, without tags) and solartide (research). The solartide repository holds no project files yet, so solartide was judged from the description of the project only. Date: 2026-12-26.

## Decision

`AGENTS.md` declares the content types in one line. `policy/content.md` lists the base set and, in one row for each content type, the elements that the type adds. The rows only add, and no other file says which repositories have an element. A table with one row for each type is shorter than a matrix of types against elements, because most cells of the matrix would be empty.

Agent skills are a choice of the plan, not a duty of every product. The CI rules move from `policy/release.md` to `policy/ci.md`, because every repository has CI and not every repository releases.

## Consequences

Project-wide. The `doccheck` module enforces the table (rules 8 and 15), and the module holds the table a second time as data: a change to one needs a change to the other. This repository declares no `install` type and delivers no operating skill, so the exceptions of decisions 0017 and 0018 are no longer needed. A compliant repository fails the documentation check until the repository declares its content types, so the edition is 0.4.0.

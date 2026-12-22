# 0011: Release each skill as a zip with one version for the repository

## Status

Accepted

## Context

No formal standard packages skills. The open specification defines only the directory. claude.ai and Claude Desktop take a zip with the skill folder as its root, Claude Code uses directories, and the `.skill` extension is a renamed zip by convention. Date: unknown.

## Decision

`package` writes `dist/<name>_<version>.zip` for each skill, with one top-level directory `<name>/`, sorted entries and fixed timestamps, so that the same inputs give the same bytes. The release carries `.zip` files, not `.skill` files. Every skill of a repository carries the version of the product, which is the version of the tag.

## Consequences

The `packaging` module writes the zip.

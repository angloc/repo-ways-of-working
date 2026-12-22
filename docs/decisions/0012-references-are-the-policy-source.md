# 0012: Treat references as the source of the installed policy

## Status

Accepted

## Context

This repository both holds the canonical policy text and installs the policy for itself. Two copies can drift. The owner chose `skills/repo-way-of-working/references/` as the source and the root `POLICY.md` and `policy/` as installed copies. Date: unknown.

## Decision

Edit the canonical text only under `skills/repo-way-of-working/references/` and `assets/`. Copy the changed file to its installed path, and record the SHA-256 in `docs/doccheck.yaml`. The configuration also maps each installed file to its source, and the documentation check compares each pair byte for byte, in addition to the recorded hash.

## Consequences

The `doccheck` module compares the files. The `repo-way-of-working` module holds the source.

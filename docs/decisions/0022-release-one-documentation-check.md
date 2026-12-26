# 0022: Release one documentation check as a Go program

## Status

Accepted

## Context

Procedure A told each repository to build its own documentation check from a specification. Two implementations existed, here (Python) and in farmgate (Python), and the two already enforced different rules. The hashes that detected a local edit of the policy sat beside the policy, so an edit could record its own hash. The owner chose a self-contained Go program: a program that needs `uv` or Python puts a tool into every repository, and a bundled Python program is large and complex. In a trial, the bundled Python program had 13 MB and the Go program 3 MB. Date: 2026-12-26.

## Decision

This repository releases `doccheck` for Linux amd64 with the version of the edition. The program embeds the text of the edition and compares the installed files with that text, so no repository records hashes, and the configuration `docs/doccheck.yaml` of [decision 0012](0012-references-are-the-policy-source.md) is gone. The comparison also covers `scripts/protect-repository.sh`, which an administrator runs. A repository pins the version through the edition line of `POLICY.md` and pins the checksum in its Makefile.

The Python check is removed. The other tooling stays in Python ([decision 0013](0013-python-uv-tooling.md)).

## Consequences

The `doccheck`, `canonical` and `markdown` modules hold the decision. This repository now holds two languages. A repository cannot take an edition before the edition is released. A new language profile needs a release before a repository can use the profile. The edition is 0.5.0, because a repository with its own check must replace the check.

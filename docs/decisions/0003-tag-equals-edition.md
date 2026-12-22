# 0003: Make the release tag equal to the edition

## Status

Accepted

## Context

The repository delivers the policy, so the version of the release and the edition of the policy are one number. The owner ruled that the tag and the edition are one number, and that every display of a version in a released file matches the release tag. Date: unknown.

## Decision

The tag script fails when the version of the tag, without a release-candidate suffix, differs from the edition line of `POLICY.md`. `package` writes the full tag version, including `-rc.N`, to `metadata.version` and to the first line of the packaged `references/policy.md`, so that a release candidate shows the full tag. Section 7 of the policy states the general rule: any other version number that a released deliverable shows or records is the version of the tag without the leading `v`, and a test asserts each such number.

## Consequences

The `tagcheck` module enforces the equality. The `packaging` module writes the version into the packaged files.

# 0002: Record the edition of the way of working in POLICY.md

## Status

Accepted

## Context

Repositories that install the policy need to know which text they hold. The owner asked for the edition to be recorded in the repository, for Semantic Versioning, and for the major number to stay 0 until a first stable edition. Date: unknown.

## Decision

The first line of `POLICY.md` is `Way-of-working edition: <SemVer>`. The major number stays 0 until the way of working has a first stable edition. While the major number is 0, raise the minor number for a change that can make a compliant repository fail `make verify` or review, and raise the patch number for every other change. This edition is 0.2.0. Rule 13 of the documentation check tests the line.

## Consequences

Project-wide. The `doccheck` module checks the line.

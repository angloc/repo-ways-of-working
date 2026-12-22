# 0007: End each how-to and tutorial with a verification line

## Status

Accepted

## Context

A how-to that nobody runs drifts from the product. The owner accepted the line `Verified by:` for the document that a test runs. Date: unknown.

## Decision

Each how-to and each tutorial ends with `Verified by: <paths>`, where each path is a test that runs the steps, or with `Not verified: <reason>`. Rule 11 of the documentation check tests that the line exists and that each path exists.

## Consequences

The `doccheck` module implements rule 11.

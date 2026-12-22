# 0005: Split verify into parallel jobs within a ten-minute budget

## Status

Accepted

## Context

CI time delays every pull request. The owner ruled that CI reuse is optional while the cumulative CI time stays under about ten minutes, and that parallelism is maximised. Date: unknown.

## Decision

`verify` is the union of `check-format`, `lint`, `vulnerability-check`, `test` and `docs-check`. CI runs each part as a job of its own. `test` includes the coverage floor, and `docs-check` depends on `package`. A script that shares build results between jobs is not required until the cumulative time exceeds about ten minutes.

## Consequences

Project-wide. The Makefile and `.github/workflows/ci.yml` carry the split.

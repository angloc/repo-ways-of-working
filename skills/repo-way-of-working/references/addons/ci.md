# Continuous integration

Read before changing a workflow, or the time that CI takes.

## Workflow

`.github/workflows/ci.yml` keeps these invariants:

- CI triggers on `pull_request` and on `push` to the default branch, sets `permissions: contents: read`, and never uses `pull_request_target`.
- CI pins every action to a full commit SHA, with the tag in a comment. The updater keeps the SHA and the comment together.
- Each checkout sets `persist-credentials: false`, except in a job that pushes with the token.
- `zizmor` checks `.github/` offline as part of `lint`, with the configuration `.github/zizmor.yml`.
- Each job that runs a Make target other than `install` runs `make install` first. CI runs each part of `verify` (`check-format`, `lint`, `vulnerability-check`, `test`, `docs-check`) as a job of its own, so that the parts run in parallel, and runs no part twice. Split a job that takes much longer than the other jobs. Further tiers are separate jobs. A newer run for the same pull request cancels the older run.
- A final `ci` job needs every other job, runs with `if: always()`, and fails unless every needed job succeeded. A skipped, cancelled or failed dependency is a failure.
- The default-branch ruleset requires `ci` (`policy/pull-request.md`).

## CI budget

The CI budget is ten minutes of cumulative duration: the sum of the durations of the jobs of one `ci` run, not the elapsed time. Parallel jobs add set-up time to the sum, so cache toolchains and downloads. The release workflow is the exception: it restores no shared cache, because a run of another workflow could have written the cache. While the cumulative duration stays under the budget, run every job on every event and reuse no result.

When the cumulative duration reaches the budget, reduce repeated work, and record the mechanism in a decision record:

- Build `dist/` once, in one job, and pass `dist/` to the jobs that need `dist/` as a workflow artifact.
- On a push to the default branch, skip a job whose result already exists for an equivalent tree.
- In the release workflow, run `make test` in `build` in place of `make verify`, after `validate` confirms that `ci` succeeded for the tagged commit.
- For a draft pull request, run only `check-format`.

Reuse a result only for an equivalent input: the same tree, the same runner image and the same tool pins. Never reuse the result of `vulnerability-check`, because new advisories change the result without a change to the code. Keep a long benchmark in a separate job that `ci` does not need.

Dependabot or Renovate proposes updates to the GitHub Actions pins, to the base images and to the dependencies of each language profile, lock file included. Each update waits three days (`POLICY.md` section 3): Dependabot waits three days by default for every update that is not a security update, and Renovate needs `minimumReleaseAge`. Each week, one pull request for each ecosystem carries the minor and patch updates. Each major update is a separate pull request.

# 0019: Extend the existing policy with security rules

## Status

Accepted

## Context

The policy had no static security rules, no check of workflows, no record of trust boundaries and a wait for new versions in npm only. A shell injection in Python passed `make verify`. Operation of running services is out of scope for the policy at present. Date: 2026-12-26.

## Decision

Extend the existing files, with no security add-on:

- The `architecture` concept lists the trust boundaries. No separate threat model exists.
- `lint` includes the static security rules of each language profile, and `zizmor` for `.github/`.
- A new version of a dependency waits three days in every language that has a setting for the wait.
- Base images are pinned by digest. The release workflow restores no shared cache.

CodeQL stays optional, because GitHub offers code scanning only for public repositories and for organisations that pay for Code Security. A software bill of materials waits until a user needs one.

## Consequences

Project-wide. The policy, the release and knowledge add-ons, the language profiles and the templates carry the rules. A compliant repository can fail `make verify` after the change, so the edition is 0.3.0.

# Bash profile

Scope: supporting scripts. Repository tooling (checker, tag script, tests) is written in another language.

- Format: none.
- Lint: `shellcheck`.
- Static security rules: none beyond `shellcheck`.
- Test: none.
- Skipped tests: none.
- Coverage: none; no coverage floor applies.
- Platform selection: none.
- Vulnerabilities: none.
- Update delay: none.
- Code: one script for each entry point in `scripts/`, with a header comment that states the purpose. Shared functions live in one sourced library file. Each script starts with `#!/usr/bin/env bash` and `set -euo pipefail`, and quotes every expansion.
- Install: the base image is a Debian image. `install` reads `Makefile` and installs `shellcheck`.
- Version mapping: none.

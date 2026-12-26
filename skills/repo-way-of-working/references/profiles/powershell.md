# PowerShell profile

Scope: supporting scripts. Repository tooling (checker, tag script) is written in another language.

- Format: none.
- Lint: PSScriptAnalyzer.
- Static security rules: the security rules of PSScriptAnalyzer, which are on by default.
- Test: Pester. Timeout: none.
- Skipped tests: the Pester result reports skipped tests.
- Coverage: Pester code coverage.
- Platform selection: none.
- Vulnerabilities: none.
- Update delay: none.
- Code: one module under `src/<Module>/` for each module, named for the decision that the module hides. `Public/` and `Private/` hold one function for each file. Each public function has comment-based help (`.SYNOPSIS`) that states the current purpose. The `.psm1` file of each module opens with the head comment of the module. Pester tests live in `tests/`, with shared setup in `BeforeAll` blocks and shared helper functions in one helper file.
- Install: the base image is the official `mcr.microsoft.com/powershell` image. `install` reads `Makefile` and installs Pester and PSScriptAnalyzer at pinned versions.
- Version mapping: none.

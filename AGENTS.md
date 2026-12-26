# Agent rules

Read POLICY.md.

Content: code:go, code:python, product, release, skill

## Project
This repository builds and releases the agent skill `repo-way-of-working` and the program `doccheck`. The skill holds the canonical development policy and the procedures that install the policy into other repositories. `doccheck` applies the documentation rules of the policy to a repository. The repository follows its own policy, so the root `POLICY.md` and `policy/` are installed copies of the skill text.

## Mandates
- **Edit the source, never the copy.** Change canonical text only under `skills/repo-way-of-working/references/` and `skills/repo-way-of-working/assets/`. Then copy the changed file to its installed path (`POLICY.md`, `policy/<name>.md` or `scripts/protect-repository.sh`). `make docs-check` compares the two. Rationale: [decision 0012](docs/decisions/0012-references-are-the-policy-source.md).
- **Raise the edition with every change to the source.** Change the first line of `skills/repo-way-of-working/references/policy.md`, and the installed copy, by the rule in [decision 0002](docs/decisions/0002-edition-and-semantic-versioning.md).
- **Keep the rules in step.** A change to `references/docs-check-spec.md`, or to the table of `references/addons/content.md`, changes `internal/doccheck/` in the same commit. Rationale: [decision 0022](docs/decisions/0022-release-one-documentation-check.md).
- **Release tag equals edition.** Push `v<edition>` only. The tag script rejects any other tag. Rationale: [decision 0003](docs/decisions/0003-tag-equals-edition.md).
- **Propagate only on request.** Change another repository only when the user names the repository.
- **Keep the skill within the size caps.** `make lint` enforces the caps of `policy/skills.md`. Rationale: [decision 0001](docs/decisions/0001-split-skill-into-references.md).

## Exceptions
- No approval gate until an external app enforces approval, and agents push as the owner: [decision 0015](docs/decisions/0015-no-approval-gate-until-policy-bot.md), [decision 0020](docs/decisions/0020-settle-expectations-before-protecting-the-gate.md).

## Commands
Make sets `PYTHONPATH` and runs Python through `uv`. Call `make` targets, never `python` directly. Run `DEDICATED_ENVIRONMENT=1 make install` only in a container or a dedicated virtual machine.

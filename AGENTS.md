# Agent rules

Read POLICY.md.

## Project
This repository builds and releases the agent skill `repo-way-of-working`. The skill holds the canonical development policy and the procedures that install the policy into other repositories. The repository follows its own policy, so the root `POLICY.md` and `policy/` are installed copies of the skill text.

## Mandates
- **Edit the source, never the copy.** Change canonical text only under `skills/repo-way-of-working/references/` and `skills/repo-way-of-working/assets/`. Then copy the changed file to its installed path (`POLICY.md` or `policy/<name>.md`) and record its `sha256sum` in `docs/doccheck.yaml`. Rationale: [decision 0012](docs/decisions/0012-references-are-the-policy-source.md).
- **Raise the edition with every change to the source.** Change the first line of `skills/repo-way-of-working/references/policy.md`, and the installed copy, by the rule in [decision 0002](docs/decisions/0002-edition-and-semantic-versioning.md).
- **Release tag equals edition.** Push `v<edition>` only. The tag script rejects any other tag. Rationale: [decision 0003](docs/decisions/0003-tag-equals-edition.md).
- **Propagate only on request.** Change another repository only when the user names the repository.
- **Keep the skill within the size caps.** `make lint` enforces the caps of `policy/skills.md`. Rationale: [decision 0001](docs/decisions/0001-split-skill-into-references.md).

## Exceptions
- Agents push as the owner for now: [decision 0009](docs/decisions/0009-agents-push-as-the-owner.md).

## Commands
Make sets `PYTHONPATH` and runs Python through `uv`. Call `make` targets, never `python` directly. Run `DEDICATED_ENVIRONMENT=1 make install` only in a container or a dedicated virtual machine.

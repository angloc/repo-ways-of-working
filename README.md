# repo-ways-of-working

The angloc way of working, delivered as an agent skill. The skill installs one development policy into a GitHub repository: the policy text, add-ons for pull requests, releases, knowledge and documents, a profile for each language, and the files that CI, releases and repository controls need. The skill also holds the procedure for a new repository, and the procedure for changing the policy and bringing other repositories to the new edition.

## Current state

The skill text is at edition 0.5.1. Only pre-releases exist so far. The [user documents](docs/user/README.md) cover each delivered [use case](docs/knowledge/use-cases.md); the [open questions](docs/knowledge/open-questions.md#some-procedures-are-released-without-a-trial) name the procedures that nobody has tried from a release. A release holds `repo-way-of-working_<version>.zip` and `doccheck_<version>_linux_amd64`, the documentation check for every repository that follows the policy. No licence has been chosen.

## Check the repository

Work in the devcontainer, or in a dedicated virtual machine with `DEDICATED_ENVIRONMENT=1`. Then run:

```
make install
make verify
```

`make verify` checks the format, lints, audits the dependencies, runs the tests and checks the documents.

## Where to look

* [User documents](docs/user/README.md) - How to install and use the skill.
* [Developer documents](docs/developer/README.md) - How to set up, which Make targets exist, and how to protect the repository.
* [Knowledge base](docs/knowledge/index.md) - The architecture, the tech stack and the open questions.
* [Project plan](PROJECT_PLAN.md) - What comes next.
* [Decisions](docs/decisions/0001-split-skill-into-references.md) - Why the repository is the way it is. Start at record 0001.
* [Agent rules](AGENTS.md) - The mandates for agents.

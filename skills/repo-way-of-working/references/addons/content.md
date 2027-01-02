# Content types

Read when a repository starts, and before adding or removing a content type.

The content of a repository decides which elements the repository has. `AGENTS.md` declares the content types in one line, for example `Content: code:python, product, release`. A repository with none of the types writes `Content: none`.

Every repository has the base set: `POLICY.md`, the add-ons `ci`, `content`, `docs`, `knowledge` and `pull-request`, the Bash profile (for `scripts/protect-repository.sh`), `AGENTS.md`, `CLAUDE.md`, `README.md`, `PROJECT_PLAN.md`, decision records, the `open-questions` concept, the developer documents, the devcontainer, the Makefile, CI and the repository controls (`policy/pull-request.md`).

Each declared type adds the elements of one row:

| Type | Declare the type when | Adds |
| --- | --- | --- |
| `code:<language>` | the repository holds source code in the language, other than the settings script | `policy/<language>.md`, and the concepts `architecture` and `tech-stack` |
| `product` | the repository delivers software, a service or a skill for someone to use | the `use-cases` concept and the user documents |
| `release` | a version tag publishes something | `policy/release.md`, the target `package`, the tag script, the release workflow and the `platforms` concept |
| `install` (needs `product`) | setting up the product is a separate job from using the product | the installer documents |
| `skill` | the repository delivers agent skills | `policy/skills.md` and `skills/` |
| `pages` | the repository delivers web pages or code that runs in a browser | `policy/web.md` |
| `analysis` | the repository produces analytical findings | `policy/rap.md` |
| `experiment` (needs `analysis`) | the repository runs experiments to support findings | `policy/research.md` |

Rules:

- Declare the types. Never infer a type from the files. The user confirms the declaration.
- The rows only add. The elements of a repository are the base set and the rows of the declared types.
- Do not create an element of a row whose type is not declared. A repository may hold other files and knowledge concepts that this table does not name.
- This table is the only place that says which repositories have an element. The other files of the policy say how to build and keep the element, and apply only where the repository has the element.
- The pull request that brings the first content of a type changes the `Content:` line and adds the elements of the row. The pull request that removes the last content of a type removes both. An audience document still waits for the increment that first needs the document.

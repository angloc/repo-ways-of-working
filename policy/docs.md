# Audience documents

Read before adding or changing a document under `docs/user/`, `docs/installer/` or `docs/developer/`, or before adding or changing a use case.

Each audience document answers one kind of question from the reader, after Diátaxis (https://diataxis.fr). When a passage answers a different kind of question, move the passage to the document for that kind of question, and link to the passage from the old place. `policy/content.md` says which audiences the repository has. The column Required applies to those audiences.

## User documents

| Path | Question of the reader | Holds | Does not hold | Required |
| --- | --- | --- | --- | --- |
| `docs/user/README.md` | Where do I look? | What the product does, who the product is for, and a link to every other user document with one line that says when to read the document | Procedures | Yes |
| `docs/user/reference.md` | What exactly is this? | Every command, option, setting and error of the delivered interface, in the order of the interface; an error that needs an action of the reader links to the fix how-to | Procedures, advice | When the delivered interface has a command, an option, a setting or an error to state |
| `docs/user/how-to/<use-case-id>.md` | How do I do this? | One goal: prerequisites, numbered steps, how to tell that the steps worked | Teaching, rationale | One for each delivered use case |
| `docs/user/how-to/fix-<symptom>.md` | Why does this not work? | The symptom as the reader sees the symptom (a message or a behaviour), the cause, the steps that fix the problem, how to tell that the fix worked | Problems that nobody has met | When a problem that the reader can fix has been met |
| `docs/user/tutorial.md` | Can you show me? | One end-to-end path for a new user, with the expected output of each step | Choices, alternatives, complete option lists | When an increment needs a tutorial |
| `docs/user/explanation.md` | How should I think about this? | The mental model that a user needs to use the product well | Procedures, internals, the rationale for design decisions | When an increment needs an explanation |

## Installer documents

| Path | Question of the reader | Holds | Does not hold | Required |
| --- | --- | --- | --- | --- |
| `docs/installer/README.md` | Where do I look? | What an installation consists of, and a link to every other installer document with one line that says when to read the document | Procedures | Yes |
| `docs/installer/reference.md` | What does the product need? | Requirements, installation settings, installed files and their locations | Procedures, advice | Yes |
| `docs/installer/how-to/install.md`, `upgrade.md` and `uninstall.md` | How do I install, upgrade or remove the product? | One goal in each file: prerequisites, numbered steps, how to tell that the steps worked | Teaching, rationale | Each of the three that applies to the deliverables |
| `docs/installer/how-to/fix-<symptom>.md` | Why does the installation not work? | The symptom as the reader sees the symptom, the cause, the steps that fix the problem, how to tell that the fix worked | Problems that nobody has met | When a problem that the reader can fix has been met |

Installer documents have no tutorial and no explanation.

## Developer documents

Developer documents hold the procedures. `docs/knowledge/` holds the design and serves as the explanation, so developers have no tutorial and no explanation document.

| Path | Question of the reader | Holds | Does not hold | Required |
| --- | --- | --- | --- | --- |
| `docs/developer/README.md` | Where do I look? | What developing the repository involves, and a link to every other developer document and to `docs/knowledge/index.md`, each with one line that says when to read the document | Procedures | From the first increment |
| `docs/developer/reference.md` | What does each Make target do? | Every Make target, standard and added: what the target does, when to run the target, what the target needs | Procedures, advice | From the first increment |
| `docs/developer/how-to/set-up-environment.md` | How do I start developing? | Opening the devcontainer, or preparing a dedicated virtual machine, then `make install` and `make verify` | Teaching, rationale | From the first increment |
| `docs/developer/how-to/protect-the-repository.md` | How do I protect the repository? | How to run `scripts/protect-repository.sh`, what the script sets, and the scratch-branch check | Teaching, rationale | From the first increment |
| `docs/developer/how-to/fix-<symptom>.md` | Why does the build, the test run or CI not work? | The symptom as the reader sees the symptom, the cause, the steps that fix the problem, how to tell that the fix worked | Problems that nobody has met | When a problem that the reader can fix has been met |

## Use cases

The `use-cases` concept (`policy/knowledge.md`) lists the major use cases of the product. Each delivered use case has the user how-to `docs/user/how-to/<id>.md`, where `<id>` is the id of the use case. The how-to is the recipe for the use case. A use case that is not yet built has no how-to. The increment that delivers the use case adds the how-to, sets the status of the use case to `delivered` and names the use case in the `Use cases:` line of the increment, in the same pull request.

## Verified examples

Each how-to and each tutorial ends with one of these lines:

- `Verified by: <path>`, with one or more paths separated by commas. Each path is a test that runs the steps of the document through the delivered interface (`POLICY.md` section 5), against the built deliverable.
- `Not verified: <reason>`. Use this line for a step that no test can run: a graphical step, a step that needs an external account, or a step on a platform that CI cannot run. Test every other step.

A verifying test follows these rules:

- The test takes each example input from a file under `tests/` that the document quotes. When an example changes, change the file and the quotation in the same commit.
- The test checks the result that the document says to expect: output, written files and exit status.
- The test never executes a code block of the document.

A change that alters a step updates the document and the verifying test in the same commit.

## Keeping documents in step

Apply `POLICY.md` section 4 as follows. Update these documents in the same commit as the change:

| Change | Update |
| --- | --- |
| Behaviour, option, setting or error of the delivered interface | The user reference, each affected user how-to and each affected use case |
| Installation, upgrade, removal, requirement or file location | The installer documents |
| Make target, devcontainer, toolchain or CI step | The developer reference and the set-up how-to |
| A problem that the reader can fix | A fix how-to, and a link to the fix how-to from the reference entry of the error |

## Rules

- `docs/user/`, `docs/installer/` and `docs/developer/` hold only the paths in the tables above.
- Name each use case and each how-to for the goal of the reader, verb first (`export-results`, not `export`). Name a fix how-to for the symptom.
- Start a how-to with the goal as the heading. A how-to that needs a second goal becomes two how-tos.
- A how-to names only the options that the steps use, and links to the reference for the other options.
- State each fact about the delivered interface in the reference. A tutorial or a how-to repeats a fact only where the reader needs the fact to complete a step.
- Internals belong in `docs/knowledge/`. The rationale for a decision belongs in `docs/decisions/`.
- An agent document links to the specific how-to or reference section, not to the `README.md` of the audience.

## Checks

`make docs-check` checks that every file under the three directories has a permitted path, that the `README.md` of the audience links to every file of the audience, that every delivered use case links to a how-to that exists, that every how-to and tutorial ends with a `Verified by:` line whose paths exist or with a `Not verified:` line, and that every relative link and fragment resolves. `make docs-check` does not judge content. The reviewer rejects a change that puts content in the wrong document, leaves the reference incomplete for the delivered interface, leaves a Make target undescribed, or leaves a how-to that no longer works, or a verifying test that no longer covers the steps of its how-to.

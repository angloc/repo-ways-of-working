---
name: "repo-way-of-working"
description: "Set up a new repository with the angloc way of working and refactor the project's documents into that structure; or change the development policy and propagate the change to existing repositories."
---

# Repo way of working

Two procedures. Procedure A: populate new, empty repository and refactor all existing project documentation (specs, notes, drafts) into the angloc structure. Procedure B: change the policy and propagate the change.

The canonical text sits in files beside this file. Paths in this file are relative to the directory that holds this file. Read `references/policy.md` before either procedure. Read any other file only when a step names the file, or when `POLICY.md` says to read the file. Do not read the whole set.

## Files that the procedures install verbatim

Copy each file with `cp`. Never retype, paraphrase or edit an installed copy.

| Source file | Installed as | Install |
| --- | --- | --- |
| `references/policy.md` | `POLICY.md` | Always. The policy is the core: rules for every commit. The policy opens with the purpose, and the first line records the edition of the way of working. |
| `references/addons/<name>.md` | `policy/<name>.md` | `docs`, `knowledge`, `pull-request` and `release` always. `web` only where the repository delivers pages or runs code in a browser. `rap` only for a project with analytical scope (section Analytical projects). `research` only where the scope includes experimental research, together with `rap`. Add-ons hold rules for one task. `POLICY.md` says when to read each add-on. |
| `references/profiles/<language>.md` | `policy/<language>.md` | One file for each language of the repository: `go`, `python`, `javascript`, `rust`, `bash` or `powershell`. Also `bash` in every repository, for `scripts/protect-repository.sh`. Also `skills` for each repository that delivers agent skills, which includes each repository with a user or installer audience (`POLICY.md` section 4). |

## Files that the procedures use to build repository files

`references/docs-check-spec.md` specifies the documentation check that Procedure A builds.

The files in `assets/templates/` are starting files, not verbatim copies. Fill the placeholders and adapt the file to the repository, then write the file at the path in the second column. `protect-repository.sh` has no placeholders: copy the file verbatim and make the file executable.

| File in `assets/templates/` | Written to |
| --- | --- |
| `devcontainer.json` | `.devcontainer/devcontainer.json` |
| `devcontainer.Dockerfile` | `.devcontainer/Dockerfile` |
| `gitignore` | `.gitignore` |
| `gitattributes` | `.gitattributes` |
| `Makefile` | `Makefile` |
| `ci.yml` | `.github/workflows/ci.yml` |
| `release.yml` | `.github/workflows/release.yml` |
| `dependabot.yml` | `.github/dependabot.yml` |
| `zizmor.yml` | `.github/zizmor.yml` |
| `CODEOWNERS` | `.github/CODEOWNERS` |
| `ruleset-default-branch.json` | `.github/rulesets/default-branch.json` |
| `ruleset-tags.json` | `.github/rulesets/tags.json` |
| `protect-repository.sh` | `scripts/protect-repository.sh` |

User prefers consultation to assumption. Ambiguous: ask. Suggestions welcome. Add nothing not asked for.

# Procedure A: new repository

## Inputs

Collect before starting: source documents (read each source document in full), repository owner and name, implementation language(s) and the main language (the main language sets the base image of the devcontainer), licence wanted or not (never invent a licence). Ask for anything missing.

Ask which target platforms exist, and which target platforms CI cannot test. Do not assume. Record the answers in `architecture` until the first deliverable creates `platforms`. `Publishes:` lines name deliverables only.

Ask for the GitHub login of each code owner (`policy/pull-request.md`), and for the identity that agents push as. If agents push as a code owner, record the interim as an exception.

Do not ask for deliverables. The set may be empty and is not fixed in advance; each deliverable arrives with the increment that publishes the deliverable (`policy/release.md`). The `platforms` concept arrives with the first deliverable.

## Step 1: Assign every source passage

| Destination | Holds |
| --- | --- |
| `AGENTS.md` | Project mandates only: rules agent obeys on every change, any session, that `POLICY.md` does not state. Test: breaking the rule in an unrelated change is an error? Yes = mandate. |
| `PROJECT_PLAN.md` | Ordered increments and deferred work. |
| `docs/knowledge/` | Current-state and approved-design reference: architecture, tech stack, evidence, open questions and risks, glossary, appendices, use cases. Design reference for developers goes here. |
| `docs/decisions/` | Source passages recording a choice and the reasons. The resulting current rule stays in knowledge. |
| Audience documents | Procedures and reference for users, installers and developers (`POLICY.md` section 4, `policy/docs.md`). Only audiences the project has. |
| `README.md` | What project is, current capabilities and entry points, how to run `make verify`, pointers. |

Build table, one row per source heading: heading, destination file(s), new concept name. A heading may map to several destinations. Give each block of unheaded text a row. Split a heading of mixed content (requirements, rationale, status) into one row for each kind. Mark each passage the policy drops: deprecated material, superseded briefings, dated status, edit history.

Show table to user. Write no file before user confirms table. **Complete** = every source passage has a row.

## Step 1b: Challenge the sources

A source document that is a draft, a specification or an old note often lacks what a developer, a tester or a user needs. Before writing files, test the sources for adequacy. Do not fill a gap yourself. List the gaps and ask the user.

1. **Requirements.** For each requirement and capability, check that:
   - the requirement is specific enough to test, and has an observable acceptance condition;
   - the actor, the input, the output and the behaviour on failure are stated;
   - limits are stated where they matter: size, volume, time, access, security boundaries and platforms;
   - each term is defined and used in one sense;
   - no two requirements contradict.

   Look also for what the sources leave out: unstated assumptions, unhandled failures, data retention and privacy, operation (install, upgrade, backup, recovery) and trust boundaries.
2. **Use cases.** Identify the crucial use cases: what each kind of user needs to do with the product, in order of importance. Take them from the sources. Propose a use case that the sources imply but do not state. For each use case, state the actor, the goal and the status. For existing code, a use case is `delivered` only where the code does it: run the delivered interface to check. Check that the requirements cover each use case from start to finish. List each use case that no requirement covers, and each requirement that serves no use case (a possible speculative feature, `POLICY.md` section 1).
3. **Report.** Show the user the gaps, ranked by consequence, each with one concrete question, and show the proposed use cases. Put each answer in the document that holds that kind of statement. A gap that the user cannot resolve now becomes an entry in `open-questions` that says why the gap matters. Never invent an answer. Never mark a gap as closed without an answer.

**Complete** when the user has seen the ranked gaps and the use-case list, and every gap has an answer or an open question.

## Step 2: Install the policy

Copy the files that the first table selects for the repository, each to the path that the table gives. Language without profile: propose profile covering every item of `POLICY.md` section 7, confirm with user, add the profile file to this skill (Procedure B), then copy. Change nothing in an installed copy. Record SHA-256 of `POLICY.md` and of each `policy/` file in documentation check configuration (Step 4).

`CLAUDE.md` holds `@AGENTS.md`, `@POLICY.md`, then one `@policy/<language>.md` line per installed profile. Add-ons stay out of `CLAUDE.md`: agents read an add-on when `POLICY.md` says so.

## Step 3: Write the documents

Keep substance of each kept passage. Rewrite where a split, the current-state rule (`policy/knowledge.md`) or the text style (`POLICY.md` section 10) requires. Turn cross-references ("section 9.4") into relative links. Keep source labels and conventions (e.g. evidence labels). Copy undecided items into `open-questions`, unresolved. Structure of knowledge, decisions, plan and audience documents: read `policy/knowledge.md`, `policy/docs.md` and `policy/pull-request.md` first; `POLICY.md` sections 4, 8 and 9 apply.

Every plan increment needs a `Publishes:` line. Take the line from the source where the source states the deliverables. Otherwise ask user for the deliverables of the increment. Where user cannot say, write `none` and add an open question to `open-questions`.

**AGENTS.md** is short and project-specific. Template:

```
# Agent rules

Read POLICY.md.

## Project
<what project is, three sentences>

## Mandates
- **<lead-in>.** <rule>. Rationale: <link to knowledge concept>.

## Commands
<only what the environment does not show: non-obvious build, run, test notes>
```

Omit `## Commands` when empty.

**Knowledge base.** Create `architecture`, `tech-stack`, `open-questions`, `use-cases` always. Write `use-cases` from the list that the user confirmed in Step 1b. Write the section `Trust boundaries` of `architecture` from the sources and the answers of Step 1b. Source silent on tech stack: inspect repository, propose tech stack, confirm with user. Root `index.md` body records provenance once: source document name, version, date (`unknown` where the source gives none). Source documents not committed.

**Decision records.** Number in source order. Keep status the source shows. Source does not settle status: ask user. Never mark a record `Accepted` without evidence. Date in Context: decision date from source, or `unknown`.

**Complete** when every kept passage has a home, every dropped passage is listed for user, and documents conform to the policy: current state and approved design (each unbuilt capability marked), the applicable text style.

## Step 4: Write the mechanics

Read `policy/release.md`, `policy/pull-request.md`, `policy/docs.md` and the installed profile of each repository language first. Create from the files in `assets/templates/` (second table), filling the placeholders (repository name, default branch, base image with the digest, tool versions and checksums): `.gitignore`, `.gitattributes`, `.devcontainer/`, Makefile, `.github/workflows/ci.yml`, `.github/workflows/release.yml`, `.github/dependabot.yml`, `.github/zizmor.yml`, `scripts/protect-repository.sh`. Add `shellcheck` to the `install` and `lint` targets of the Makefile (Bash profile). Where Python is a language of the repository, install `zizmor` as a locked development dependency in place of the download. Adapt Makefile, ci.yml and release.yml to the languages of the repository, using the installed profiles. Add `.env.example` only if the application reads settings from the environment, with one entry for each setting. Build the tag script (`policy/release.md`) and the documentation check (`references/docs-check-spec.md`). Create `release.yml`, the tag script and `make package` even when the set of deliverables is empty. Create `.github/CODEOWNERS` and the two ruleset definitions from the templates. Write the developer documents (`policy/docs.md`) for the Makefile and the devcontainer, including `docs/developer/how-to/protect-the-repository.md`: how to run `scripts/protect-repository.sh`, which applies each repository setting of `policy/pull-request.md` and reads the setting back, and the scratch-branch check. Pin action versions to current commit SHAs and tool versions to current releases.

Build the documentation check and the tag script test-first (`POLICY.md` section 2).

**Complete** when:

- documentation check has a valid fixture and an invalid fixture for each rule of the specification; each invalid fixture goes red; real repository goes green;
- `make install` refuses to run without a marker of the dedicated environment, and runs with `DEDICATED_ENVIRONMENT=1`; the devcontainer image builds;
- tag script has tests for a valid tag, a valid release-candidate tag, a tag that fails the regular expression, and a tag that breaks the version mapping of the language profile.

## Step 5: Verify and hand over

In a dedicated environment, run `make install` and `make verify` from clean clone. Push the work. An empty remote has no base branch: push the first commit to the default branch, and use pull requests for later changes. Then ask the user to run `scripts/protect-repository.sh` as an administrator before the first tag (a tag run creates the `release` environment without a reviewer), and to confirm on a scratch branch that a change to a protected file cannot merge without review by a code owner. Confirm CI reports `ci` green. With user's agreement, push an `-rc.1` tag on the head commit of the default branch or of an open pull request; confirm `release.yml` produces a pre-release holding the deliverables so far and, where `dist/` has files, `SHA256SUMS`. Deleting the test tag and pre-release is user's decision.

Then tell user: what moved where (Step 1 table), dropped passages, open questions carried over, increments whose deliverables are still open questions, what is left for user (licence, the repository settings of `policy/pull-request.md`, secrets, the identity of agents).

# Analytical projects

Apply these additions to Procedure A for a project with analytical scope, and to Procedure B for a change to the `rap` or `research` add-on. The Step 1 mapping holds the scope and the open questions for confirmation.

## Additions to Procedure A

During Inputs, identify the analytical outputs and the steps that produce them. Include ad hoc analyses used for findings. Classify reusable pipelines and experimental research within that scope. In mixed projects identify the components in scope. Ordinary application code, routine tests and incidental telemetry alone do not trigger RAP. Infer from the supplied material and resolve genuine uncertainty with the user. Include scope, omissions and open questions in the Step 1 mapping for confirmation.

Use existing project names and documents where they serve the same purpose. Add destinations only when needed. Map aims and reproduction instructions to README or the operator guide, current methods and boundaries to knowledge, assurance to docs/quality/, research plans and protocols to docs/research/, executable configurations to config/, input descriptions to data/, evidence manifests to outputs/ and reproducible reports to reports/. Retain bibliographic keys in one source such as references.bib. Generate repeated appendices from that source. Preserve original frozen protocols, negative results, provenance, amendments and signed reviews as evidence. Do not discard them as dated history or rewrite them to describe a later method. Respect access rights when deciding which originals to store externally.

In Step 2 install `references/addons/rap.md` as `policy/rap.md` only for a project with analytical scope, and `references/addons/research.md` as `policy/research.md` only where the scope includes experimental research. Identify the applicable workflows and any experimental subset in AGENTS.md and link to the quality specification. In Step 3 record responsibilities, outstanding checks and the work needed to close gaps. Never infer completed review or authorisation. For Step 4 use the supplementary checks below. In Step 5 report which routes and inputs were actually exercised, the scope of independent reproduction, remaining manual work and limitations.

## Additions to the documentation check specification

For RAP projects only, check the add-on hash, the scope declaration and the links to the quality specification and reproduction instructions. Where `policy/research.md` is installed, also check its hash and the links to any declared protocols, deviations and evidence records. Check local links and citation keys where used. Validate declared configuration and manifest formats, unique IDs and input references. Use small valid and invalid examples. Check remote content at acquisition or reproduction, not during routine documentation checks. No blanket size or date constraints on analytical records outside the knowledge base. Leave methodological judgements, licence decisions and the adequacy of review to reviewers.

## Additions to Procedure B

For explicitly requested propagation only, assess applicability per project. Install the add-ons, scope, checks and hashes for analytical projects only. Preserve the scope of ordinary software projects. Do not alter historical protocols, rerun studies or publish data as a side effect of a policy update.

# Procedure B: change the policy

1. The source of this skill is `skills/repo-way-of-working/` in the repository `angloc/repo-ways-of-working`. In a clone of that repository, edit the source files: `SKILL.md`, `references/policy.md`, the files under `references/addons/` and `references/profiles/`, `references/docs-check-spec.md`, or the files under `assets/templates/`. Never edit an installed copy, either of this skill or in a repository. Raise the edition on the first line of `references/policy.md`, which is the version of this skill. While the major number is 0, raise the minor number for a change that can make a compliant repository fail `make verify` or review, and raise the patch number for any other change.
2. Open a pull request in `angloc/repo-ways-of-working`, following the `AGENTS.md` of that repository. Do step 3 only after the pull request is merged.
3. For each repository that the user names (never propagate unasked): on a new branch, copy changed files of `references/` in the merged source verbatim to `POLICY.md`, `policy/<name>.md` and `policy/<language>.md`, apply changed files of `assets/templates/` to the template files of the repository while keeping the substitutions of the repository, bring the documentation check in line with the specification, update recorded SHA-256 values, run `make verify`, open ordinary pull request. A repository that the change makes non-compliant gets the fixes in the same pull request, or an approved exception under `policy/pull-request.md`. A repository whose `POLICY.md` has no edition line predates editions: compare each installed file with the file of this skill, and bring each file in line.
4. Retrofit. Where the change adds documents or concepts that an existing repository lacks (for example `use-cases` or the developer documents), treat the existing documents, code, tests and help output as the sources, and run Step 1b of Procedure A on the sources before changing any file. Show the user the gaps and the proposed use cases. The pull request adds only what the user confirmed.

# Reproducible Analytical Pipelines (RAP)

Apply this policy to the analytical work identified in AGENTS.md. Apply the final section also to experimental research. Retain the common policy and language profiles for engineering. A mixed project can contain both analytical and other components.

**Aim.** Another analyst can reproduce the stated outputs from the documented code, inputs and environment without help from the author. State the reproducible boundary if access, hardware or other constraints prevent this end to end. Name the missing evidence and plan proportionate improvements. Never claim a wider scope than was tested.

## ONS minimum RAP standards

Use the [ONS standard](https://best-practice-and-impact.github.io/ONS_minimum_RAP/) and its [numbered criteria](https://best-practice-and-impact.github.io/ONS_minimum_RAP/standard_at_a_glance.html). The table maps the ONS numbers to repository practice. Use existing evidence. Do not maintain a second checklist that duplicates it.

| ONS | Practice | Where to look |
| --- | --- | --- |
| 1 | Use an open-source analysis language. | Language profile and tech stack |
| 2 | Remove repetition with control flow, functions and modules. | Common policy §§1–3 |
| 3 | Use consistent style, descriptive names and explicit package references. | Language profile |
| 4 | Document setup, design, dependencies and manual assurance. | README, knowledge and review evidence |
| 5 | Explain why choices matter and document callable interfaces. | Source and profiles |
| 6 | Automate the route from inputs to outputs. Separate configuration from code. | Reproduction instructions and configuration |
| 7 | Keep code, configuration, methods and changes under Git version control. | History and review |
| 8 | Assure the analysis, review code during development and test proportionately. | Quality specification and review evidence |
| 9 | Maintain reusable code iteratively and address risks before failure. | Tests, dependency maintenance and plan |
| 10 | Reuse appropriate tools and existing work. | Common policy §3 |
| 11 | Define aims, analytical outputs, scope and boundaries. | README and architecture |
| 12 | Set quality requirements according to risk and complexity. | Quality specification |
| 13 | Plan for appropriate sharing and eventual open sourcing. | Access and publication guidance |
| 14 | Identify responsibilities and gaps in review or ownership. | Project documentation |
| 15 | Plan for handover and continuity of access. | Reproduction instructions and succession arrangements |
| 16 | Control access to code, inputs, execution systems and outputs. | Access arrangements |

Use the [Government Analysis Function RAP guidance](https://analysisfunction.civilservice.gov.uk/support/reproducible-analytical-pipelines/), its [strategy](https://analysisfunction.civilservice.gov.uk/policy-store/reproducible-analytical-pipelines-strategy/) and [Quality Assurance of Code for Analysis and Research](https://best-practice-and-impact.github.io/qa-of-code-guidance/intro.html). Follow the principles of the AQuA Book referenced in [ONS ways of working](https://best-practice-and-impact.github.io/ONS_minimum_RAP/ways_of_working.html). Consult [ONS documentation](https://best-practice-and-impact.github.io/ONS_minimum_RAP/documentation.html) and [project management](https://best-practice-and-impact.github.io/ONS_minimum_RAP/project_management.html) for detail. Record material departures, reasons, risks and compensating checks. Use the normal exception procedure for departures from repository policy.

## Scope, quality and review

Apply proportionate assurance to ad hoc outputs as well as reusable pipelines. For a small analysis a section of the README and its review can suffice. For complex or consequential work maintain a linked quality specification. Define the question, users, intended use, sources, assumptions, exclusions, principal risks, acceptance checks and limits on interpretation. Use more assurance for novel methods, fragile inputs or consequential decisions. Document who owns the analysis, checks it, authorises publication and can take over. Roles can overlap. Record uncovered roles and limits on independence.

Verify implementation against the specification. Separately validate that the methods and evidence answer the question. Seek peer review throughout, with an independent reviewer where possible. Record reviewer, date, revision, scope, checks, outcome and unresolved issues. Reuse pull request records for manual assurance. Label self-checks and automated checks accurately. Review changes to populations, exclusions, denominators, transformations and uncertainty as carefully as code changes.

Keep TDD and the existing per-language coverage floor for reusable pipeline and analysis code, including statistical methods, data transformations and scoring. Test known numerical examples, invariants, malformed data, independent calculations or parallel runs according to risk. Coverage alone cannot establish analytical validity. Apply focused checks to small scripts under §5. Treat exploratory work as provisional. Before relying on it for a reported finding, preserve its inputs and method, version the analysis, review and test it, and move reusable logic into measured modules. Keep analytical logic out of generated notebook wrappers. Exercise the delivered wrapper end to end. Do not use notebooks to evade coverage or substitute a synthetic fixture for real platform evidence.

## Running and reproducing analysis

- Specify inputs, transformations, output contracts and checks at the boundaries. Validate schema, completeness, identifiers, ranges, units, joins and population counts as relevant. Reconcile exclusions. Fail clearly on invalid inputs. Record missing observations and failures separately from measured outcomes.
- Keep parameters in versioned configuration. Resolve overrides explicitly and preserve the effective non-secret settings per run. Automate acquisition where permitted, preparation, execution, analysis and production of tables, figures and reports. Avoid manual transcription. Document unavoidable steps, their order, required access, checks and effects. Version curated inputs and their selection rules.
- Provide a documented entry point from a clean environment. A notebook can select inputs, start the pipeline and inspect results. Avoid hidden cell state and hand edits. Let local and hosted execution call the same implementation where feasible. Use the existing Make interface. Add targets such as make reproduce, make analyse or make notebooks only for routes the project provides.
- Link each reported output to its run, code revision, configuration, dependencies, input versions or checksums, validation evidence and method. Preserve relevant runtime, hardware, seeds and numerical settings. Use a compact manifest for complex runs. Record manual decisions affecting the result. Keep immutable observations separate from derived results. Preserve enough information to trace a figure back to observations.
- For costly pipelines document both full reproduction from source inputs and analytical reproduction from verified observations. Show which route was run. Regenerate reports without repeating upstream computation where possible. State exact equality requirements for deterministic steps. For variable numerical results justify tolerances and comparisons in advance. Investigate discrepancies outside those limits.
- Make expensive stages restartable where interruption is a material risk. Verify saved outputs and their input identities before reuse. Reject incompatible, incomplete or conflicting evidence. Check that recovery neither loses nor double-counts work. Record the cost of replay separately from setup.
- Keep routine verification deterministic and affordable. Use small fixtures and validate provenance. Qualify expensive or restricted execution separately against the exact revision and material inputs under the existing review and release rules. A passing routine check establishes only what it exercised.

## Sharing and continuity

Plan to share code and documentation openly where appropriate. Record restrictions on data, models, code and outputs separately. Observe licences, confidentiality and publication authority. Do not change visibility or grant access without authorisation. Keep credentials and sensitive records out of tracked files and logs. For external inputs document stable identifiers, acquisition, verification, access requirements, retention and recovery. Provide safe example data where practical. Document how another authorised analyst obtains access without the original operator’s account. Exercise handover in proportion to risk and retain evidence of any independent rerun.

## Experimental research

These additional provisions address scientific inference. They are local extensions to RAP.

1. Distinguish exploratory from confirmatory work. Give each reported experiment a stable ID. For confirmation, freeze the protocol before examining confirmatory outcomes. Specify hypotheses, populations, controls, primary and secondary measures, exclusions, stopping rules, uncertainty and selection or multiplicity rules as relevant. Record the revision and timing. Distinguish internal registration from external preregistration.
2. Protect evaluation data from fitting and tuning. Check group overlap, aliases, repeated observations and leakage appropriate to the design. Record model and dataset revisions, sources of supervision and any unknown exposure. Predefine essential positive and negative controls.
3. Keep the frozen protocol. Append deviations with timing, rationale, outcomes already seen and consequences for interpretation. Link altered runs to their protocol and predecessors. Label post hoc analyses as exploratory. Retain negative, inconclusive and invalid results with their limitations. Keep execution status separate from scientific interpretation.
4. Accept an experiment on valid execution, adequate controls and reproducible reporting. Never require a preferred scientific result for CI or completion. Failed essential controls limit the claims. Keep a durable evidence record after the completed increment leaves PROJECT_PLAN.md. Use the existing software tag rules for releases. Assign separate protocol versions, run IDs and publication identifiers without changing software tags.

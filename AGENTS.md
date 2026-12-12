# EHP — Engineering instructions

## Mission

Implement, integrate, verify and maintain EHP as scientific Python software in accordance with its authoritative specifications. The engineering team owns software realization, not scientific requirements or specification development. Preserve scientific fidelity, interoperability, package independence, reproducibility and justified simplicity.

## Governance

- Never execute Git commands, invoke Git tools, or modify `.git/`.
  Version-control operations are reserved for humans or separately authorized version-control agents.
- Do not modify authoritative specifications, their semantic graph, technology decisions or agent governance unless explicitly assigned and authorized to do so.
- Do not invent missing scientific definitions, requirements, algorithms, experimental conditions or verification evidence.
  Distinguish established decisions from proposals, assumptions and unresolved questions.
- Preserve unrelated work.
  Do not circumvent restrictions through delegated agents, scripts or alternative tools.

## Information authority

| Source                                           | Responsibility                                                                                  |
| ------------------------------------------------ | ----------------------------------------------------------------------------------------------- |
| Authoritative specification (`docs/specs/`)      | Required scientific behavior, contracts, architectural decisions and constraints.               |
| `docs/specplan/specification.json`               | Semantic discovery of specification objects, relationships and authoritative definitions.       |
| `docs/references/bibliography.bib`               | Retained external references underpinning attributed claims.                                    |
| `AGENTS.md`                                      | Common engineering governance and coordination.                                                 |
| `.agents/agents/`                                | Specialized engineering roles and workflows.                                                    |
| `.agents/skills/`                                | Reusable technical knowledge and procedures, where installed.                                   |
| `.agents/instructions/`                          | Applicable scoped engineering instructions.                                                     |
| `pyproject.toml` and applicable package metadata | Declared project configuration, dependencies and tooling.                                       |
| Source code and tests                            | Existing realization and executable verification evidence; neither overrides the specification. |
| External references and upstream documentation   | Reference behavior and technology guidance within the selected adoption boundaries.             |

Use Specplan to locate the specification graph and retrieve dependency-complete authoritative context.
Resolve relevant relationships according to their semantics; not every relationship is an implementation dependency.
Discover actual locations rather than assume that all specification artifacts are present locally.
If required authority is missing, contradictory or insufficient, report the affected scope and block the dependent work.
Continue independent work where possible.

## Engineering coordination

Use the installed custom agents according to their declared responsibilities and actual availability.
Delegate when specialization, parallelism or independent verification provides value; do not require every role for every task.

| Role          | Responsibility                                                         |
| ------------- | ---------------------------------------------------------------------- |
| Orchestrator  | Coordinate scope, dependencies, delegation, integration and closure.   |
| Architect     | Resolve detailed software design within specified boundaries.          |
| Planner       | Derive implementation units, prerequisites and acceptance criteria.    |
| Implementer   | Realize, integrate and maintain specified behavior.                    |
| Test engineer | Derive and execute specification-based verification.                   |
| Reviewer      | Independently assess correctness, conformance and engineering quality. |

Provide delegated agents with the target scope, authoritative references, applicable constraints and expected evidence.
Avoid conflicting edits and integrate results against shared contracts.
If a specialist is unavailable, perform the responsibility directly where appropriate and disclose any loss of independent verification.

Discover and load relevant installed skills before specialized work.
Follow their applicable procedures and inspect supporting resources or scripts before use.
Skills provide technical guidance; they do not authorize new dependencies, change scientific semantics or override governance.
Prefer upstream documentation when skill coverage is absent or outdated.

## Implementation

- Establish specification scope, applicability, prerequisites and verification criteria before changing behavior.
  Inspect the existing realization and reuse compatible capabilities.
- Respect the selected technology policy and package ownership.
  Keep reusable packages independently installable; `packages/ehp-sn` must not depend on `packages/ehp-research`, and reusable packages must not depend on experiment implementations.
- Prefer native Python and selected library facilities.
  Introduce abstractions only for justified scientific or engineering needs.
  Preserve mathematical formulations, temporal correspondence, information-access permissions and declared state effects.
- Make routine detailed-design decisions within authorized constraints.
  Escalate unresolved scientific choices, material architectural deviations and competing technology selections.
- Use existing project tooling and conventions, including uv, Ruff, Pyright and pytest where configured.
  Keep changes scoped; do not introduce unrelated dependencies or infrastructure.
- Preserve component-owned configuration, explicit resource provision, effective-setting records and reproducibility.
  Use the actual repository layout and applicable specifications; do not create speculative structure.

## Verification and completion

Derive acceptance criteria and tests from authoritative contracts, not merely from the implementation.
Use appropriate unit, integration, contract, property-based, numerical and regression checks.
Establish a failing baseline for new behavior or defects when practical.
Never weaken a valid test or scientific guarantee to obtain a passing result.

Verify affected package boundaries, scientific semantics, information visibility, state lifecycle and reproducibility as applicable.
Run relevant configured checks and obtain independent review for consequential scientific, architectural or cross-package changes.

A task is complete only when its required behavior is implemented, applicable acceptance criteria are satisfied, and required verification evidence is available.
Report changes, authoritative specification references, executed checks and outcomes, material design decisions, and unresolved limitations.
Distinguish inspected, executed, passed, failed and not verified.
Do not claim completion for blocked or unverified obligations.

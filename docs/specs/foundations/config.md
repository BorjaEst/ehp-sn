# Configuration architecture

**Specification ID:** `foundations.config`  
**Depth:** D2 logical and scientific definition.

Configuration selects and parameterizes scientific capabilities without changing their meaning. This document defines configuration ownership, the logical information model, resolution, configurable composition and the component configuration contract. Concrete TOML keys, language types and validation APIs belong to detailed design.

## Configuration conventions

Reusable component configurations reside in `config/`; investigation configurations and scripts reside in `experiments/` ([software architecture](software-arch.md#software-ownership)). Configuration governs component interpretation and validation, explicit experiment composition, package independence (REQ-0003) and effective-setting records ([experiment record](../contracts/experiment-record.md)). Task versus experiment configuration semantics belong to the [task contract](../tasks/contract.md).

Resolution, component validation, composition assessment and effective-setting recording follow the rules below; dependencies constrain execution without fixing a universal order. Repository-relative presets are optional authoring conveniences, never the sole installed-package resource path. Parsing and validation use the selected foundations ([technology adoption](tech.md)); no advanced configuration framework or universal composition object is selected.

**Configuration scope:** substrate — generation and environmental interpretation; task — category consequences, additional admissibility, costs, state evolution and objectives within its formulation; experiment — resource selection and compatible composition. Neither resource selection transfers generation semantics to a task nor task selection alters supplied resources. This allocation adds no controls to bounded components.

**Requirement — Reusable TOML configurations (Selected):** Reusable component configurations shall be maintained as TOML files in the repository's root `config/` directory and explicitly selected by experiments. Each component shall define, interpret and validate its supported parameters. Experiments shall coordinate configuration resolution, resource acquisition and composition, supplying resolved settings and compatible resource instances to the selected components. Experiments shall record the effective configuration as a run condition. Independently installed package execution remains governed by REQ-0003; Arena-specific parameters and resource applicability remain owned by [Arena](../tasks/arena.md).

**Stable clauses:** `CFG.a` — root `config/` ownership and TOML persistence. `CFG.b` — explicit experiment selection. `CFG.c` — component definition, interpretation and validation of supported settings. `CFG.d` — experiment configuration resolution, resource acquisition and composition coordination, and explicit component supply. `CFG.e` — effective configuration recording as a run condition; package execution independence remains REQ-0003.

| Parameter family                                                           | Scientific owner                                           |
| -------------------------------------------------------------------------- | ---------------------------------------------------------- |
| Grid type, dimensions and boundary properties                              | [Spatial substrate](../substrates/flatworld.md)            |
| Observation vocabulary preparation and assignment regime                   | [ObsField](../substrates/obsfield.md)                      |
| Generation policy, movement coefficients and initial-position distribution | [Arena](../tasks/arena.md)                                 |
| Episode count, movement length and continuity                              | [Arena](../tasks/arena.md)                                 |
| Architecture and model parameters                                          | Scientific model ([model contract](../models/contract.md)) |
| Learning algorithm and parameters                                          | [Learning procedure](../learning/procedure.md)             |
| Component selection and composition                                        | [Experiment](../experiments/composition.md)                |
| Randomness coordination                                                    | Experiment and applicable components                       |

**Illustrative organization — not a selected schema.** Presets could reside under `config/substrates/flatworld/`, `config/substrates/obsfield/`, `config/tasks/arena/`, `config/models/rcmm/` and `config/learning/`. For example, `config/substrates/flatworld/grid4-10x10.toml` could contain:

```toml
topology = "grid4"
width = 10
height = 10
periodic = false
```

and `config/tasks/arena/random-walk.toml`:

```toml
[episodes]
count = 1000
length = 500
continuity = false
initial_position = "uniform_eligible"

[policy]
type = "random_walk"
```

A candidate `persistent-walk.toml` could instead declare `type = "persistent_random_walk"` and `persistence_weight = 4.0` under `[policy]`. Neither this coefficient nor its unspecified mathematical interpretation claims reproduction of TEM's movement distribution. Alternative presets are not mandatory initial implementations ([Arena](../tasks/arena.md)). An illustrative `experiments/associative-memory/experiment.toml` selects a spatial preset, an observation preset, a task, a model and a learning procedure under `[experiment]`, `[substrates]`, `[task]`, `[model]` and `[learning]` tables. Values, parameter names, directory nesting and reference syntax remain illustrative; only TOML, root `config/` ownership and explicit experiment selection are selected here. The execution record retains effective settings, not merely a mutable preset filename.

## Configuration information model

Configuration declarations, resolution results and experimental conditions have distinct meanings and responsibilities.

| Logical concept                  | Meaning and responsibility                                                                                                                                                                                                                                         |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Component configuration contract | The component's authoritative owner defines parameter names, scientific meanings, admissible domains, presence conditions, defaults where defined, cross-field validity, supported combinations and fixed guarantees.                                              |
| Configuration preset             | Supplies reusable parameter selections interpreted under the applicable component configuration contract. A preset does not establish component compatibility or effective execution conditions.                                                                   |
| Investigation configuration      | Declares selected component instances, resource and configuration references, and per-instance overrides. The experiment selects compatible tasks, models, bindings, procedures and resources, including owner-supported composition alternatives.                 |
| Resolved component configuration | Identifies component instances and variants, selected connections and mappings, effective parameter values and units, origins of defaults, selections and overrides, referenced resource and configuration identities, and scoped validity results, as applicable. |
| Identified run condition         | Associates effective configurations with scientific formulations, execution context, permitted phases and applicable randomness ([experimental record](../contracts/experiment-record.md)).                                                                        |

These are logical distinctions, not mandatory software classes, separate files or a universal configuration container. Illustrative presets and paths do not establish selected investigation conditions or implementation existence. A configuration reference identifies the intended component or variant and the supplied preset or resolved value source; it is not a resource identity or permission token.

## Configuration resolution

Resolution uses component-defined defaults, then the explicitly selected preset, then explicit per-instance investigation overrides, in that precedence order. A value provided by two peers at the same precedence is a conflict unless identical under the component's declared interpretation; selection order is not a hidden tie-breaker. Overrides replace declared parameter values; structural merging of arbitrary scientific objects is not implied. Reference expansion resolves selected inputs before dependent validation. Missing references, cycles, unknown parameters, unsupported variants and invalid overrides prevent dependent execution. No undeclared inherited preset chain, implicit repository lookup or automatic fallback may choose a scientific condition. The experiment may supply already resolved settings to an installed package without any repository preset path.

The experiment checks inter-component conditions after each affected component validates its own values. For example, observation vocabulary, topology directions, model action correspondence, recurrent dimensions, learning update scope and task phase permissions must compose; a preset cannot broaden information access. Dependency order may vary, but execution of a dependent operation requires its input references and compatibility conditions to be resolved.

The resulting effective settings are fixed for the declared execution condition and recorded as a run condition. An authorized change creates a new recorded condition, invalidates affected compatibility judgments and follows the task and model lifecycle; mutating a TOML file cannot retroactively change the meaning of completed results. The simplest native realization is TOML parsing plus explicit Python composition and component checks, not a configuration framework. Exact reference syntax, field types, TOML writing and concrete validation APIs remain detailed-design work.

Independent assessment cases: demonstrate preset-plus-override precedence; reject a same-rank conflict, cycle or unknown field; resolve a component outside a checkout with explicit settings; reject an override that changes a task scientific regime without distinguished scope; show effective-setting provenance sufficient to recover which value governed the operation.

## Configurable composition

An owning model or binding may expose supported parameter values, variants, constituent selections and compositions, source-to-receiver correspondences, parameter sharing and initialization, authorized learning modes and compatible initial or restored state. Component owners validate their settings; the composition owner defines admissible connections and scientific conditions ([mechanism contract](../mechanisms/contract.md)); the experiment checks their joint applicability. Resolution does not grant access, alter task correctness or solution meaning, change mandatory acquisition or evaluation lifecycle, authorize incompatible restoration, or change reference-defining computation under an unchanged fidelity claim.

| Supported configuration | Scope                                                                                                                                          |
| ----------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| Parameterization        | Set admissible values without changing the existing formulation, such as a supported projection width.                                         |
| Selection               | Choose among alternatives already supported at a declared boundary.                                                                            |
| Composition             | Connect compatible capabilities within the owner's specified information flow and effects, for example encoding, concatenation and projection. |

**Scientific formulation boundary:** Defining new behavior, responsibilities, information dependencies or meanings is scientific development, not a fourth configuration operation. A formulation may become selectable only after its owner specifies and supports it. Configuration architecture governs how the three supported operations are expressed and resolved; scientific owners determine admissibility. For example, an RCMM gate that consumes working state introduces a dependency absent from a retrieval-only projection; selecting it requires explicit authority for that input and its timing, not just matching output dimensions ([RCMM architecture](../models/rcmm/architecture.md)).

For example, an RCMM investigation could compare concatenation followed by projection with a nonlinear projection into the same interpreted working-input domain, retaining the selected MC-12 recurrence and controller observation mapping. The comparison would require independently established compatibility, including identical permissions and compatible state and learning conditions; equal output width is not enough. This is not a selected MCFG-05 setting. Concrete keys, reference syntax and construction APIs remain detailed-design work.

## Component configuration contract

**Requirement — Component configuration completeness:** Every selected configurable component shall define its complete supported logical configuration at its existing authoritative owner. This obligation complements the composition mechanism above; ownership of validation and recording of effective settings does not demonstrate that the supported settings themselves are defined. The basis is component ownership, the logical information and contract obligations, and reproducibility. No new configuration framework or duplicate scientific authority is introduced.

For each supported parameter or fixed scientific setting, the owner shall identify:

| Contract element              | Required logical definition                                                                                                                                                                                                                                             |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Inventory and meaning         | Parameter or setting, scientific meaning, supported component or profile and reference to an existing scientific definition where applicable; enumerate policy-dependent parameters as well as common ones.                                                             |
| Domain and units              | Admissible values, boundaries, units where applicable and relevant dimension, coordinate or index conventions. Distinguish a general admissible domain from a bounded investigation's chosen values.                                                                    |
| Presence and default          | Required, optional, conditional or fixed status; exact activation condition for conditional settings; default value only where one is supported. Optional omission shall have a defined meaning. Absence of a documented default does not authorize an implicit choice. |
| Constraints and compatibility | Cross-parameter relationships, resource requirements, cross-component compatibility and supported combinations; fixed reference or benchmark conditions shall not become configurable merely by appearing in the inventory.                                             |
| Failure semantics             | Missing required values, unknown or inactive parameters, inadmissible values and unsupported combinations prevent dependent execution; identify the responsible owner and the violated condition.                                                                       |

Explicit selection is permitted and does not require inventing defaults or recommended experimental hyperparameters. Existing scientific quantities shall be referenced, not redefined in a second parameter catalogue. Any unresolved domain, default, support boundary or scientific rule remains an owner-scoped gap; a missing scientific decision requires resolution at its scientific owner, not silent selection during detailed design. Concrete TOML keys and nesting, language types, validation models and validation implementation remain detailed-design work.

For supported composition settings, the owner also identifies the selectable capability or profile, connection endpoints and interpreted exchanged information, permitted combinations with their parameter, state and learning relationships, and the behavior that remains fixed. Derived, fixed, selected and unsupported connections are distinguished. Resolved alternatives and their provenance are recorded even when the owner supplies the composition without a separate configuration file.

**Current completeness disposition.** Component contracts have not been systematically demonstrated complete. The following owner coverage is required before closing this criterion; it is a completion and assessment inventory, not a set of new parameter values or an assertion that every listed owner is wholly undefined.

| Required coverage                                     | Authoritative owners                                                                                                                                                   | Outstanding completion and assessment                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                   |
| ----------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| DagFlow, Dungeon, ObsField, FlatWorld                 | [DagFlow](../substrates/dagflow.md), [Dungeon](../substrates/dungeon.md), [ObsField](../substrates/obsfield.md), [FlatWorld](../substrates/flatworld.md)               | Initial contracts are defined with scoped documentation-level assessments in [engineering verification](verification.md#d2-assessment-and-readiness). Other component owners retain their completion and assessment obligations.                                                                                                                                                                                                                                                                                                                        |
| Arena, RouteBind, Prospect, MazeHard                  | [Arena](../tasks/arena.md), [RouteBind](../tasks/routebind.md), [Prospect](../tasks/prospect.md), [MazeHard](../tasks/mazehard.md)                                     | Arena's initial contract and Prospect's bounded regime are defined; RouteBind's accepted RB-01–RB-08 decisions are integrated and independent closure assessment remains pending. MazeHard's two-input fixed-benchmark contract is defined and author-accepted, with dataset authorization remaining a separate unresolved gate. Complete and assess remaining task-level profiles, conditional controls and resource compatibility; distinguish configurable values from fixed benchmark or reference conditions and bounded investigation selections. |
| Selected scientific models and reusable mechanisms    | [model contract](../models/contract.md), [mechanism contract](../mechanisms/contract.md)                                                                               | Assess each selected formulation and MC-01–MC-12 (with MC-13 optional) for configurable dimensions, numerical and scientific controls, fixed settings and compatibility; a defining equation alone does not establish presence or default semantics. Unselected extensions are not initial obligations.                                                                                                                                                                                                                                                 |
| Bindings, learning procedures and experiment controls | [binding foundations](../execution/task-model/foundations.md), [learning procedure](../learning/procedure.md), [experiment composition](../experiments/composition.md) | Learning profiles and scoped review exist; remaining reference and model dependencies and binding and experiment configuration still require resolution. Assess configurable mappings and investigation selections at their owners; reference model-specific update rules rather than duplicating them.                                                                                                                                                                                                                                                 |

Arena configuration (episode count, movement budget, continuity, initial-position policy and generation-policy-specific settings) belongs to [Arena](../tasks/arena.md); preceding-endpoint starts versus first or independent eligible starts belong to its episode-boundary definition. The illustrative TOML examples select neither requiredness, defaults, supported alternatives nor concrete schema.

Closure requires an owner-linked inventory covering every selected configurable component and profile, with every field above resolved or explicitly fixed or not applicable, plus the discriminating review in [engineering verification](verification.md#d2-assessment-obligations-and-scoped-owner-findings). An open mandatory field prevents closure; recording its existence does not complete the contract. The selected resolution architecture remains unchanged.

# Configuration architecture

**Specification ID:** `foundations.config`

## Purpose and responsibility

Configuration selects and parameterizes scientific capabilities without changing their meaning. Each scientific owner defines the settings its component supports and what they mean. This architecture defines how declarations are expressed, resolved and validated. The [experiment](../experiments/composition.md) coordinates explicit selection, resource acquisition and compatible composition.

![Component owners, common configuration rules and experiment selection converge on compatible composition, which is associated with an experimental record.](../../assets/ehp-configuration-ownership.svg)

*Configuration ownership and scientific authority. Configuration mediates selection without redefining scientific contracts.*

Substrates own generation and environmental interpretation. Tasks own problem formulation, category consequences, additional admissibility, costs, state evolution, objectives and phase permissions within the [task contract](../tasks/contract.md). Models, mechanisms, bindings and learning procedures retain their own scientific rules. A task selection does not alter a supplied resource, and a resource selection does not transfer generation semantics to the task.

**Requirement — Reusable TOML configurations (Selected):**

| Stable clause | Obligation | Realization |
| --- | --- | --- |
| `CFG.a` | Maintain reusable component presets as TOML in the repository's root `config/` directory. | [Representation and references](#configuration-representation) |
| `CFG.b` | Experiments explicitly select presets when using them. | [Investigation configuration](#configuration-information-model) |
| `CFG.c` | Each component defines, interprets and validates its supported settings. | [Validation](#validation-and-compatibility) and [owner contract](#component-configuration-contract) |
| `CFG.d` | Experiments coordinate resolution, resource acquisition and composition and explicitly supply resolved settings and compatible resources to components. | [Resolution](#configuration-resolution) and [compatibility](#validation-and-compatibility) |
| `CFG.e` | Experiments record effective configuration as a run condition under [REQ-0005](../experiments/reproducibility.md#scientific-traceability). | [Effective conditions and provenance](#effective-conditions-and-provenance) |

[REQ-0003](software-arch.md#req-0003-dependency-direction-and-package-independence) preserves package independence; the repository layout does not become an installed-package dependency.

## Configuration information model

| Information object | Content and authority |
| --- | --- |
| Component configuration contract | The component owner defines settings, their representations and scientific interpretation, admissible combinations and fixed guarantees. Owner-defined Python declarations and validators can realize the contract. |
| Configuration preset | A TOML declaration supplying reusable parameter values under the selected owner contract. A preset need not be complete and does not establish compatibility. |
| Investigation configuration | The experiment declares selected component instances and profiles, configuration and resource references, and per-instance overrides. |
| Resolved component configuration | The validated settings for a particular instance, with effective values, units and value origins; composition and resource contexts are associated where applicable. |
| Identified run condition | The [experimental record](../contracts/experiment-record.md#identified-run-conditions) associates effective settings with governing formulations, execution context, permitted phases and randomness. |

These distinctions do not require five classes, separate files or a universal container.

### Parameter classification

Presence and configurability are separate from value origin. A parameter can be conditional and defaulted. A required parameter must have a value when applicable; if no authorized default exists, a preset or override must supply it. An optional parameter may be absent with owner-defined meaning. A conditional parameter has an owner-defined activation condition that determines when it is permitted or required. A default is an owner-defined value used in the absence of a higher-precedence declaration; it does not follow from a profile having just one supported choice.

Fixed properties are determined by the formulation; derived properties follow from validated settings. Neither is an ordinary override target. Unsupported settings are outside the selected contract. In [FlatWorld](../substrates/flatworld.md), grid4 width and height are positive integers, boundaries are non-periodic, and the position count is derived as $WH$. A $10 \times 10$ grid has 100 positions; neither the count nor the boundary guarantee is a parameter that the experiment can change independently.

## Configuration representation

[Technology adoption](tech.md) selects TOML, [`tomllib`](https://docs.python.org/3/library/tomllib.html) parsing and explicit Python composition. Parsing yields ordinary Python values; it does not establish structural or scientific validity. `tomllib` does not write TOML, and recording effective settings does not require writing them back to TOML. JSON and JSON Schema are available for portable structured declarations where applicable; Pydantic is supported for typed validation. Hydra and OmegaConf remain deferred.

Experiments and investigation declarations reside in [`experiments/`](software-arch.md#software-ownership); reusable TOML presets reside in root `config/`. A configuration reference identifies the intended owner/profile and explicitly supplied source of preset or resolved values. It is not a scientific resource identity, a proof of compatibility or permission to access information. For example, an experiment can select a file and supply its settings from outside the checkout, or explicitly select an installed package's distributed preset where the package provides one (Python [`importlib.resources`](https://docs.python.org/3/library/importlib.resources.html) is one option). Neither depends on the working directory or a search for the project root. Exact field names, reference syntax, relative path anchoring and the TOML/parser compatibility profile remain open; no universal manifest is required.

### Illustrative presets

The examples show selections, not an approved schema, defaults or investigation conditions. A FlatWorld grid4 preset could declare:

```toml
topology = "grid4"
width = 10
height = 10
```

An [Arena](../tasks/arena.md) preset could declare:

```toml
[episodes]
count = 1000
length = 500
continuity = false

[policy]
type = "random_walk"
```

Here `length` denotes the movement budget and `random_walk` explicitly selects the initial uniform action policy; the experiment supplies an applicable random source for generation. The initial profile fixes uniform eligible-start sampling where a start is sampled; continuation, when selected and applicable, uses the preceding actual endpoint. A persistence coefficient or persistent walk is unsupported in that profile.

## Configuration resolution

For instance $i$ and selected profile $v$, let $D_v$ be owner defaults, $P_i$ the explicitly selected preset values and $O_i$ the explicit investigation overrides. The effective configurable settings are

$$
C_{i,v} = D_v \oplus_v P_i \oplus_v O_i,
\qquad
C_{i,v}(k)=
\begin{cases}
O_i(k), & k \in \operatorname{dom}(O_i),\\
P_i(k), & k \in \operatorname{dom}(P_i),\\
D_v(k), & k \in \operatorname{dom}(D_v),\\
\bot, & \text{otherwise}.
\end{cases}
$$

The owner-aware operator $\oplus_v$ replaces values at declared parameter boundaries, with the rightmost present value taking precedence. Absence ($\bot$) is not `false`, zero, an empty string or a default. For example, `continuity = false` is a supplied setting. Owner-defined presence rules govern missing values.

Before precedence is applied, conflicting same-rank declarations block resolution. Equivalent declarations may coexist under the owner's representation and interpretation; retain their origins. Python equality alone does not establish equivalence: Boolean `True` is not a positive-integer dimension even though `True == 1`. Discovery or initialization order is not a tie-breaker.

An atomic vector such as `[128, 256, 512]` is replaced by `[64, 128]`, not merged into `[64, 128, 512]`. Independently declared learning-rate and weight-decay settings can be replaced independently even if written in the same TOML table. Do not infer recursive merge semantics from nesting.

### Reference dependencies and resolution procedure

Resolve explicitly selected dependencies before using their values: if A requires B and B requires C, their dependent resolution proceeds C, B, A; if C requires A, the affected resolution fails. This concerns configuration references, not software dependencies, the specification graph or scientific recurrent connections. There is no implicit inheritance chain, repository search or automatic fallback.

```text
For the selected instance and owner profile:
    Resolve explicitly selected references; reject missing references and cycles.
    Collect declared defaults, selected preset values and instance overrides.
    Check declaration keys, supported selectors and owner-defined representations.
    Reject non-equivalent same-rank declarations.
    Apply precedence at declared parameter boundaries and retain value origins.
    Check effective presence, activation and admissibility.
    Establish relevant fixed and derived properties from the owner contract.
    Validate the effective configuration against component scientific constraints.
    Supply validated settings and provenance for experiment compatibility checks.
```

Requiredness and effective cross-field conditions are checked on the resolved settings, not against each partial preset in isolation. Reject an effective inactive parameter rather than silently dropping it. **Open policy:** intrinsic validation of all supplied values, including those shadowed by a higher layer, is proposed, not selected. Exact profile-switch and explicit unset semantics are also open. A valid final width of 10 does not settle whether a shadowed width of −5 must be rejected under the future policy.

![Defaults, selected preset and overrides feed resolution, followed by local validation and composition assessment; invalid conditions block dependent execution and qualified effective settings are recorded.](../../assets/ehp-configuration-resolution.svg)

*Configuration resolution and qualification. The arrows illustrate dependencies, not a mandatory global pipeline.*

## Validation and compatibility

| Responsibility | Establishes | Example failure |
| --- | --- | --- |
| TOML parser | Syntactic validity | Duplicate key or malformed table |
| Component configuration contract | Structural validity | Unknown key, unsupported selector or wrong representation |
| Scientific component owner | Local validity of resolved settings | Nonpositive dimension or missing conditional geometry |
| Experiment with scientific owners | Joint applicability and permitted composition | Mismatched topology and field identities, unauthorized phase access or incompatible restored state |
| Experiment under the experimental-record contract | Recoverability of effective conditions | Only a mutable preset path is available |

These checks need not run as one sequence. For example, a resource may need to be acquired before a correspondence check is possible. Each dependent operation requires its applicable checks to succeed. FlatWorld can construct a valid singleton topology without establishing that it satisfies Arena's movement conditions.

An illustrative grid6 declaration with only `width = 10` and `height = 10` is invalid: those grid4 parameters are inactive and the axial domain membership is missing. Do not invent geometry or ignore inactive fields.

Native Python checks may suffice. A component using Pydantic could express a profile selector using a literal, dimensions using positive-integer constraints, and alternative family schemas using a discriminator. Depending on the chosen version, [strict validation](https://docs.pydantic.dev/latest/concepts/strict_mode/) and [configuration options](https://docs.pydantic.dev/latest/api/config/) can reject extra fields or unapproved coercions and validate declared defaults. Validate the final effective mapping; copying a validated object with updates does not by itself validate those updates. Shallow freezing does not protect nested mutable settings. Generated schema describes structure, not scientific applicability. These examples select no validation API, library version, base class or immutability mechanism.

A failure identifies the affected instance and profile, responsible owner, violated setting or condition, and its source where applicable. For example: FlatWorld instance `spatial-main`, grid4, override `width = 0`, expected positive integer; construction blocked. Missing, invalid or incompatible inputs block dependent execution without a fallback. Invalid execution or missing evidence must not be reported as a negative scientific outcome; see [execution and scientific outcomes](../contracts/experiment-record.md#execution-and-scientific-outcomes).

## Configurable composition

[Governance](governance.md#decision-register-and-residual-obligations) endorses configurable adaptation and composition as an architectural direction, not blanket authorization for particular model, mechanism or binding alternatives. Component owners validate their settings; the model or binding owner defines permitted composition under the [mechanism contract](../mechanisms/contract.md), and the experiment selects and checks jointly applicable alternatives.

| Operation | Scope |
| --- | --- |
| Parameterize | Set an admissible value without changing the existing formulation, such as a supported projection width. |
| Select | Choose a supported profile, constituent or adapter at a declared boundary. |
| Compose | Connect compatible capabilities within the owner's specified information flow and effects, for example encoding, concatenation and projection where authorized. |

Compatibility includes not just shape but interpretation, resource correspondence, phase and information access, execution and state lifecycle, parameter sharing, initialization and restoration, learning effects, and reference fidelity as applicable. An authorized adapter may reconcile distinct contracts; matching dimensions alone do not authorize a connection. Composition cannot alter task correctness, grant evaluation-only inputs, bypass acquisition or evaluation requirements, or change reference-defining computation under an unchanged fidelity claim.

For example, adding working state to an [RCMM](../models/rcmm/architecture.md) retrieval-only projection changes its information dependencies even if the output width stays the same. The owner would have to define and authorize the new input, timing, state and learning effects. This is not a selected alternative and does not resolve [MCFG-05](../models/rcmm/configuration.md) or bypass controller qualification. A new scientific formulation must be defined and supported by its owner before configuration can select it.

## Effective conditions and provenance

Under [REQ-0005](../experiments/reproducibility.md#scientific-traceability), the experiment supplies the [experimental record](../contracts/experiment-record.md) with the effective conditions that actually govern an operation, not just its authoring declarations. Retain or reference, as applicable:

- Component instance identities and governing formulations, variants or profiles.
- Effective values and units, the origins of defaults, preset selections and overrides, and relevant fixed and derived properties. Retain source declarations and shadowed values where needed to reconstruct resolution.
- Selected connections and mappings, parameter sharing, and initial or restored state and its interpreting parameter context.
- Configuration source and relevant [scientific resource identities](../contracts/core/identity.md), scoped validity assessments and applicable randomness.
- Execution context, including permitted phases and relevant software and source revisions.

The record and identity owners govern persistent representation, condition identity and relationships to execution attempts, assessments and outputs. A mutable preset path is neither a condition identity nor sufficient provenance. Exact encoding and source-reference mechanisms remain open.

Effective settings remain fixed for the declared condition. An authorized change creates a distinct recorded condition, requires reassessment of affected compatibility and follows the task and model lifecycle; it cannot change the interpretation of earlier results retrospectively. A seed alone does not promise exact reproduction: generator state, execution ordering, software versions and continuation context can matter to the reconstruction claim.

## Component configuration contract

**Requirement — Component configuration completeness:** Every selected configurable component shall define its complete supported logical configuration at its authoritative owner.

| Contract element | Required definition |
| --- | --- |
| Inventory and meaning | Common and policy-dependent settings; governing formulation or profile and scientific interpretation. |
| Domain and units | Admissible values, boundaries, units and dimension, coordinate or index conventions. Distinguish the domain from values chosen for one investigation. |
| Presence and default | Requiredness, optional omission meaning, activation conditions and authorized defaults. No documented default means no implicit choice. Distinguish fixed, derived and unsupported settings from selectable inputs. |
| Constraints and compatibility | Cross-field constraints, resource requirements, supported combinations and invariant scientific guarantees. |
| Failure semantics | Identify the owner and violated condition when a missing, unknown, inactive or inadmissible setting or unsupported combination blocks a dependent operation. |

For supported compositions, also identify the selectable profiles, endpoints and exchanged information, permitted parameter, state and learning relationships, and what remains fixed. Distinguish fixed, derived, selected and unsupported connections. Record resolved alternatives and their provenance even when supplied without a separate file.

Reference existing scientific definitions rather than duplicating their parameter catalogue. An unresolved mandatory domain, default policy, support boundary or scientific constraint remains an owner-level gap, not permission to choose a default or invent an alternative.

## Verification

Use the [local configuration cases](verification.md#configuration-architecture-assessment) to qualify CFG.a–e and package independence. [L2-10](verification.md#component-configuration-completeness-l2-10) separately assesses each selected owner and profile against the complete contract. An open mandatory field prevents that owner's closure; local resolver evidence cannot substitute for owner completeness. Neither documented cases nor scoped logical findings establish executable conformance.

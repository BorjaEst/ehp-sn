# Scientific model

**Specification ID:** `models.contract`  
**Depth:** D2 logical and scientific definition.

Scientific models implement investigated architectures; mechanisms supply justified independent operations ([mechanism contract](../mechanisms/contract.md)). This document defines the common obligations of every model: scientific identity, input and output meaning, composition, state and lifecycle, temporal correspondence, model-specific learning, reference fidelity and configuration. The concrete models are [TEM](tem/formulation.md), [TEM-t](tem-t/formulation.md), [HRM-ACT](hrm-act/formulation.md), [HRM-RL](hrm-rl/formulation.md) and [RCMM](rcmm/formulation.md).

## Scientific definition

**Local requirement — Model scientific semantics:** Each model owner shall establish model-specific computation and state transitions, including initialization, reset, recurrent evolution, memory updates, and the objectives, feedback pathways or update rules required by the model's scientific definition, even when these are implemented by reusable code. Learning procedures shall preserve these semantics; changing them requires an explicit scientific decision.

A model is not a software object, a parameter count or a task binding. It is a scientific formulation with declared inputs, computation, state, lifecycle and learning meaning. Shared contracts and the common computational foundation support integration and execution; they do not supply model-specific computation.

## Scientific identity and formulation

**Local requirement — Scientific reference basis:** Each reference-based implementation shall identify and justify its reference formulation, disclose consequential discrepancies between references, and limit fidelity claims accordingly. Neither publication nor reference code has universal precedence: implementing published mathematics and reproducing released-code behavior are distinct objectives. Consequential choices require justification, and modifications remain distinguishable from faithful implementation.

**Stable clauses:** `Scientific reference basis.a` — identified justified formulation; `Scientific reference basis.b` — disclosed discrepancies; `Scientific reference basis.c` — evidence-bounded fidelity claims.

**Reference baseline policy (Selected):** Reproduction investigations use original publications and their reconciled reference implementations. The primary objective is scientific reproduction of published findings through independent EHP realizations, together with explicit scientific extensions. Exact ports or replication of original software architectures are not EHP requirements; original publications and available implementations establish scientific meaning and clarify computational ambiguities without prescribing EHP module structure, frameworks or source-code organization.

| Objective                   | Selected interpretation                                                                                                                             |
| --------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------- |
| Implementation reproduction | Replication of original software; an optional explicitly scoped comparison, not a general EHP requirement.                                          |
| Scientific reproduction     | Independently realize reference-derived models, tasks and learning, and assess published findings under justified comparable or adapted conditions. |
| Scientific extension        | Introduce and investigate disclosed new mechanisms, learning procedures or capabilities without preserving every reference-model property.          |

| Claim category                         | Evidence and boundary                                                                                                                                    |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Formulation fidelity                   | Implements the identified defining equations, state and update rules and assumptions; checked by scoped mathematical and numerical comparison.           |
| Reference computational correspondence | Demonstrated behavior agreement with an identified implementation for stated inputs, states and tolerances; not an original-software port requirement.   |
| Reproduction of scientific findings    | An independent experiment supports the specified source phenomenon under justified comparable or adapted conditions and controls.                        |
| Quantitative benchmark reproduction    | Comparable dataset, metric, selection and execution conditions support comparison to a recorded numerical reference, with uncertainty and discrepancies. |
| Scientific adaptation                  | A justified change in realization or conditions, with preserved mechanisms and effects on comparability disclosed.                                       |
| Scientific extension                   | A new mechanism, objective, capability or consequential scientific modification, evaluated as its own hypothesis.                                        |

**Local requirement — Complete reference formulation (Selected):** For each model selected within the initial implementation scope, its authoritative formulation shall establish a complete operational account of input information, internal representation, memory computation, state evolution, objectives and update rules, and lifecycle. Available publication and inspected implementation behavior shall be distinguished from reconciled interpretations, EHP operational completions, scientific modifications and unavailable reference information. Scientific meanings and acceptance conditions shall be established before dependent logical design assumes them. Unavailable original information bounds the corresponding fidelity or reproduction claim; it does not by itself block adoption of a complete, explicitly justified EHP formulation. Naming a baseline or presenting one equation does not discharge this obligation.

**Stable clauses:** `Complete reference formulation.a` — complete operational formulation at the scientific owner; `Complete reference formulation.b` — classified source, reconciliation, completion, modification and unknown behavior; `Complete reference formulation.c` — acceptance meaning before dependent design.

The selected baselines are TEM (Whittington et al., Cell 2020, with the author TF1/TF2 implementations), TEM-t (Whittington, Warren and Behrens, 2022), HRM (Wang et al., 2025, with the official implementation), the Flexible Prefrontal Control reference (Zheng et al., 2025, no mandatory implementation) and RCMM as an EHP integration hypothesis over independently grounded mechanisms. Selecting a reference policy does not establish an integrated reference model or validate the hypothesis.

| Classification                    | Meaning and claim boundary                                                                                       |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Published formulation             | Computation established by the original publication.                                                             |
| Reference implementation          | Behavior established by inspected, identified reference code.                                                    |
| Reconciled interpretation         | Explicit resolution of differences between available sources.                                                    |
| EHP operational completion        | Explicit, scientifically justified behavior completing missing source information; not attributed to the source. |
| Scientific modification           | Intentional departure from or extension of the reference.                                                        |
| Unavailable reference information | Source behavior not currently established; corresponding fidelity or reproduction claims remain unsupported.     |

| Publication/implementation relationship         | Required reconciliation                                                                                                         |
| ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Agree                                           | Preserve defining computation.                                                                                                  |
| Code clarifies unspecified publication behavior | Adopt the clarification where consistent with the scientific objective.                                                         |
| Material disagreement                           | Identify it and select the formulation appropriate to the declared reproduction objective; do not call the accounts equivalent. |
| EHP changes a defining computation              | Disclose a scientific modification or extension.                                                                                |
| Reference implementation unavailable            | Use published mathematics and explicitly limit the resulting fidelity claim.                                                    |

**Local requirement — Scientific modification disclosure:** Intentional scientific modifications and extensions shall be explicitly identified, and their claims distinguished from those about the reference formulation.

| Activity                      | Scientific interpretation                                                                    |
| ----------------------------- | -------------------------------------------------------------------------------------------- |
| Faithful model implementation | Implements the reference's defining computation.                                             |
| Technical refactoring         | Changes software or computational implementation while preserving scientific behavior.       |
| Task adaptation               | Changes compatible task or representation conditions without necessarily changing the model. |
| Scientific modification       | Changes a defining assumption, mechanism, objective or model-specific update rule.           |
| Scientific extension          | Adds computational capabilities or hypotheses based on a formulation.                        |
| Experimental reproduction     | Attempts to reproduce reported results under appropriately comparable conditions.            |

Model-specific mathematics belongs to the model owner; reusable optimization and update execution belong to Chapter 9 ([learning procedures](../learning/procedure.md)); experiments select compatible procedures.

## Model input and output contracts

**D2 logical design:** Each model realization exposes a description of its required inputs, prediction meaning, defining reference variant, state categories, initialization and reset conditions, and authorized update effects. Binding and learning execution depend on this description, not on common tensor shapes. Models need not implement one universal interface or support arbitrary memory exchange.

| Realization | Logical computation boundary                                                                                                   | Preservation obligation                                                                                                           |
| ----------- | ------------------------------------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------- |
| TEM         | Reference-defined prediction, inference and correction, associative memory and parameter learning                              | Preserve the selected reference's ordering and memory lifecycle; do not substitute TEM-t computation.                             |
| TEM-t       | Action-conditioned positional computation, sensory retrieval and correction, bank admission                                    | Name the EHP operational completion; unavailable original conventions remain unavailable.                                         |
| HRM         | Input interpretation, hierarchical recurrent computation, prediction and halting, model-specific gradient and update semantics | Keep inner computation, outer supervision and adaptive stopping distinct.                                                         |
| RCMM        | Independent scientific model whose selected initial formulation is owned by its formulation document                           | Preserve source-attribution boundaries; retained endpoint knowledge and transient rollout state have different write permissions. |

Unsupported reset, exchange or intervention requests remain unsupported; they are not approximated silently.

## Computational composition

**Proposed model composition description:** Each model owner identifies the capabilities constituting the formulation, the interpreted information passed between them, any adaptations, and which alternatives are supported versus fixed or reserved for modified formulations. It includes invocation order, temporal boundaries, state effects, and parameter ownership, sharing and authorized updates, and references existing equations and configuration contracts rather than restating them. This is a logical description owned by the concrete model, not a required software object.

For reusable mechanisms and memory operations, compatibility includes interpreting parameters, representation meaning, environment association and lifecycle, not only dimensions ([compatibility dimensions](../mechanisms/contract.md#computational-composition)). A model may compose mechanisms through adapters; an adapter's additional inputs and permissions are established separately.

## Model state and lifecycle

Model state is classified as trainable parameters, working or recurrent state, retained scientific information (acquired memory and endpoint grounding), and transient computational state (derived predictions and caches). Initialization, reset, truncation, preservation and restoration have declared effects on each category:

- New-environment initialization establishes the model's prior and clears environmental memory and histories without redrawing or reinitializing learned parameters.
- Same-environment continuation carries working and retained state; a truncation boundary detaches history without erasing retained values.
- Preservation prohibits content-changing memory operations while permitting authorized reads and working computation.
- Restoration requires compatible interpreting parameters and state context, not merely matching shapes ([memory compatibility](../mechanisms/memory/foundations.md#memory-compatibility)).

Optimizer moments and update counters are learning-execution state, distinct from model parameters and from retained environmental knowledge.

## Temporal correspondence

**Local requirement — Computational correspondence (Selected):** Each composition shall identify environmental progression, internal computational progression, optimization progression and execution boundaries where applicable, together with the correspondences needed to interpret inputs, predictions and updates. Conventional indices are $t$, $k$ and $u$ respectively; reference notation remains authoritative and shall be mapped rather than silently renamed. Environmental transition $S_t\\xrightarrow{A_t}S_{t+1}$ makes destination observation $O_{t+1}$ available only after that transition. It imposes no universal step operation and no one-to-one relationship between clocks.

| Index | Meaning                            | Examples                                                                                                                                                                                                                                            |
| ----- | ---------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| $t$   | Environmental progression          | TEM arrival index maps $x_t$ to Arena $O_t$ and the arrival action to $A_{t-1}$; TEM-t's $e_t,W_{A_t}$ predict arrival $t+1$ before $O_{t+1}$; Prospect acquisition uses environmental $t$.                                                         |
| $k$   | Internal computational progression | Attractor iteration $r$ at fixed environmental time; TEM-t/RCMM query rollout $k$ advancing predicted structural state without advancing an environment; HRM has problem, segment, cycle and low-update indices, not an environmental action clock. |
| $u$   | Optimization progression           | Advances only on a committed authorized optimizer update, not on every read, prediction or batch arrival.                                                                                                                                           |

Gradient truncation, execution chunking and scientific episode boundaries remain distinct. Common conventions are mandatory for interpretation, information permissions and preservation claims; they neither require a time object nor transfer task authority to a mechanism.

**Stable clauses:** `Computational correspondence.a` — declared clocks and reference mappings; `Computational correspondence.b` — prediction-time visibility and distinct boundaries.

Prediction-time visibility is a scientific property: a next-observation prediction may not read the destination observation or a memory write that contains it, even when the same network computes predictions and reconstructions.

## Model-specific learning responsibilities

Each model owns the objectives, feedback pathways and update rules that its scientific definition requires, and states which of its parameters are updated by which objective. Reusable optimization, loss reduction, batching and training execution belong to the learning procedures; combined implementations preserve both responsibilities. An objective's coefficients, masks, reductions and enabled terms are declared by the model or the selected learning profile, never inferred from a mechanism name.

## Reference fidelity and adaptation

**Local requirement — Independent realization and justified adaptation (Selected):** Initial neural models and learning procedures shall use PyTorch as the common computational framework. Adaptations of neural architecture, tensor operations, tasks, bindings, reusable mechanisms, objectives and hyperparameters shall identify preserved scientific mechanisms, rationale and consequential deviations. Functional equivalence of a substituted mechanism requires evidence appropriate to the claimed equivalence. Changes to defining associative-memory equations or learning principles remain identified scientific modifications even if they reproduce a phenomenon. Reproducing a finding shall not establish computational equivalence, and preserving computation shall not establish empirical reproduction. Hyperparameters shall be declared and evaluated under EHP conditions rather than inherited as universal obligations.

**Stable clauses:** `Independent realization and justified adaptation.a` — initial PyTorch framework; `.b` — preserved mechanisms and disclosed adaptation or modification; `.c` — evidence for equivalence; `.d` — declared evaluated hyperparameters.

Adapter and mechanism fidelity checks name the preserved formulation, including its owned equations and inspected discrepancies. Generic mechanism names discharge no source or reproduction limitation. A short computation trace or small reference comparison can expose incompatible input timing, state persistence, feedback or halting before full training. Neither replacing specialized computation with a familiar library operation nor obtaining a plausible loss curve demonstrates equivalence.

## Configuration responsibilities

Model configuration contracts state which settings are required, derived, fixed or reserved, and which reference profiles select particular values. A reference profile establishes a particular combination of values; it does not authorize arbitrary substitution of networks or silent replacement of one reference variant's defaults by another's. Missing, unknown, inactive, invalid or incompatible settings prevent dependent execution and identify the violated condition ([configuration](../foundations/config.md)). Learned values are parameters, not static configuration.

## Model verification

Formulation fidelity, reference computational correspondence, reproduction of scientific findings, quantitative benchmark reproduction, scientific adaptation and scientific extension are independently assessed claims; success in one does not establish another. Model-specific verification obligations name the preserved formulation and the discriminating cases that distinguish it from plausible alternatives. Scientific model realizability in EHP remains conditional on the formulation and on evidence appropriate to each claim ([engineering verification](../foundations/verification.md)). This contract establishes logical meaning, not numerical conformance or empirical validity.

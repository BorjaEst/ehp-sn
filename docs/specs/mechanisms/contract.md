# Computational mechanism

**Specification ID:** `mechanisms.contract`  
**Depth:** D2 logical and scientific definition.

A mechanism is an independently justified computational operation that models compose. Its scientific identity is an equation, state and update law with declared interpretation and guarantees — not a family name, tensor shape or software module. This document defines the contract every admitted mechanism satisfies, the meaning of configuration, state, differentiation and composition, and the criteria for reuse, equivalence and admission. Individual mechanism laws belong to their owners ([representation](representation/transformations.md), [recurrent](recurrence/gru-recurrence.md), [memory](memory/foundations.md), [control](control/foundations.md), [state estimation](state-estimation/gaussian-fusion.md), [traversal](traversal.md)); model-specific composition belongs to the [models](../models/contract.md).

## Scientific definition

Attention, recurrent computation, associative memory, spatial traversal and related neural or numerical operations are candidates for generic reuse, not admissions by name. The descriptive relation

$$
(y,s')=F_{\theta,c}(x,s)
$$

distinguishes outputs $y$, successor state $s'$, learned parameters $\theta$ and configuration $c$. It is not an interface and does not require deterministic or single-stage computation. Reusable mechanisms preserve their own formulation and grant no consumer model, binding or evaluator authority.

**Local requirement — Mechanism contract pattern (Selected):** Each admitted mechanism shall establish independent responsibility, defining formulation, interpreted inputs and outputs, configuration validity, learned and fixed parameters, state, supported operations and effects, lifecycle, differentiability, applicability and independently assessable guarantees. Stateless or inapplicable concerns shall be identified rather than filled with artificial state or methods.

**Stable clauses:** `Mechanism contract pattern.a` — complete logical scientific contract; `Mechanism contract pattern.b` — no artificial universal interface, state or lifecycle.

Common operation and clock meanings are owned by the [scientific architecture](../foundations/science-arch.md); configuration validation and effective-setting provenance belong to [configuration](../foundations/config.md).

## Mechanism contract

Every mechanism states, at its own boundary:

| Element            | Required content                                                                                                    |
| ------------------ | ------------------------------------------------------------------------------------------------------------------- |
| Responsibility     | The single computational operation it owns and its scientific justification.                                        |
| Formulation        | The defining equation, state/update law, masks, orientation and fixed parameterization.                             |
| Inputs and outputs | Interpreted information, dimensions, preconditions and the meaning of returned values.                              |
| Parameters         | Which values are learned, which are supplied configuration, and which are fixed.                                    |
| State              | Transient and retained state, reads and writes, initialization, reset, restoration and detachment.                  |
| Differentiability  | Where gradients flow, which decisions are fixed gates, and where credit assignment belongs to a learning procedure. |
| Applicability      | Consumers, phases and conditions under which the mechanism is scientifically valid.                                 |
| Guarantees         | Independently assessable properties, including the claim boundaries that failure creates.                           |

A fixed categorical correspondence need not have trainable parameters; a stateless map need not carry state. The same contract applies to native, generic and dedicated adaptations at their use boundaries; no second contract system is needed.

## Configuration responsibilities

Effective configuration may be supplied directly by the consuming model; stateless operations need no artificial configuration objects or presets. Required values may be uniquely derived through composition, but derived dimensions are not independently adjustable. The owning mechanism validates its own preconditions and rejects missing, unknown, inactive, invalid, nonfinite or incompatible settings before dependent execution, identifying the violated condition rather than clamping or substituting a default. The consuming model or binding supplies compatible configuration and interpretation under the [configuration architecture](../foundations/config.md).

Each mechanism states the admissible domain, units, presence and default status of its settings. No mechanism invents a scientific default. Reference-profile values are selections of an identified member, not universal mechanism defaults.

## State and lifecycle

Mechanism state is classified as transient computation, retained model state or acquired environmental knowledge, following the distinctions of the [scientific architecture](../foundations/science-arch.md). Reads, writes, initialization, reset, truncation, preservation and restoration each have a declared effect. Truncation detaches history; it does not erase retained values. A read-only operation preserves its source memory. Unsupported reset, exchange or intervention requests remain unsupported rather than silently approximated.

Where a mechanism retains acquired content, its lifecycle and compatibility obligations follow the [memory foundations](memory/foundations.md).

## Differentiability and credit assignment

A mechanism declares where gradients flow and which decisions are discrete gates. Gradients through permitted reads and recurrence are distinct from mutation of retained values: a forward read-only bank does not imply stop-gradient. Optimizer execution, loss reduction, truncation and update scope belong to the [learning procedures](../learning/procedure.md), not to the mechanism.

## Computational adaptation

Adaptation is allocated to the owner of the scientific knowledge it expresses. A cross-resource contract owns category correspondence; a representation operation may encode the mapped category; a binding selects and applies both for its integration. EHP-specific projections and feature integration may extend representation-computation scope, but an existing mechanism's responsibilities do not admit additional mechanisms or prescribe a pipeline. A memory-query transformation or model-specific controller observation belongs with its memory or model contract, not automatically with representation computation. Interaction semantics and concrete uses are specified before new generic abstractions are extracted; native operations do not require wrappers merely to participate.

## Computational composition

A caller establishes representation and coordinate orientation, category and action interpretation, shape domains, parameter context, phase permissions and lifecycle compatibility before invoking a mechanism. A provider returns its declared output and state effects; the composition must establish that these satisfy the next consumer's preconditions. An incompatible mapping, forbidden write or unsupported variant stops the dependent scientific claim and is recorded as such rather than silently coercing the computation. Model, binding and learning execution own their respective correspondences.

**Compatibility dimensions.** Before any direct or adapted connection is used:

| Compatibility | Required check                                                                                                                                                                                               |
| ------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Structural    | Types, dimensions, ordering and other representation structure fit the receiving operation.                                                                                                                  |
| Scientific    | Information retains its required meaning — identity, coordinate and category interpretation, interpreting parameter context — and intermediate transformations preserve the distinctions the receiver needs. |
| Operational   | Invocation and phase, authorized information, state effects, initialization/reset/restoration and learning or credit-assignment behavior compose.                                                            |

A transformation may resolve a representation mismatch without making the source and receiving computations equivalent. Two equal-width vectors may encode different positional information; successful execution does not authorize exchanging their banks or asserting equivalence. An adapter requiring another input, such as working-state context for a gate, needs that input's availability and permission established separately.

Implementation sharing never implies shared instances, parameters, acquired memory, optimizer state or random streams.

## Normalized computational interactions

Only participants sharing scientific semantics are normalized. The following candidate interaction contracts organize assessment; they are not new owners, admitted mechanisms or required software interfaces.

| Interaction                   | Logical exchange and distinction to preserve                                                                                                            |
| ----------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Representation transformation | Interpreted input → compatible representation; declare which identities or distinctions survive.                                                        |
| Feature integration           | Multiple interpreted inputs → integrated representation; align sources and validate permission and availability for each input.                         |
| Recurrent computation         | Input and working carry → updated carry; identify invocation clock, carry ownership and reset/detach effects.                                           |
| Memory retrieval              | Interpreted query and compatible memory → retrieved information; distinguish reads from writes and retain key/value and interpreting-context meaning.   |
| Memory admission              | Authorized experience and memory → updated memory; establish admissible evidence, write and retention effects and phase.                                |
| Value prediction              | Permitted computational state → interpreted estimate; declare target quantity, conditioning and horizon without granting evaluator truth.               |
| Computation control           | Permitted control observation → internal operation decision; declare allowable effects separately from observation construction or operation execution. |
| Candidate decoding            | Computational representation → native candidate solution; distinguish model decoding from binding interpretation and task assessment.                   |

For each interaction in use, the scientific owner defines input and output meanings, all three compatibility dimensions, parameter membership and sharing, state ownership and effects, invocation conditions, differentiation or other learning behavior, and the conditions under which alternatives meet the receiving contract. Reference to established owner definitions is sufficient. Substitution requires preserved guarantees, permissions and lifecycle, not identical mathematics; changed scientific semantics or reference-defining laws require separate formulation and fidelity treatment. No common interface is implied across [TEM](../models/tem/formulation.md), [TEM-t](../models/tem-t/formulation.md) and [HRM](../models/hrm-act/formulation.md).

## Compatibility

Compatibility is established along the three dimensions above, not by shape agreement. Stored or exchanged memory additionally requires compatible representation meaning, interpreting parameters, environment identity, observation vocabulary, spatial interpretation and update/retrieval rules ([memory compatibility](memory/foundations.md#memory-compatibility)). A change to a learned encoder, prior, projection or decoder that determines the interpretation of retained information triggers reassessment before reuse.

## Scientific equivalence and reuse

**Local requirement — Mechanism reuse:** Adopting a generic mechanism shall require justified independent semantics and intended applicability. Its use within a model preserves the model's scientific semantics, with verification appropriate to that use. A candidate may be investigated before adoption; naming it is not an implementation requirement.

**Local requirement — Computational reuse distinctions (Selected):** Scientifically equivalent computations shall reuse a common implementation where their equation, state and update, gradient, lifecycle and compatibility correspondence is justified. Formulation-preserving parameter variation uses configuration; fundamentally different laws retain distinct implementations, sharing subordinate operations where justified. A common purpose, family name or matching tensor shape establishes no equivalence. Specialized implementations remain permitted when equivalence or applicability has not been established, with the unresolved reuse claim explicit.

**Stable clauses:** `Mechanism reuse.a` — justified independent adoption; `Mechanism reuse.b` — per-integration semantics and verification. `Computational reuse distinctions.a` — equivalent, configurable or distinct disposition; `Computational reuse distinctions.b` — evidence-based correspondence and explicit unresolved claims.

| Disposition              | Meaning                                                                                          |
| ------------------------ | ------------------------------------------------------------------------------------------------ |
| Equivalent reuse         | Same law with justified equation, state, gradient and lifecycle correspondence.                  |
| Configured variation     | Admissible values of the same law, supplied as configuration.                                    |
| Compatible substitution  | A distinct implementation meeting the receiving contract, where the owner supports substitution. |
| Composition              | Several existing capabilities composed to satisfy a need.                                        |
| Dedicated implementation | The required transformation is distinct or unsupported.                                          |

A linear projection and a nonlinear MLP may satisfy the same receiving contract without being equivalent. Compatibility for substitution is not evidence of implementation equivalence or unchanged reference fidelity.

## Admission and qualification

Admission of a new mechanism requires independent scientific meaning, declared applicability at least one consumer, the complete contract above, and evidence appropriate to the claimed reuse. A failed equivalence blocks the reuse claim, not model or ecosystem feasibility; a faithful specialized implementation remains permitted. Composite and single-consumer mechanisms remain eligible. Generalization without understanding the state and update law risks coupling distinct models; names such as "memory" or "recurrent model" select no shared abstraction.

Implemented realizations and their numerical conformance remain detailed-design and engineering-verification work ([engineering verification](../foundations/verification.md)); this document admits logical mechanism contracts only.

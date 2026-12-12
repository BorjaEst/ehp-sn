# Computational classification

**Specification ID:** `mechanisms.classification`  
**Depth:** D2 logical and scientific definition.

Mechanism families organize computational responsibility for assessment and navigation. A family name supplies no shared abstraction, no admission and no equivalence claim. The contract governing admission remains the [mechanism contract](contract.md); the decomposition into concrete mechanisms is derived from the model equations at their scientific owners.

## Classification principles

Families group mechanisms by the kind of computation they perform, not by tensor shape, module name or consumer model. A purpose-driven label such as "memory", "recurrent model" or "attention" selects nothing shared: the equation, state and update law, gradient behavior, lifecycle and compatibility must be justified independently for every reuse ([scientific equivalence and reuse](contract.md#scientific-equivalence-and-reuse)).

Three consequences follow:

- Equal-width or equal-name operations in different models are not interchangeable; [MC-03](memory/associative/attractor-retrieval.md) and [MC-08](memory/experience-bank/position-key-attention.md) implement different retrieval laws and retain distinct implementations.
- Different transition equations are not variants of one mechanism behind a mode flag; [MC-01](recurrence/tem-structural-propagation.md) and [MC-06](recurrence/action-conditioned-recurrence.md) remain distinct.
- A family may contain mechanisms with independent learned parameters and separate runtime state whose implementations are nonetheless shared where the law corresponds.

Software allocation of admitted mechanisms is owned by the [software architecture](../foundations/software-arch.md); this classification adds no packaging, interface or ownership rule.

## Representation computation

Representation mechanisms construct interpreted representations from permitted inputs: categorical encoding, temporal filtering, feature integration and conjunction ([representational transformations](representation/transformations.md), [TEM sensory filtering](representation/tem-sensory-filtering.md)). They own no acquired-memory write. Their identities and distinctions survive only where declared; a representation operation may encode a category correspondence owned by a cross-resource contract, but it does not own that correspondence.

## State estimation

State-estimation mechanisms combine predicted and observed information into an updated state and its uncertainty. Normalized product fusion of same-coordinate Gaussian means with diagonal uncertainties is [MC-05](state-estimation/gaussian-fusion.md); the optional convex gated update of a categorical state is [MC-13](state-estimation/gated-categorical-filtering.md). Positive uncertainty and compatible coordinate interpretation are preconditions, not numerical tolerances.

## Recurrent computation

Recurrent mechanisms map an input and a working carry to an updated carry under a declared invocation clock. The coupled hierarchical recurrence [MC-10](recurrence/hierarchical-recurrence.md), the action-conditioned positional transition [MC-06](recurrence/action-conditioned-recurrence.md), the declared GRU [MC-12](recurrence/gru-recurrence.md) and TEM structural propagation [MC-01](recurrence/tem-structural-propagation.md) are distinct laws with distinct carry ownership. Stateful sequence learning and truncation belong to the learning procedures, not to the recurrent mechanism.

## Memory computation

Memory mechanisms retain acquired environmental content and expose controlled retrieval, admission and lifecycle operations ([memory foundations](memory/foundations.md)). Attractor retrieval [MC-03](memory/associative/attractor-retrieval.md), oriented associative update [MC-04](memory/associative/oriented-update.md), the paired experiential bank [MC-07](memory/experience-bank/paired-bank.md), positional-key attention [MC-08](memory/experience-bank/position-key-attention.md) and joint-cue landmark retrieval [MC-09](memory/experience-bank/joint-cue-landmark-retrieval.md) are separate laws. Retrieval reads and admission writes are distinct operations even when composed in one model step.

## Computation control

Control mechanisms select or gate permitted internal operations. Bounded halt/continue control [MC-11](control/bounded-halting.md) is a declared rule over an explicit segment count and logits; reinforcement-based computation control [MC-14](control/reinforcement-control.md) is a candidate learned policy whose formulation and qualification remain open. Control observations and decision effects are defined by the consumer model; the control mechanism owns neither correctness reward nor task completion ([control foundations](control/foundations.md)).

## Spatial traversal computation

Trajectory generation, spatial and categorical route assessment, semantic-constrained route assessment and cost/quality comparison form a candidate traversal family ([spatial traversal](traversal.md)). These are computational responsibilities, not new mechanism admissions: unit length can be a subordinate operation, joint assessment can compose checks, and constrained reference construction requires separate qualification without selecting a solver. Tasks retain movement policy, criterion selection, evidence sufficiency and information permissions.

## Classification boundaries and overlaps

Boundaries are drawn by responsibility and effect, not by code proximity:

| Boundary                                      | Distinction retained                                                                                                                                                                                                                                    |
| --------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Retrieval versus admission                    | [MC-03](memory/associative/attractor-retrieval.md) and [MC-08](memory/experience-bank/position-key-attention.md) read; writes belong to [MC-04](memory/associative/oriented-update.md) and [MC-07](memory/experience-bank/bank-admission.md) admission. |
| Propagation versus recurrence                 | Structural path integration, declared GRU and action-conditioned positional transition have different equations and uncertainty semantics.                                                                                                              |
| Hierarchical versus flat recurrence           | [MC-10](recurrence/hierarchical-recurrence.md) couples two recurrent levels with shared parameters across cycles; [MC-12](recurrence/gru-recurrence.md) is a single cell. Neither is a configured version of the other.                                 |
| Halt control versus learned operation control | Reference halt/continue comparison and a reinforcement-based operation policy have different observables, targets and learning semantics.                                                                                                               |
| Representation versus memory interpretation   | A representation operation may transform returned information; the meaning of retained memory and its interpreting parameters belong to the memory and model owners.                                                                                    |
| Model composition versus mechanism            | A model's segment, schedule and candidate decoding are composition responsibilities, not additional mechanisms.                                                                                                                                         |

A family supplies organization only. Changing family, module or package never establishes scientific equivalence, and a mechanism may serve several families' consumers without acquiring their semantics.

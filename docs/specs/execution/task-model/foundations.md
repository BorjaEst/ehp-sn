# Binding foundations

**Specification ID:** `execution.task-model.foundations`  
**Depth:** D2 logical and scientific definition.

A task–model binding establishes how permitted information, predictions and lifecycle events correspond across independently defined tasks and models. It adapts; it neither redefines task science nor model computation. The four selected profiles are [Arena–TEM](profiles/attractor-memory.md), [Arena–TEM-t](profiles/paired-bank.md), [MazeHard–HRM](profiles/grid-mask.md) and [Prospect–RCMM](profiles/acquisition-grounded.md).

## Scientific definition

Information contracts define shared meaning; the task owns the problem and its permissions; mechanisms or native operations own transformations; the model owns internal composition and behavior; binding adaptation covers model-specific inputs, targets, outputs and state exchange. A profile defines supported correspondence, not an independently configurable scientific model. RouteBind remains a selected model-independent task with no fifth selected model-specific binding.

## Binding contract

A binding declares the task and model variants it connects, permitted input projection and adaptation, category, action, position and target correspondences where needed, temporal alignment, native-output interpretation, boundary-to-state effects and supported execution phases. It enforces the information-access rules, including RouteBind's indirect supervision and Prospect's acquisition and query restrictions, and adapts initialization and reset under task and model protocols.

| Element                  | Required content                                                              |
| ------------------------ | ----------------------------------------------------------------------------- |
| Supported formulations   | The exact task and model/reference variants connected.                        |
| Information requirements | The permitted inputs, their phase availability and the forbidden information. |
| Scientific preservation  | The identities, meanings and lifecycle effects that adaptation must preserve. |

Compatibility, configuration and verification apply to the complete composition, including a direct mapping without a dedicated adapter.

## Information projection

Projection selects authorized information for the required phase. For Arena, projection selects the history and current movement permitted at prediction time. Reachability is not authorization; a projection must not expose evaluator truth, future observations or privileged task capabilities. Phase-dependent availability is part of the projection contract, not an execution detail.

## Scientific correspondence

Correspondence associates task information, model representations and identities using the governing information contracts; the binding applies rather than redefines shared correspondence. No transformation is required where identities already agree.

| Correspondence | Meaning                                                                                                     |
| -------------- | ----------------------------------------------------------------------------------------------------------- |
| Categorical    | Preserve category distinctions and identities; equal cardinality is insufficient.                           |
| Action         | Preserve action meanings and the directional frame; six directions are never silently approximated by four. |
| Spatial        | Preserve spatial identity and action semantics where applicable.                                            |
| Temporal       | Preserve prediction-before-target alignment and phase timing.                                               |

Correspondences are derived unambiguously from resources and representations where possible; otherwise an explicit compatible mapping is required.

## Input adaptation

Adaptation transforms authorized information into compatible model inputs and declares its parameters, state and learning effects. It may be a direct mapping, a computational adapter or a composed chain of adaptations. A transformation may resolve a representation mismatch without making the source and receiving computations equivalent, and an adapter requiring an additional input needs that input's availability and permission established separately.

## Prediction correspondence

Prediction correspondence associates a native prediction event with the identified task answer or target reference. For Arena–TEM, the prediction issued for arrival is associated with the next observation, without resolving that target in the model's prediction view. The learner or evaluator may resolve the reference; the model projection may not expose it before the authorized prediction.

## Output interpretation

Output interpretation converts a native prediction into the submitted representation while preserving its meaning. The task owns correctness. **Local requirement — Prediction-preserving adaptation:** Bindings shall preserve scientific predictions during representation adaptation. Permitted adaptation includes categorical decoding, reshaping and mapping a mask satisfying the task's selected induced-path conditions to its unique represented route. Adding missing segments, removing incorrectly predicted branches or using a shortest-path solver to repair output changes the prediction and shall not be reported as representation adaptation. Invalid-mask judgments remain distinct from ordered-route evaluability and validity, and no decoder may silently choose a successful route through an ambiguous mask. For Prospect, adaptation preserves acquisition-endpoint grounding and query-state compatibility and, at submission, the complete candidate including any model-driven revisions.

**Stable clauses:** `Prediction-preserving adaptation.a` — prediction-preserving representation mapping; `.b` — no repair or ambiguous decoder selection; `.c` — Prospect endpoint-state preservation.

## Lifecycle correspondence

Lifecycle correspondence aligns task events and phases with model invocations and boundary effects. Data consumption owns sequence loading, ordering, batching and continuity; the binding aligns events to model time and lifecycle, not loader positions.

| Event          | Correspondence                                                                                       |
| -------------- | ---------------------------------------------------------------------------------------------------- |
| Initialization | Task initial condition maps to the model's declared initialization; no fabricated prior interaction. |
| Continuation   | Same task continuity maps to carried model state.                                                    |
| State reset    | Only a task event with the model's declared reset semantics resets model state.                      |
| Restoration    | Restored task context maps to compatible model state; incompatible restoration is rejected.          |

Training and evaluation projections require separate audits, including auxiliary losses, callbacks, caches and diagnostics.

## Binding composition

Composition connects reusable capabilities — with no adapter, one adapter or several — while the concrete profile owns the particular scientific correspondence. A configuration-only realization, a dedicated composition of reusable capabilities and a dedicated implementation are all admissible; none implies a universal encoder, mandatory adapter module or common interface.

| Binding       | Input/output and lifecycle owner                                                 | Additional scope                                                                             |
| ------------- | -------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------- |
| Arena–TEM     | Prediction alignment; computation and reset owned by the TEM formulation         | Canonical Arena next-observation targets; no premature target exposure                       |
| Arena–TEM-t   | Prediction alignment; bank and positional state owned by the TEM-t formulation   | Separate corrected positional state, bank and parameters; no TEM state trace assumed         |
| MazeHard–HRM  | Prediction alignment; stopping and mask interpretation owned by HRM and MazeHard | Prediction-preserving adaptation governs ambiguous or invalid outputs                        |
| Prospect–RCMM | Query interaction; formulation and state permissions owned by RCMM               | No query-time start identifier, true semantic graph, oracle reward or environment capability |

A settings-free binding needs profile selection, not a configuration file. Required correspondences are derived or explicitly supplied; temporal and lifecycle mappings may be derived or explicitly supported but never changed arbitrarily.

## Compatibility

Reject incompatible task or model variants, unresolved or incompatible correspondences and unsupported native representations before dependent execution. Information leakage or lifecycle violations invalidate the affected execution or scientific assessment. A scientifically incorrect but lawfully produced prediction remains an evaluated and retained experimental result: unsupported action mapping, premature target access and a wrong predicted observation are different outcomes, not interchangeable failures.

## Configuration responsibilities

| Logical setting                              | Domain and presence                        | Ownership and constraint                                      |
| -------------------------------------------- | ------------------------------------------ | ------------------------------------------------------------- |
| Task variant                                 | Supported formulation; required            | Task scientific definition                                    |
| Model variant                                | Supported formulation; required            | Model or reference computation                                |
| Observation, action, position correspondence | Semantics-preserving mappings; conditional | Derived unambiguously, otherwise explicitly supplied          |
| Output correspondence                        | Supported prediction interpretation        | No repair or changed correctness criterion                    |
| Temporal alignment                           | Task- and model-specific                   | Prediction before target assimilation                         |
| Boundary-to-state mapping                    | Task- and model-specific                   | No arbitrary resets or borrowed state semantics               |
| Execution phase                              | Supported task, model and learning phase   | Binding enforces permissions; learning execution owns updates |

These are logical elements, not necessarily authored parameters. Numerical values and concrete schemas remain unselected.

## Verification

Verification aligns task time and reference computation, audits training and evaluation projections separately, and checks that no retrieval callback, batch field, reward or diagnostic leaks privileged information. Mask, padding, cache, previous-query state and auxiliary-loss paths are reviewed for the same access boundary. A task evaluator may see truth withheld from the model; the binding must not route it back through an apparently harmless auxiliary field.

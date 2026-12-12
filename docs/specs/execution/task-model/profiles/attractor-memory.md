# Attractor-memory prediction

**Specification ID:** `execution.task-model.profiles.attractor-memory`  
**Depth:** D2 logical and scientific definition.

The Arena–TEM profile binds causal next-observation prediction with structural progression and associative memory. The binding adapted to the TEM formulation; it does not define a scientific model of its own ([binding foundations](../foundations.md)).

## Scientific definition

Arena supplies ordered observations, movements and withheld next-observation targets; TEM supplies the reference structural, conjunctive and associative computation and its learned prior. The binding projects the history permitted at prediction time, aligns the model's arrival index with Arena time, and refers the native prediction to the subsequent observation. Corrected reconstruction is a separate learning output, not the prediction ([TEM architecture](../../../models/tem/architecture.md)).

## Applicability and compatibility

The profile applies to a supported TEM reference variant and a compatible Arena topology and vocabulary. Grid4 and grid6 are both admissible only where the selected formulation supports their action domain and spatial semantics; their four and six directional categories are topology-derived and independent of sensory vocabulary size. Never approximate six directions silently using four. A changed reference variant, encoder or decoder is a modified investigation, not this profile.

## Information projection

At the prediction instant the projection supplies the assimilated history through the current observation $O_t$, the movements through $A_{t-1}$, the corrected structural state, history and memory, and the current movement $A_t$. It withholds $O_{t+1}$, any evaluator reference and any target-derived auxiliary field. Projection selects information; it does not adapt it.

## Scientific correspondence

Observation-category mapping preserves the sensory vocabulary identities, and movement-action mapping preserves the directional frame and distinguishes all actions the topology supports. Correspondences are derived from the shared resources where unambiguous and otherwise supplied explicitly; equal cardinality does not establish them.

## Input adaptation

Adaptation supplies the movement in the categorical form the selected TEM variant expects. The reference sensory encoder and shared decoder are TEM's responsibility, not the binding's; a learned or fixed encoding change is part of the model formulation. Training-only masks remain learner views and are not model inputs.

## Prediction correspondence

For an Arena episode with $N$ movements, initial $O_0$ is assimilated but is not one of the $N$ withheld-target predictions. For each $t=0,\ldots,N-1$ the native causal output — the path-integrated prediction, not the corrected reconstruction — is bound to $O_{t+1}$, including the final observation before completion. A final incomplete chunk retains actual length and validity so padding is never treated as another observation, movement or target.

## Output interpretation

The native categorical prediction is submitted against the task vocabulary without changing the answer. The task owns correctness; the binding neither repairs nor reshapes the distribution into a different answer, and evaluator feedback does not enter interpretation.

## Lifecycle correspondence

- **Structural-state initialization.** A new environment initializes the learned prior, clears both environmental memories and clears the filtered sensory history, then assimilates $O_0$; no fabricated arrival movement is introduced.
- **Associative-memory initialization.** Both memories start empty for a new environment and are never carried from another environment; learned parameters persist.
- **Prediction and assimilation correspondence.** Prediction is submitted before the destination observation is assimilated. Only after $O_{t+1}$ arrives do sensory correction and its memory write occur, and those effects cannot feed the already-submitted prediction.
- **Episode continuation.** Same-environment chunk boundaries carry actual values and detach only the declared history, preserving reference consolidation; completion, termination and truncation keep distinct meanings. A batch lane is not an environment identity.

## Configuration contract

The profile requires the supported TEM variant, the Arena variant, derived or supplied distinguishable sensory and movement mappings, and a reconstruction-output correspondence where the selected objective requires it. Timing, privileged access, correctness and lifecycle are fixed, not configurable policies. Trainable-parameter selection belongs to learning execution. No additional independent scientific binding hyperparameters are required.

## Verification

Verification shall check the task-time and reference-computation mapping, prediction-before-assimilation, recurrence and memory lifetime, reset on a new environment and not on a chunk boundary, and absence of premature target exposure. An unsupported native dimension, invalid category mapping or incompatible state prevents the integration; it is not converted into a task failure ([binding verification](../foundations.md#verification)).

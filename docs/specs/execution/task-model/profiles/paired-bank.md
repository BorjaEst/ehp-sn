# Paired-bank prediction

**Specification ID:** `execution.task-model.profiles.paired-bank`  
**Depth:** D2 logical and scientific definition.

The Arena–TEM-t profile binds causal next-observation prediction with positional correction and paired-bank memory. It preserves TEM-t's position and bank pairing and does not assume TEM's state trace ([binding foundations](../foundations.md)).

## Scientific definition

Arena supplies ordered observations, movements and withheld targets; TEM-t supplies action-conditioned positional computation, paired experiential-bank memory and joint-cue correction under the selected EHP operational member. The binding projects the permitted history, aligns the prediction with the subsequent observation and preserves the distinct corrected positional state and bank.

## Applicability and compatibility

The profile applies to the selected TEM-t operational formulation and a compatible Arena topology and vocabulary. The model-level positional restriction of the selected member applies. A substituted positional computation, attention law or decoder is a modified formulation, not a configuration of this profile.

## Information projection

At the prediction instant the projection supplies the assimilated history, the corrected position $e_t$, the current bank and the current movement $A_t$. It withholds $O_{t+1}$ and all evaluator references. Corrected reconstruction becomes available only with the actual observation.

## Scientific correspondence

Observation-category mapping preserves vocabulary identities and movement-action mapping preserves the directional frame under the same topology-derived multi-direction rule as the Arena–TEM profile. Positional representation correspondence is required where the task expresses positions; the model's positional state is inferred, not supplied physically.

## Input adaptation

Adaptation supplies the movement in the form the selected operational member expects. The shared positional key transformation, normalization and sensory values are model responsibilities; identity sensory values and the affine decoder belong to the selected member, not to the binding. Admission decisions are model computation.

## Prediction correspondence

Initial $O_0$ is assimilated, but is not a withheld-target prediction: the empty-bank bootstrap occurs before the first movement prediction. For each transition the native causal output is bound to the subsequent observation, and the corrected reconstruction from the corrected position remains a separate output. Neither corrected prediction nor memory containing the current observation may replace the withheld-target prediction.

## Output interpretation

The native categorical prediction is submitted without repair or reselection, and the task owns correctness. A corrected reconstruction is not reinterpreted as a next-observation prediction during interpretation.

## Lifecycle correspondence

- **Positional-state initialization.** A new environment initializes the shared learned positional prior, clears the bank and assimilates $O_0$ before the first movement prediction.
- **Experiential-bank initialization.** The bank starts empty. Empty-bank reads return a zero retrieved vector without evaluating $\log 0$; the initial conjunction is admitted before the first prediction.
- **Prediction and correction correspondence.** Prediction precedes assimilation; correction requires the actual observation and occurs after it.
- **Memory-admission correspondence.** Admission uses the actual corrected position and actual category; duplicates preserve existing entries and a new conjunction appends. Predictions and hypothetical positions are never admitted.
- **Episode continuation.** Chunk boundaries preserve paired bank and position and detach only the declared history; a new independent environment clears the bank and reinitializes the positional prior.

## Configuration contract

The profile requires the selected operational formulation, the Arena variant, sensory and movement correspondences and, where needed, positional-representation correspondence. Timing, admission semantics and lifecycle are fixed. Trainable-parameter selection belongs to learning execution.

## Verification

Verification shall check the empty-bank bootstrap, causal prediction before correction, position and bank pairing, independent environments from empty banks, reset versus truncation, and the separate trace from TEM. A native dimension or mapping mismatch prevents the integration rather than producing a task failure.

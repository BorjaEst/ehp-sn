# State and lifecycle

**Specification ID:** `models.tem-t.state-lifecycle`  
**Depth:** D2 logical and scientific definition.

This document identifies TEM-t's state categories and their initialization, continuation, reset, bank lifecycle and compatibility semantics. The meaning of the generic operations is owned by the [scientific architecture](../../foundations/science-arch.md#controlled-memory-interventions) and is not restated here. The defining computation is in [TEM-t scientific formulation](formulation.md); composition is in [TEM-t computational architecture](architecture.md).

## Model state

| Category           | Content and ownership                                                                                                        | Initialization                                                                 | Retention and reset                                                                                                   |
| ------------------ | ---------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------------------------- |
| Learned parameters | Shared positional prior, one movement matrix per action, shared positional key projection, correction gate, sensory decoder. | Construction-time policy supplied by the model; reused at environmental reset. | Persist across environments; change only under the declared learning procedure.                                       |
| Positional carry   | Corrected $e_t$.                                                                                                             | Learned prior at a new environment.                                            | Carry within an environment; reset with the bank at a new independent environment; detached at truncation, not reset. |
| Experiential bank  | Paired $(e_i,x_i)$ entries.                                                                                                  | Empty at a new environment.                                                    | Grows by admission only; carried within an environment; cleared with the positional state at a new environment.       |
| Derived caches     | Keys, values and scores derived from the bank and parameters under the declared normalization.                               | Derived from the current bank and parameters.                                  | Not independent scientific state: invalidated when the bank or interpreting parameters change.                        |
| Optimizer state    | Adam moments and counters.                                                                                                   | Owned by the [learning procedure](../../learning/procedure.md).                | Advance only on committed optimizer applications.                                                                     |

Acquired bank entries are forward computational state, not independent optimizer-managed parameters; through-memory gradients do not change that classification.

## State initialization

At a new environment TEM-t initializes the shared learned positional prior and an empty bank, assimilates the actual $O_0$, bypasses empty-bank correction and admits its conjunction before any movement prediction. It retains learned parameters. $O_0$ is not a transition destination and produces neither a scored next-observation prediction nor an invented initial consistency loss.

Construction-time initialization must use finite, nondegenerate, nonconstant random values for the prior, with a declared initialization policy for the other parameters. Neither TEM's nor HRM's numerical initializers are inherited. An exactly zero prior with an empty bank yields zero positional states at every step, and normalized positional scores are bilinear in keys so their first derivatives vanish at that condition; decoder parameters may still learn sensory frequencies, but the model cannot learn position. This is a positional-degeneracy argument under the selected objective with no added noise, not a guarantee that nonzero initialization yields useful representations ([TEM-t configuration](configuration.md)).

## Temporal computation protocol

The composed step order is:

1. At a new environment initialize the shared learned positional prior and empty bank; assimilate actual $O_0$, bypass empty-bank correction and admit its conjunction before any movement prediction.
2. With corrected $e_t$ and bank $\mathcal B_t$, propagate by $A_t$, read sensory values with the predicted position and decode the next-observation distribution. Submit/store this prediction before exposing actual $O_{t+1}$.
3. Once $O_{t+1}$ arrives, compute the joint sensory/positional landmark read against the existing bank, correct position and form the distinct corrected sensory prediction.
4. Evaluate duplicate admission on the actual category and corrected position. Preserve the bank on a duplicate; otherwise append the paired conjunction with the same entry identity and order on both sides.
5. Carry corrected position and bank within the environment.

The model therefore has three distinct progressions: environmental arrival index, internal retrieval iterations at fixed environmental time (one iteration in the selected member), and the optimizer update index of the learning procedure. They are not interchangeable. Prediction needs no actual destination observation; correction does, and cannot be scheduled before that evidence.

## Experiential bank lifecycle

The bank grows by admission, not by a periodic write requirement. On a duplicate visit the existing entry is preserved; on a non-duplicate conjunction the paired entry is appended. The two sides retain the same part identity and order. No replacement, capacity limit, eviction or decay is introduced; introducing one would change this member unless separately justified.

Reads are read-only on the bank for both pathways. The empty-bank read is a zero retrieved vector and the empty-bank correction is bypassed; a one-entry bank retrieves its sole value. Zero and one memory are mathematically total by construction, not special-cased by a separate code path. Entry growth is admission-driven; any capacity or eviction policy would require its own scientific definition.

The bank is environmental knowledge, so it is cleared at a new independent environment and is never a parameter. A bank retained as an endpoint for later read-only reasoning has a distinct permission regime: reads are permitted, admission and correction from hypothetical predictions are not ([Prospect](../../tasks/prospect.md), [RCMM retained state](../rcmm/retained-state.md)).

## Memory–parameter compatibility

The bank and the learned parameters are jointly interpreted. Compatibility requires the same positional normalization, key mapping, interpreting projection parameters and sensory value encoding from admission through retrieval; equal dimensions alone do not establish it. The paired-bank, attention and landmark mechanisms must receive the same effective normalization epsilon and compatible positional key semantics.

Changing the admission threshold establishes a new acquisition condition and does not retroactively alter admitted entries. Changing normalization or interpreting parameters changes memory interpretation and requires compatibility reassessment before reuse; derived caches are invalidated. Effective settings and their composition provenance are recorded under scientific traceability ([reproducibility](../../experiments/reproducibility.md)). Restoration is assessed against interpreting parameters and provenance, not shapes alone.

## State retention and reset

Same-environment continuation carries the corrected position and the bank. A truncation boundary preserves their forward values and detaches the declared gradient history; it is not an environmental reset. A new independent environment resets the positional state and the bank together while retaining learned parameters. Learned parameters persist across environments.

Restoration of a retained bank without its compatible parameters and convention is not a valid continuation. A knowledge snapshot is not automatically a training checkpoint. Incompatible restoration is rejected rather than approximated ([controlled memory interventions](../../foundations/science-arch.md#controlled-memory-interventions)).

## Gradient history

Within the declared window, gradients flow through the action-conditioned recurrence, permitted keys and values, reads, correction and retained differentiable memory representations into the learned parameters. The discrete admission decision is a fixed gate for that backward pass unless an explicit modification supplies another estimator. Truncating gradients does not clear experience; the bank keeps its forward values across the boundary.

Independent evaluation preserves parameters and retained knowledge and permits only transient reasoning state to evolve. Query-time admission, correction from predicted observations and memory decay are not authorized effects of a read-only regime.

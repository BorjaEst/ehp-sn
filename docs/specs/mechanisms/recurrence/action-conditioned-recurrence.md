# Action-conditioned positional recurrence

**Specification ID:** `mechanisms.recurrence.action-conditioned-recurrence`  
**Depth:** D2 logical and scientific definition.

MC-06 owns the transition of a positional representation under a declared movement. It returns a new positional state and performs no sensory assimilation, no correction and no experiential-memory write.

## Scientific formulation

For row-valued positional state $e$ and movement $a$,

$$
e'=\tanh(eW_a),
$$

with one learned matrix $W_a\in\mathbb R^{d_e\times d_e}$ per interpreted movement. The initial supported profile fixes tanh. The mechanism preserves the positional transition law of the TEM-t reference; it does not own the reference's sensory retrieval or correction.

## Information inputs and outputs

Inputs are a compatible positional representation, an interpreted action from a nonempty finite domain $\mathcal A$, and the learned parameters supplied by the composition. The output is the new positional state in the same representation. Physical movement admissibility is task-owned; the action-to-matrix correspondence is binding-owned. The mechanism does not depend on topology families: four-action grid4 and six-action grid6 domains fit the same contract with the same recurrence implementation.

## Action-conditioned transition

The transition is nonlinear, has no bias term, and writes no experiential memory. Unknown actions, incompatible dimensions or interpretations and unsupported activation selections prevent dependent execution. The mechanism is also used for hypothetical rollout positions: whether the returned state is corrected environmental carry or a transient predicted position is decided by the consuming model, which also governs any correction applied afterwards.

## Positional representation compatibility

Compatibility requires the same positional interpretation and coordinate convention across successive invocations and between this mechanism and any memory or retrieval mechanism consuming its output. Equal dimensions do not establish compatibility: a model may use the same width for a differently interpreted vector. Action meanings must correspond across the task and the model; a declared correspondence is required before the transition is invoked.

## State and differentiation

The working positional state is a carry, not acquired memory. Parameters persist across invocations and change only under authorized learning. The transition is differentiable in its inputs and parameters; whether the result is corrected, discarded or admitted further is model-owned and may introduce fixed gates elsewhere.

## Configuration contract

| Setting                    | Domain and presence                                                                                        |
| -------------------------- | ---------------------------------------------------------------------------------------------------------- |
| Positional dimension $d_e$ | Required positive integer, or uniquely derived through composition; no default                             |
| Action domain              | Required nonempty finite interpreted domain; no default                                                    |
| Activation                 | Fixed tanh for the initial profile; other families outside the initial profile                             |
| Movement matrices          | One learned $d_e\times d_e$ matrix per action; count derived from the action domain; values are parameters |

Missing required settings, unknown actions, incompatible dimensions or interpretations and unsupported activation selections are rejected before execution with the violated condition identified ([configuration](../../foundations/config.md)). The generic mechanism admits $d_e\ge1$; model-level restrictions are owned by the consumer ([TEM-t configuration](../../models/tem-t/configuration.md)).

## Verification

D2 acceptance checks: action correspondence, dimension and interpretation compatibility, unknown-action rejection, absence of memory writes and absence of sensory correction, and parameter preservation during forward execution. Numerical conformance and gradient behavior remain detailed-design and verification obligations ([engineering verification](../../foundations/verification.md)).

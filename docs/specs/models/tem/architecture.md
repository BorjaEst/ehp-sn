# Computational architecture

**Specification ID:** `models.tem.architecture`  
**Depth:** D2 logical and scientific definition.

This document defines how TEM's constituent computations compose: information flow, allocation to reusable mechanisms, and the model-specific remainder that no mechanism owns. The defining equations and variants remain owned by [TEM scientific formulation](formulation.md); mechanism laws and their configuration contracts remain owned by the [mechanism documents](../../mechanisms/contract.md); shared state-operation semantics belong to the [scientific architecture](../../foundations/science-arch.md), and TEM's own state is defined in [TEM state and lifecycle](state-lifecycle.md).

## Information inputs and outputs

TEM receives a task-permitted arrival category $x_t$, the movement $a_t$ that arrived there, and its retained environmental memories $M_{t-1}$ (with $M^x_{t-1}$ when separate sensory inference memory is enabled). It produces the next-observation prediction distribution for $O_{t+1}$, the corrected structural and conjunctive states, and the memory update. No position identifier is an input: the structural state is inferred, not supplied. In Arena, $x_t$ maps to $O_t$ and the arrival action to $A_{t-1}$ ([Arena](../../tasks/arena.md)); index and target mapping are the binding's responsibility ([task-model foundations](../../execution/task-model/foundations.md)).

The three sensory distributions of the formulation share a decoder but not permission to read the current target. Prediction is submitted before the destination observation is exposed; corrected reconstruction and its memory write occur only after it arrives. Training masks are learner/evaluator permissions, not model inputs.

## Computational composition

**MCFG-01 adaptation boundary (Proposed):** Compatible categorical and action correspondences may use generic binding maps; TEM owns the reference sensory encoder and shared decoder composition. Internally, MC-02 owns filtering and conjunction (its constituent transforms may be independently assessed for reuse); MC-01 provides structural propagation, MC-03 attractor retrieval, MC-04 associative update and MC-05 precision fusion. The generative, inference and acquisition schedules of the formulation remain authoritative. Reusing operations is distinct from admissible parameter/profile variation and from changes to the defining encoder, latent transformation or decoder; such architecture changes require an identified modified formulation, not substitution within a faithful reproduction.

**D2 logical design:** TEM composes structural propagation, stream sensory filtering and conjunction, attractor retrieval, sensory decoding, precision-based correction and associative writes. Its sensory correction and prediction paths intentionally share learned representations but not permission to read the current target early.

| Trigger / phase                     | Collaboration and state effect                                                                                                                                       | Consumer guarantee / failure boundary                                                                                       |
| ----------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| New environment, actual $O_0$       | Initialize learned structural prior, clear environmental memories and sensory history, then assimilate the initial observation; retain trained parameters            | No fabricated arrival movement or scored next-observation prediction at initialization                                      |
| Movement $A_t$ from corrected state | Structural propagation → generative attractor on pre-arrival memory → designated-stream decoder; retain prediction for target $O_{t+1}$                              | Neither sensory correction using $O_{t+1}$ nor its memory write can feed this prediction                                    |
| Actual $O_{t+1}$ available          | Encode/filter sensory evidence; optional sensory-cued attractor and uncertainty networks → normalized precision fusion → corrected structural and conjunctive states | Filter stream dimensions, cue interpretation and positive uncertainty satisfy the defining contracts                        |
| Assimilation complete               | Form declared oriented associative factors and apply reference forgetting/masks/clipping schedule; retain corrected state/history for next movement                  | Preserve factor-bank versus carried-matrix timing; current-step writes cannot retroactively change the submitted prediction |
| BPTT boundary in same environment   | Carry actual structural/sensory/memory values, consolidate under the chosen reference, detach scoped history                                                         | No environment reset; boundary clipping/forgetting remains part of the selected formulation                                 |
| Training update                     | Model-owned objective consumes permitted losses; the [learning procedure](../../learning/procedure.md) commits only its authorized parameter update                  | Initial paper/TF1 scope is not silently assigned TF2 schedules or window size                                               |

Attractor iterations occur inside a read and preserve its source memory. Stream scheduling is part of that read contract, not orchestration freedom to substitute arbitrary attention. Unsupported dimensions, masks or reference variants prevent a fidelity claim; the binding detects time/access mismatch before evaluation ([task-model foundations](../../execution/task-model/foundations.md)). This composition is dataset-first and adds no simulator requirement.

**MCFG-01e/g — Reference composition and reconciliation (Proposed):** Reference presets intended for later realization under the TEM model configuration compose the existing MC-01–05 values with the model-owned settings; no concrete configuration files or schema are selected here. Grid4/grid6 differ in interpreted movement categories (4/6) and action-mixing widths (15/20). Both retain five streams, structural dimensions (30,30,24,18,18), phase dimensions (10,10,8,6,6), vocabulary 45, compressed width 10 and total conjunctive width 400; fixed two-hot encoding, hierarchical transitions/generative retrieval, retentions (.01,.70,.91,.97,.99), attractor retention 0.8, generative iterations (5,4,3,2,1) and fully connected sensory-cued retrieval with (5,5,5,5,5) iterations. The model-owned prior, decoder, correction and objective selections complete the reference composition without copying mechanism equations.

**Reference distinctions to keep explicit:** prior log-scale offset none/−2; correction midpoint 400/0; action-mixing hidden bias present/absent; post-initial generative uncertainty separately parameterized/unit standard deviation; BPTT windows 25/75. TF1 shares transition-mean computation across generation and inference but not their uncertainty parameters. Its ordinary deterministic path propagates inferred means. Generative uncertainty is computed but unused in ordinary deterministic prediction and need not receive the inference uncertainty network's learning signal. TEM's trainable prior must not be replaced by HRM's nontrainable initial-state-buffer convention ([HRM formulation](../hrm-act/formulation.md)).

**Initial-observation adaptation disclosure:** The supplied inspection of pinned TF1 batch preparation reports destination observations and first-observation prior use without propagating its associated first movement. EHP instead explicitly assimilates Arena $O_0$ before $A_0$, as the composition above requires. This is a disclosed binding adaptation, not exact source trajectory alignment. The batch-preparation source was not independently retrieved during integration; the supplied inspection is its provenance. Exact trajectory and numerical correspondence remain verification obligations ([TEM verification](verification.md)).

## Structural representation

### Multiscale structural state

Structural state is a set of per-stream vectors, each interpreted relatively to the model's learned prior rather than as an externally supplied position. The streams have declared structural and phase dimensions and their sensory decoding uses the designated fine stream. Dimensions are declared configuration, not inferred from tensor shapes; per-stream dimensions that differ from the reference factor are a generalized profile, not the reference one.

### Learned structural prior

The initial structural condition is a learned prior, shared across environments and reused on reset, not a zero buffer or a fixed standard Gaussian. A zeroed carry buffer in reference code is an initialization placeholder, not evidence of a zero prior. The prior's parameterization and its distinction from externally supplied initial means belong to [TEM configuration](configuration.md); the generative law belongs to the [formulation](formulation.md).

### Action-conditioned structural propagation

Propagation maps a corrected structural state and the arriving movement to a path-integrated mean and an uncertainty distribution, retaining the residual action transform, component clipping, stream connectivity and uncertainty formulation of the reference. It is owned by [MC-01 TEM structural propagation](../../mechanisms/recurrence/tem-structural-propagation.md); the initial prior is a separate boundary, not a fictional movement. Stream dimensions, connectivity and the uncertainty profile are supplied by the consuming composition.

## Sensory representation

### Sensory encoding

TEM owns its reference sensory encoder composition: a fixed injective two-hot category code or a learned compression, with the code-capacity condition and codebook stability obligations of the formulation. The encoder's semantic identity, not merely its width, determines whether retained memory may be reinterpreted. Generic binding maps may supply compatible categorical correspondences, but the encoder and its decoder are TEM's responsibility.

### Temporal sensory filtering

Filtering is independent of encoder selection and is owned by [MC-02 TEM sensory filtering and conjunction](../../mechanisms/representation/tem-sensory-filtering.md). It retains a per-stream exponential sensory history with a declared initialization, fixed centering/ReLU/L2 normalization and a learned per-stream scale, and preserves the complement relation between the retained-history coefficient and the smoothing coefficient. The initial retained-history coefficient is configuration; the subsequently learned coefficient is a parameter.

### Structural–sensory conjunction

Conjunction aligns the selected structural phase coordinates with the sensory vector through derived repeat/tile maps and an elementwise product followed by the fixed clipped leaky-ReLU. Conjunctive dimension $d_p^f=d_{phase}^f d_c$ is derived, not independently configurable. Changing the selection law, the alignment or the activation is a formulation change rather than a configuration alternative. The mechanism has no acquired-memory write; its output is the code that retrieval and acquisition consume.

## Associative memory

### Associative memory matrices

The model's environmental knowledge is held in oriented fast memories: a generative memory over conjunctive codes and, when enabled, a separate sensory-inference memory. Their logical shape follows the total conjunctive dimension and the declared connectivity and masks. Memory instances are distinct from learned parameters and from optimizer state. Sharing an implementation does not tie the generative and inference memories or their schedules.

### Scheduled attractor retrieval

Retrieval is owned by [MC-03 scheduled attractor retrieval](../../mechanisms/memory/associative/attractor-retrieval.md). It preserves the retrieval equation, configured connectivity, per-stream finite iteration counts, retention coefficient and clipped leaky-ReLU activation. It is read-only on source memory; its local iterative states are transient. Generative and sensory-cued reads may share code with distinct masks, schedules and memory instances, and stream scheduling is part of the read contract.

### Oriented associative update

The write is owned by [MC-04 oriented associative update](../../mechanisms/memory/associative/oriented-update.md). TEM supplies the inferred and retrieved codes, the effective retention and remembering coefficients, the model-declared consolidation window and the gradient-detachment boundary; mechanism-level coefficient domains, masks and clipping profiles remain at the mechanism owner. The update writes environmental knowledge even when only forgetting occurs. The generative and inference uses may share the law but not their runtime memory.

## Structural inference and correction

### Sensory-cued structural inference

Where correction is enabled, the sensory-cued read produces an inferred structural mean and positive standard deviation through stream-specific networks, with diagnostics (retrieved structural magnitude before clipping and sensory reconstruction error) supplied as detached inputs. Disabling correction makes the sensory-cued memory and retrieval, both correction networks, the correction-specific schedule and its consistency loss inactive; generative retrieval and its decoder remain active. Direct sensory-to-structural inference is outside the proposed initial profile.

### Uncertainty estimation

Two layers of uncertainty must be distinguished: path-integration uncertainty computed by the propagation mechanism, and the model-owned correction uncertainty whose schedule ramps with training. The model supplies the correction network, its detached diagnostics and the schedule; the propagation mechanism supplies its own network without owning the correction diagnostics. Positive diagonal uncertainty is mandatory; deterministic means do not authorize omitting uncertainty.

### Gaussian fusion

Fusion is owned by [MC-05 normalized Gaussian fusion](../../mechanisms/state-estimation/gaussian-fusion.md). It combines the path-integrated and inferred distributions by the normalized precision product with fixed diagonal covariance; an unnormalized average is not a substitute. Without correction the path-integrated distribution is used. Fusion changes the deterministic inference mean even though no latent sampling occurs.

## Sensory prediction and reconstruction

### Shared sensory decoder

TEM owns one decoder shared across the reconstructed, inferred-structural and predictive retrieval paths: an affine–ELU–affine/softmax network whose aggregation sums over the designated stream's structural phases, with a trainable scalar and a trainable sensory bias. Sharing the decoder does not permit target leakage into prediction, and a valid designated stream plus a positive decoder hidden width are model configuration rather than mechanism settings. Reference selection fixes the finest stream and the reference width; a modified profile may change the width but not the architecture under a fidelity claim.

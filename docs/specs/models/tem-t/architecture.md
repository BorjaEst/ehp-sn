# Computational architecture

**Specification ID:** `models.tem-t.architecture`  
**Depth:** D2 logical and scientific definition.

This document defines how TEM-t's constituent computations compose: information flow, allocation to reusable mechanisms, and the model-specific remainder. The defining equations and the selected operational member remain owned by [TEM-t scientific formulation](formulation.md); mechanism laws and configuration contracts remain owned by the [mechanism documents](../../mechanisms/contract.md). Bank and carry lifecycle semantics are in [TEM-t state and lifecycle](state-lifecycle.md).

## Information inputs and outputs

TEM-t receives a task-permitted categorical observation $x_t$, the movement $A_t$ and its paired experiential bank $\mathcal B_t$. It produces the next-observation distribution for $O_{t+1}$ from the path-integrated position, the corrected position after the observation arrives, and the (possibly appended) bank. No physical-position identifier is an input; the position is recurrent state.

Prediction precedes evidence: with the corrected $e_t$ and bank $\mathcal B_t$, the model propagates by $A_t$, reads sensory values at the predicted position and decodes the next-observation distribution, which is submitted before $O_{t+1}$ is exposed. The corrected position and its second sensory path require the actual observation and cannot be scheduled before that evidence. The two sensory paths are distinct outputs; corrected reconstruction is not a withheld-target prediction.

## Computational composition

**MCFG-02 adaptation boundary (Proposed):** The binding provides compatible observation and action correspondences. The selected EHP operational member composes MC-06 positional computation, MC-07 paired bank, MC-08 shared positional query/key transformation and sensory retrieval, MC-09 joint-cue landmark retrieval and correction, and the TEM-t-owned sensory decoder. Preserve the declared sensory value encoding and the shared projection/normalization correspondence from admission through retrieval and interpretation. Supported parameter variation is bounded by the mechanism contracts; changing the encoding law, key/query correspondence or decoder architecture is a modified formulation, not an unrestricted member setting. A changed representation or interpreting parameter context requires reassessing the bank and derived caches before reuse ([associative storage and retrieval](../../mechanisms/memory/foundations.md), [RCMM retained state](../rcmm/retained-state.md)).

The composition is not a set of interchangeable primitives with the same names as TEM's: action-conditioned positional recurrence, paired-bank retrieval and joint-cue correction are distinct from TEM's structural propagation and attractor retrieval, and the two models share only proven subordinate maps. Reusing an operation does not share its instances, parameters, bank or random stream.

**Model-specific remainder:** TEM-t owns the learned positional prior, the sensory decoder, the admission policy invocation and the composition of the two sensory paths. It does not own generic attention mechanics, positional recurrence or bank storage, which are mechanism responsibilities.

## Positional representation

### Learned positional prior

Each environment starts from a shared learned positional prior, reused on reset, with an empty bank. The prior is a learned vector, not a zero buffer; the initialization policy and the degeneracy analysis of an exactly zero prior are configuration matters ([TEM-t configuration](configuration.md)). The prior supplies the initial position used to assimilate $O_0$ before any movement prediction.

### Action-conditioned positional recurrence

Positional recurrence is owned by [MC-06 action-conditioned positional recurrence](../../mechanisms/recurrence/action-conditioned-recurrence.md): tanh is fixed for the initial supported profile, and one learned matrix per interpreted action is supplied by composition. Matrix count is derived from the action domain; the mechanism does not depend on topology families, and physical movement admissibility remains task-owned. Forward execution performs no sensory correction and writes no experiential memory, so the same mechanism can supply either the environmental carry or a hypothetical rollout position.

## Sensory representation

Sensory encoding must be consistent between admission, retrieval and interpretation. In the selected operational member the sensory value is the categorical one-hot identity, so the vocabulary cardinality is the value dimension and there is no trainable value projection. Changing the encoding law is a formulation change. The sensory decoder remains TEM-t-owned and maps retrieved values to an affine categorical-logit distribution.

## Experiential memory

### Paired experiential bank

The bank is owned by [MC-07 paired experiential bank and admission](../../mechanisms/memory/experience-bank/paired-bank.md): positional rows and sensory categories are admitted as paired entries with a single identity and order on both sides. The bank carries only corrected conjunctions from actual observations. Bank sharing between the two read paths requires explicit state ownership and compatibility; code reuse alone shares nothing at runtime.

### Positional keys

Positional keys are formed by the shared positional query/key transformation with fixed identity-affine z-score normalization and no trainable affine terms. The query and key share one projection, while sensory values use a distinct projection or identity encoding. Normalization and key-projection semantics must be identical between admission and both read paths.

### Sensory values

Sensory values are the admitted categories under the declared encoding. In the controlled categorical regime they are identity one-hot values; a different value encoding requires a modified formulation and a reassessment of retained memory.

### Duplicate admission

Admission is owned by [MC-07](../../mechanisms/memory/experience-bank/bank-admission.md) under the selected equality/cosine predicate. The model supplies the positional threshold and stabilization, the categorical identity comparison, the zero-vector convention and the duplicate disposition (preserve the existing entry, append otherwise). The admission decision is a discrete gate: it is fixed for the backward pass unless an explicit modification supplies another estimator.

## Attention-based retrieval

### Position-key sensory attention

Sensory retrieval is owned by [MC-08 position-key sensory attention](../../mechanisms/memory/experience-bank/position-key-attention.md). It uses one softmax retrieval iteration, the shared positional projection, stabilized per-vector normalization and the memory-count logarithmic scale; an empty bank returns a zero retrieved vector and a sole-entry bank returns that entry's value. Retrieval is read-only on the bank.

### Joint-cue landmark retrieval

Landmark retrieval and correction are owned by [MC-09 joint-cue landmark retrieval and correction](../../mechanisms/memory/experience-bank/joint-cue-landmark-retrieval.md). The joint score is the elementwise product of sensory and positional similarity, not a sum or concatenation. The selected member reads raw positional bank values with identity return projection and one retrieval iteration; sensory-only landmark retrieval is a distinct variant, not an unnoticed fallback, because aliasing can produce incompatible positional cues.

## Positional inference and correction

### Learned correction gate

Correction combines the path-integrated position and the retrieved landmark with an elementwise sigmoid affine gate on the concatenated pair. The gate is a learned network owned by the model, supplied to the mechanism as an interpreting parameter. Empty-bank correction is bypassed. The corrected position is the environmental carry used for the next movement and for admission; the corrected read's sensory output supplies the second sensory loss but cannot replace the withheld-target prediction.

## Sensory prediction and reconstruction

TEM-t owns one learned affine sensory-logit decoder shared by both sensory paths. The decoder is active for every nonempty read and for the empty-bank case through its learned prior; it is not a mechanism parameter default. Sharing the decoder does not permit the corrected path (which uses $x_t$) to feed the next-observation prediction. Decoder width and initializer are model configuration ([TEM-t configuration](configuration.md)); numerical realization and gradients remain detailed-design work ([TEM-t verification](verification.md)).

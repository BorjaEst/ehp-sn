# Joint-cue landmark retrieval and correction

**Specification ID:** `mechanisms.memory.experience-bank.joint-cue-landmark-retrieval`  
**Depth:** D2 logical and scientific definition.

MC-09 retrieves a positional landmark estimate from the [paired experiential bank](paired-bank.md) using the actual sensory category jointly with the predicted position, and returns a gated corrected position. The mechanism reads the bank; it does not write it.

## Scientific formulation

With predicted position $e_t^{PI}$, positional bank $E$, sensory similarity scores $s_x=x_tX^{\mathsf T}$ and positional similarity $s_e=k(e_t^{PI})K^{\mathsf T}$, the joint-cue variant uses elementwise multiplication of the two similarity vectors — not concatenation or addition:

$$
e_t^{ret}=f_r\!\left[\operatorname{softmax}\left(\beta_c(n)(s_x\odot s_e)\right)E\right],\qquad
e_t=e_t^{PI}+a_\theta(e_t^{ret},e_t^{PI})\odot(e_t^{ret}-e_t^{PI}).
$$

Sensory similarity must use the declared sensory encoding consistently; identities are not determined by arbitrary embedding-array indices. The corrected-position read supplies a revisited sensory prediction distinct from the withheld-target next-observation prediction.

## Information inputs and outputs

Inputs are the path-integrated predicted position, the actual sensory category, the compatible bank and the shared normalization, key and interpreting parameters. Outputs are the landmark estimate and the corrected position. The mechanism is invoked only after the actual observation is available; using it to construct a prior prediction would leak the target.

## Positional and sensory cues

The positional cue reuses the shared positional key transformation and normalization of [MC-08](position-key-attention.md). The sensory cue is a similarity between the actual categorical encoding and the bank's admitted sensory representations. For the controlled categorical regime the EHP member uses raw positional values as the return projection (identity $f_r$) and an elementwise sigmoid affine correction gate on the concatenated retrieved and path-integrated position; the gate is a learned network, not a scalar heuristic.

## Joint retrieval scoring

The joint score is the elementwise product of positional and sensory similarity, sharpened by the base attention scale $\beta_{c,0}=1/\sqrt{d_k}$ and the logarithmic memory-count multiplier $\beta_c(n)$; the base scale is derived and not independently configurable. The product raises scores only where both cues agree; addition or concatenation would admit entries matching either cue alone and is a different law.

## Landmark estimation

The landmark estimate is the attention-weighted returned positional bank. With the identity return projection it is the attention-weighted raw positional bank. Learned return projections and gates remain explicitly identified interpreting parameters, not numerical defaults inferred from dimensions.

## Gated positional correction

Correction moves the predicted position toward the landmark estimate through the learned gate. The gate's inputs are the retrieved and path-integrated positions; any additional input, such as working-state context, requires its own availability and permission and is not part of this member. A changed gate law or a changed return projection is a different formulation.

The paper also describes sensory-only landmark retrieval; it is a separate variant because aliasing can produce incompatible positional cues. Sensory-only correction is a distinct selected variant if adopted, not an unnoted fallback.

## Empty-bank behavior

Correction is bypassed for an empty bank; the mechanism does not fabricate a landmark. A single-entry bank retrieves that entry under the same scoring law. A sole-entry and empty-bank read must not evaluate $\log 0$.

## State and differentiation

The bank is read-only for this mechanism; the returned positional carry changes, not the bank. Differentiation flows through the query, permitted keys and values, the projections and the gate. A downstream admission decision is a fixed gate owned by [MC-07](bank-admission.md).

## Configuration contract

| Parameter or setting                             | Admissible domain                               | Presence and default                    |
| ------------------------------------------------ | ----------------------------------------------- | --------------------------------------- |
| Positional dimension $d_e$                       | Positive integer                                | Composition-supplied; no default        |
| Key dimension $d_k$                              | Positive integer                                | Composition-supplied; no default        |
| Sensory vocabulary                               | Compatible identified finite categorical domain | Composition-supplied; no default        |
| Normalization epsilon $\epsilon_{\mathrm{norm}}$ | Positive finite real                            | Composition-supplied; no default        |
| Base attention scale $\beta_{c,0}$               | $1/\sqrt{d_k}$                                  | Derived; not independently configurable |

MC-09 shall receive the same effective $\epsilon_{\mathrm{norm}}$ and compatible positional normalization, key mapping and interpreting projection parameters as MC-08. Inconsistent normalization, key mappings or interpreting parameters between the two reads reject the composition. Missing or invalid dimensions and vocabulary, or unsupported capacity, eviction or decay policies, are rejected before dependent execution.

## Verification

Review cases: empty, sole-entry and multiple-entry reads; aliased sensory categories with distinguishable positions; incompatible normalization or key mappings between MC-08 and MC-09; derived logarithmic scales; bypass on an empty bank; and the distinction between sensory-only and joint-cue correction. These are specified assessment obligations, not executed numerical or gradient conformance evidence ([engineering verification](../../../foundations/verification.md)).

# TEM sensory filtering and conjunction

**Specification ID:** `mechanisms.representation.tem-sensory-filtering`  
**Depth:** D2 logical and scientific definition.

MC-02 owns sensory encoding, multiscale temporal filtering and structural–sensory conjunction. Its output is the conjunctive code that retrieval and acquisition consume; it writes no acquired memory.

## Scientific formulation

Compress one-hot observation $x_t$ to $c_t=f_c(x_t)$. For each stream $f$,

$$
b_t^f=(1-\alpha_f)b_{t-1}^f+\alpha_fc_t,\quad 0<\alpha_f<1,\qquad
N(b)=\frac{\operatorname{ReLU}(b-\operatorname{mean}b)}{\lVert\operatorname{ReLU}(b-\operatorname{mean}b)\rVert_2},\qquad
\tilde x_t^f=T_fw_p^fN(b_t^f).
$$

Zero norm is mapped to zero, not divided by zero. The code calls the retained-history coefficient $\operatorname{sigmoid}(\gamma_f)=1-\alpha_f$; confusing these complements reverses the intended time scale. The conjunction of a structural selection with the filtered sensory vector is elementwise, followed by the fixed activation $f_p(v)=\operatorname{LeakyReLU}_{0.01}(\operatorname{clip}_{[-1,1]}v)$.

## Information inputs and outputs

Inputs are the actual categorical observation, a compatible categorical encoding or vocabulary, the per-stream retained-history initialization, the phase-selection declaration and, when movement-only filtering is selected, an explicit movement-occurrence input. Outputs are per-stream filtered sensory vectors and the conjunctive representation. New environments initialize sensory history to zero; initialization composes explicitly with the model's initial-observation protocol.

## Sensory encoding

The initial encoders are bounded to two alternatives; one-hot passthrough, arbitrary embeddings, random projections, convolutional and transformer encoders are not initial profiles.

| Encoder                                     | Fixed law and required configuration                                                                                                                                                                                                       | Compatibility                                                                                                                                                                                                           |
| ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Fixed injective two-hot (primary reference) | Identified finite nonempty category domain; integer $d_c\ge2$; explicit or deterministically derived stable category-to-code correspondence. Each binary code has exactly two active coordinates; distinct categories have distinct codes. | $d_x$ derives from the vocabulary and must satisfy $d_x\le d_c(d_c-1)/2$. No trainable encoder parameters. The correspondence remains stable wherever learned representations or compatible retained memory are reused. |
| Learned compression                         | The same vocabulary; integer $d_c\ge2$ and positive integer hidden width $d_h$; $c_t=U\operatorname{ELU}(Bx_t+b)+c$, linear output.                                                                                                        | No guaranteed injectivity or two-hot capacity constraint. Learned encoder parameters participate in representation and memory-exchange compatibility.                                                                   |

Minimum two-hot dimensions for vocabularies 16, 32, 45, 64, 128 and 256 are respectively 7, 9, 10, 12, 17 and 24; the exact reference codebook ordering is a fidelity obligation, not established by capacity alone. Insufficient two-hot capacity and duplicate category codes are rejected.

## Multiscale temporal filtering

Filtering is independent of encoder selection. Configuration specifies one finite initial retained-history coefficient $\rho_f\in(0,1)$ per stream, initializing the trainable $\gamma_f$ so that $\operatorname{sigmoid}(\gamma_f)=\rho_f$ and $\alpha_f=1-\operatorname{sigmoid}(\gamma_f)$. Configuration specifies initialization, not the subsequently learned coefficient. Mean centering, ReLU, L2 normalization with zero mapped to zero, and a learned sigmoid scalar $w_p^f=\operatorname{sigmoid}(\beta_f)$ per stream are fixed parameterizations.

The ordinary reference initializes $\rho=(0.01,0.70,0.91,0.97,0.99)$, hence $\alpha=(0.99,0.30,0.09,0.03,0.01)$; ordinary hierarchical investigations require strictly increasing initial retained-history coefficients from fine to coarse, and equal or differently ordered scales require an identified architectural-control profile. This is an EHP selection, not a universal author requirement, and it does not constrain learned ordering. Each stream requires a finite initial sensory-scale logit, with initial logit 1.0 in the ordinary reference.

| Update policy     | Meaning                                                                                                                                                                                                                                                     |
| ----------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Every observation | The ordinary reference policy; the filter advances on each actual observation.                                                                                                                                                                              |
| Movement-only     | A reference-derived alternative that advances only on actual movement. It requires an explicit movement-occurrence input supplied by composition; the mechanism must neither infer it from physical positions nor interpret a missing action as stationary. |

Exactly one policy is selected. Learned logits, filter coefficients and encoder weights are parameters, not static configuration.

## Structural–sensory conjunction

Declare positive integer phase dimensions $1\le d_{phase}^f\le d_g^f$; the initial structural-selection profile takes the first $d_{phase}^f$ structural coordinates. Repeat each selected structural coordinate $d_c$ times and tile the sensory vector $d_{phase}^f$ times; these aligned maps $R_f,T_f$ and $d_p^f=d_{phase}^fd_c$ are uniquely derived, not independently configurable matrices. The ordinary reference derives $d_g^f=3d_{phase}^f$; the general mechanism requires declared compatible dimensions, not a universal factor of three. Other selection laws are not admitted merely by matching shapes. The conjunction implements an outer-product conjunction without making phase coordinates externally supplied physical positions, and it has no acquired-memory write.

## State and differentiation

The per-stream filter history persists within an environment and is cleared on new-environment initialization. Differentiation follows the selected encoder and filter realization; the conjunction itself introduces no acquired-memory write or discrete gate.

## Configuration contract

Encoder selection, vocabulary, $d_c$, $d_h$, per-stream $\rho$ initialization, sensory-scale logit initialization, phase dimensions and update policy are required settings; derived dimensions are not independently adjustable. Missing or invalid values, insufficient two-hot capacity, duplicate codes, invalid phase bounds, mismatched stream counts, nonfinite scales and a movement-occurrence setting supplied while the every-observation policy is active are rejected before dependent execution. Composition also supplies the interpreted category domain, compatible dimensions and branch-specific invocations. No template, D3 schema or concrete array layout is selected here.

## Verification

Required checks: rejection of insufficient two-hot capacity, duplicate codes, invalid phase bounds, mismatched stream counts and nonfinite scales; derived repeat/tile alignment; reference versus architectural-control scale ordering; initial-observation assimilation; the retained-history/smoothing complement; zero-norm behavior; and movement-only filtering with an explicit occurrence input. Numerical conformance, exact codebook ordering, gradient equivalence and near-zero normalization remain detailed-design and verification obligations; the mathematical zero-norm convention is distinct from numerical L2-normalization floors ([engineering verification](../../foundations/verification.md)).

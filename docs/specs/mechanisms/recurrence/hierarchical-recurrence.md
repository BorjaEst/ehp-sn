# Coupled hierarchical recurrence

**Specification ID:** `mechanisms.recurrence.hierarchical-recurrence`  
**Depth:** D2 logical and scientific definition.

MC-10 owns coupled high/low recurrent computation: a finite schedule of low-level updates followed by a high-level update, over two working carries. It is a computational mechanism, not a generic Transformer framework; the consuming model supplies initialization, control and gradient policy ([HRM architecture](../../models/hrm-act/architecture.md)).

## Scientific formulation

Let $H$ be the high-level carry and $L$ the low-level carry over a common sequence of length $s$. A segment $c$ begins from $L_{c,0}=L_{c-1,T}$ and performs $N$ cycles of $T$ low updates each, followed by one high update per cycle:

$$
L_{c,j}=\mathcal F_L(L_{c,j-1}+H_{c-1}+\tilde x),\quad j=1,\ldots,T;\qquad
H_c=\mathcal F_H(H_{c-1}+L_{c,T}),
$$

and the predicted native state is $z_j=f_O(H_N)_j$. The high update uses the current cycle's low state; the low state is not zeroed between cycles, so the updated high state changes the low computation's context. Both carries are working computation, not an environmental memory bank.

## Information inputs and outputs

Inputs are the embedded problem $\tilde x$ with its positional encoding, compatible high and low carries of identical representation dimension and sequence interpretation, and the learned block parameters. Outputs are the updated carries and the decoded native state. A batch realization preserves the per-problem sequence and position constraints. Different high and low representation dimensions are unsupported: inserting projections would change the established recurrence.

## Hierarchical state representation

High and low carries share hidden dimension $d$, sequence extent, positions, head count, positional profile, expansion and normalization epsilon, but have independently configurable block counts. Each carry is a full-sequence tensor rather than a single pooled vector. Initialization is supplied by the consuming model as persistent buffers; the mechanism neither draws nor learns it.

## Hierarchical recurrence schedule

The schedule is fixed: $T$ low updates per cycle, then one high update, for $N$ cycles. $N$ and $T$ are positive integers and both are required. An internal cycle index is distinct from the model's segment index and from any environmental action clock.

## Recurrent transformation architecture

Each $\mathcal F$ is a stack of noncausal attention and SwiGLU blocks with post-residual RMS normalization. For block input $u$,

$$
u'=\operatorname{RMS}(u+\operatorname{Attn}(u)),\qquad
u''=\operatorname{RMS}(u'+W_d[\operatorname{SiLU}(W_gu')\odot W_uu']),
$$

with $\operatorname{RMS}(v)=v/\sqrt{\operatorname{mean}(v^2)+\epsilon}$ carrying no learned affine parameters, and $\operatorname{SiLU}(z)=z\sigma(z)$.

**Fixed attention formulation.** Standard full-sequence bidirectional multihead self-attention with equal query and key/value head counts, derived $d_h=d/h$ and scaling $1/\sqrt{d_h}$ in $\operatorname{softmax}(QK^{\mathsf T}/\sqrt{d_h})V$, followed by concatenation and a learned output projection. Attention dropout and all attention projection biases are disabled; no additional query or key normalization applies. Grouped-query, multi-query, causal, cross- and sparse attention are outside the initial scope.

**Fixed feedforward policy.** SwiGLU remains $W_d[\operatorname{SiLU}(W_gx)\odot W_ux]$ with no projection biases and derived intermediate width

$$
m=256\left\lceil\frac{\operatorname{round}(2rd/3)}{256}\right\rceil>0,
$$

using nearest-integer ties-to-even rounding followed by upward alignment to 256. With $d=512$ and $r=4$ the rounded unaligned width is 1365 and $m=1536$. A positive expansion whose rounded width is zero is invalid. Alignment, activation, gate formulation and biases are not independent settings.

**Fixed normalization and residuals.** Both residual additions are mandatory and each is followed by non-affine RMS normalization over the hidden dimension. Pre-normalization, LayerNorm and learned affine normalization are unsupported.

## Positional encoding

The mechanism owns neither vocabulary nor positional embedding tables; the model selects and supplies a consistent positional profile.

- **Rotary positional encoding.** Requires even positive $d_h$. For $i=0,\ldots,d_h/2-1$, $\omega_i=\theta^{-2i/d_h}$ and $\phi_{p,i}=p\omega_i$; positions are one-dimensional nonnegative sequence indices including any prefix, not physical coordinates. The reference-compatible split-half pairing rotates coordinates $(i,i+d_h/2)$ as $(a\cos\phi-b\sin\phi,\ a\sin\phi+b\cos\phi)$. Rotations apply to queries and keys, never values.
- **Learned absolute positional encoding.** Attention rotations are disabled and the model supplies a trainable $s\times d$ positional table added to the embedded input.

Two-dimensional, hexagonal and topology-aware positional formulations are outside the initial scope. Combining learned absolute positions with rotary attention is unsupported initially.

## Parameter independence and sharing

High and low levels have independent learned parameters and separate recurrent carries. The same high-module parameters are reused across high-level cycles, and the same low-module parameters across low-level iterations; increasing recurrence depth creates no new independently parameterized blocks. Code reuse between high and low transforms does not tie their weights.

## State and differentiation

The mechanism is computationally differentiable; the consuming model restricts the gradient path. HRM composition records gradients only through the final low/high pair and downstream heads and detaches carried state between segments ([HRM learning](../../models/hrm-act/learning.md)). The mechanism does not change control or introduce a memory bank, and it neither initializes nor resets carries.

## Configuration contract

| Setting                                         | Admissible domain and presence                                                                           |
| ----------------------------------------------- | -------------------------------------------------------------------------------------------------------- |
| Hidden dimension $d$                            | Positive integer; required                                                                               |
| High-level cycles $N$, low-level cycles $T$     | Positive integers; both required                                                                         |
| High-level blocks $B_H$, low-level blocks $B_L$ | Positive integers; both required, independently configurable                                             |
| Attention heads $h$                             | Positive integer dividing $d$; required                                                                  |
| Feedforward expansion $r$                       | Positive finite real yielding positive derived width $m$; required                                       |
| Positional encoding                             | Explicit selection of rotary or learned absolute; required                                               |
| RoPE frequency base $\theta$                    | Positive finite real; required only for rotary and forbidden as an inactive setting for learned absolute |
| RMS epsilon $\epsilon$                          | Positive finite real; required                                                                           |

Counts and dimensions are dimensionless integers; expansion, frequency base and epsilon are dimensionless numerical controls. Sequence extent $s=\ell+\ell_{prefix}$ is supplied by model composition and includes the complete prefix. Require compatible $H,L,\tilde x\in\mathbb R^{s\times d}$ with the same sequence interpretation and positions. Missing, unknown, inactive, invalid or incompatible settings are rejected with the violated condition, not silently coerced. No implicit mechanism-level defaults apply; the model supplies a reference or experimental profile.

## Verification

Discriminating checks: accept $d=512,h=8$ with rotary encoding; reject $d=512,h=7$; reject $d=63,h=7$ with rotary encoding but admit it logically with learned absolute encoding; accept unequal positive depths such as $B_H=6,B_L=2$; reject zero, negative or fractional counts, incompatible carry dimensions or positions, nonfinite or nonpositive numerical controls, nonpositive derived width, a supplied RoPE base for learned encoding, and unsupported attention, feedforward or normalization alternatives; check rounding ties and alignment boundaries, the reference $m=1536$, complete prefix coverage, independent high/low parameters and recurrence parameter reuse. A changed reference architecture is a modified investigation. These are documentation-level cases; logical admissibility does not establish hardware feasibility or accelerated-kernel support, and numerical and gradient conformance remain verification obligations ([engineering verification](../../foundations/verification.md)).

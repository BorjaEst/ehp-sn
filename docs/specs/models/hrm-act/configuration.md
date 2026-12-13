# Configuration

**Specification ID:** `models.hrm-act.configuration`  
**Depth:** D2 logical and scientific definition.

HRM-ACT configuration selects a reference or bounded configurable profile and supplies the settings that the [hierarchical recurrence](../../mechanisms/recurrence/hierarchical-recurrence.md) and [halt/continue control](../../mechanisms/control/bounded-halting.md) mechanisms require. No implicit mechanism defaults apply.

## Reference-profile selection

A profile is explicitly selected as either the reference composition or a bounded configurable composition with compatible required MC-10 and MC-11 settings. The reference composition resolves $d=512$, $N=T=2$, $B_H=B_L=4$, $h=8$, expansion $r=4$, rotary base 10,000, RMS epsilon $10^{-5}$, a 512-dimensional prefix, $M_{\max}=16$, exploration 0.1 and Stablemax. A changed architecture is recorded as a modified investigation, not as unchanged reference reproduction. The composed-model configuration (MCFG-03) remains pending acceptance; this document does not close it.

## Input representation parameters

| Setting               | Domain and presence                                                                                                                 |
| --------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| Vocabulary size $V$   | Derived from the identified nonempty finite categorical domain supplied by composition; not independently configurable              |
| Problem length $\ell$ | Required positive integer supplied by composition                                                                                   |
| Puzzle prefix         | Explicit shared single-token prefix with $d_p=d$, or a qualified prefix-free model with $d_p=0$; the reference uses a shared prefix |
| Puzzle identifiers    | One permitted blank identity, 0, with the shared prefix; cardinality derives from that domain; no individual-maze conditioning      |
| Positional profile    | Explicit rotary or learned absolute selection with its required parameters; consistent with MC-10                                   |
| Sequence positions    | Complete coverage of the internal extent $s=\ell+\ell_{prefix}$ including the prefix                                                |

The prefix length $\lceil d_p/d\rceil$ and internal extent are derived, not independently adjustable. For the reference composition the prefix length is 1 and the internal extent 901; batch size is execution-supplied. The source admits other nonnegative puzzle dimensions, but the EHP boundary excludes arbitrary multi-token prefixes and puzzle-specific conditioning.

**MCFG-03 decision families (Proposed; acceptance pending).** The following inventory records the composed-model decisions without closing them:

| Decision                                                  | Recorded content                                                                                                                                                                                                                                                    |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| a — Model, core and control profiles                      | Explicit reference or bounded configurable selection with compatible MC-10 and MC-11 settings; no implicit mechanism defaults.                                                                                                                                      |
| b/d — Reference and derived composition                   | Reference core values, shared prefix, $M_{\max}$, exploration and Stablemax; the MazeHard binding supplies 900 tokens, vocabulary 6 and the blank identifier. Derived head width, intermediate width, prefix length and internal extent are computed, not selected. |
| c — Vocabulary, problem length, prefix and identifiers    | Identified nonempty finite categorical domain and positive problem length; shared single-token prefix or qualified prefix-free model; one blank identifier with no individual-maze conditioning.                                                                    |
| e — Initialization and heads                              | Fixed reference-compatible initialization laws and head structures; no additional architectural alternatives.                                                                                                                                                       |
| f/g — Supervised objective, gradient policy and precision | Stablemax or softmax selection with fixed half-weighted control losses; final low/high pair gradients and detached carry; explicit precision and execution conditions distinguished from the BF16 reference pathway.                                                |

Author disposition and consolidated compatibility assessment remain pending.

## Hierarchical architecture parameters

| Setting                   | Reference value                    | Derived quantity                            |
| ------------------------- | ---------------------------------- | ------------------------------------------- |
| Hidden dimension $d$      | 512                                | Attention head width $d_h=d/h=64$           |
| High/low cycles $N,T$     | 2, 2                               | Segment extent                              |
| High/low blocks $B_H,B_L$ | 4, 4                               | Independently configurable depth            |
| Attention heads $h$       | 8                                  | Must divide $d$; rotary requires even $d_h$ |
| Feedforward expansion $r$ | 4                                  | SwiGLU width $m=1536$                       |
| Positional encoding       | Rotary, $\theta=10000$             | —                                           |
| RMS epsilon               | $10^{-5}$                          | —                                           |
| Categorical head          | Untied bias-free $V\times d$ map   | 3,072 scalars in the reference composition  |
| Control head              | Affine $2\times d$ with two biases | 1,026 scalars in the reference composition  |

Unequal positive high/low depths are admissible only as a modified investigation. Nondivisible head counts and odd rotary head widths are rejected. Learned high/low initialization is not admissible; the initialization vectors are persistent buffers.

## Recurrence parameters

The recurrence schedule is fixed by $N$ and $T$; the same high-module parameters are reused across high cycles and the same low-module parameters across low iterations. Neither high nor low depth creates new parameterized block sets, and code equality between the transforms does not tie their weights. The model supplies initialization buffers and the reset/continuation behaviour; MC-10 changes neither control nor gradient policy.

## Adaptive computation parameters

The maximum segment count $M_{\max}$ is a required positive integer with no mechanism default, and exploration probability $\varepsilon$ is required for exploratory training. The released values 16 and 0.1 are reference-profile selections. Exploration settings are inactive and rejected where the evaluation profile supplies them. Ties continue unless the maximum forces termination; reference evaluation bypasses learned early halting entirely.

## Learning parameters

The supervised objective selection (Stablemax in the reference; softmax as a disclosed alternative) and the model's fixed half-weighted halt/continue losses are part of the profile. Adam-atan2 and sparse SignSGD settings — base rates, moment coefficients, decoupled weight decay, warmup steps — are required when no reference preset is selected; the released preset resolves them to $10^{-4}$, $(0.9,0.95)$, decay 1 and 2000 warmup steps with a constant post-warmup rate. The final-pair gradient policy and detached carry are fixed, not configurable.

## Configuration compatibility

The effective precision and casting condition is explicitly resolved and recorded. The EHP selected execution baseline is FP32; the released configuration defaults to BF16 forward computation with higher-precision internals, so reference-precision execution requires procedure-specific qualification, and indiscriminate whole-model BF16 conversion is not a fidelity implementation.

Rejected before dependent execution, with the violated condition identified: individual-maze identifiers alongside the shared prefix; prefix-free sparse-embedding optimization or a prefix-free model claiming unchanged reference training; learned high/low initialization; biased categorical heads; hidden head layers or alternative pooling claimed as unchanged reference; softmax or full backpropagation through time claimed as unchanged reference; incompatible prefix or checkpoint restoration; missing, unknown, inactive or incompatible settings. Numerical precision, kernel support, initialization correspondence and checkpoint conformance remain detailed-design obligations ([engineering verification](../../foundations/verification.md)).

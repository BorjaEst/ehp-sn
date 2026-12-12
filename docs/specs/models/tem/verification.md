# Verification

**Specification ID:** `models.tem.verification`  
**Depth:** D2 logical and scientific definition.

This document establishes TEM's verification intentions and the evidence classes they require. It specifies checks, not results: no TEM reference implementation has been executed for this assessment, and no numerical, gradient or reproduction claim is asserted here. Evidence classes are kept distinct — documentation inspection, analysis (including algebraic counterexamples), and execution of a reference or EHP implementation are not interchangeable. The general verification strategy belongs to [engineering verification](../../foundations/verification.md); the computation being verified is defined in [TEM scientific formulation](formulation.md) and [TEM learning](learning.md).

## Scientific formulation fidelity

Claims are separated into categories that must not substitute for one another:

| Claim category                         | Evidence and boundary                                                                                                                                    |
| -------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Formulation fidelity                   | Implements the identified defining equations, state/update rules and assumptions; checked by scoped mathematical/numerical comparison.                   |
| Reference computational correspondence | Demonstrated behavior agreement with an identified implementation for stated inputs, states and tolerances; not an original-software port requirement.   |
| Reproduction of scientific findings    | Independent experiment supports the specified source phenomenon under justified comparable or adapted conditions and controls.                           |
| Quantitative benchmark reproduction    | Comparable dataset, metric, selection and execution conditions support comparison to a recorded numerical reference, with uncertainty and discrepancies. |
| Scientific adaptation                  | Justified change in realization or conditions; preserved mechanisms and effects on comparability disclosed.                                              |
| Scientific extension                   | New mechanism, objective, capability or consequential scientific modification, evaluated as its own hypothesis.                                          |

Formulation fidelity requires that the three sensory paths, hierarchical retrieval, precision fusion, associative update and prediction ordering be preserved as identified. Reference computational correspondence additionally requires agreement with inspected TF1/TF2 behavior under stated conditions. Reproducing a finding does not establish computational equivalence, and preserving computation does not establish empirical reproduction.

## Computational correspondence

**Detail-design assessment cases (required checks, not executed results):** Reject insufficient two-hot capacity, duplicate category codes, invalid phase bounds, mismatched stream counts, nonfinite scales and an action-mixing dimension supplied for direct transitions. Distinguish changed action meanings or learned encoders from shape-compatible memory reuse. Check reference versus architectural-control scale ordering, detached diagnostic inputs with trainable uncertainty weights, derived repeat/tile alignment and initial-observation assimilation.

**Acceptance items:** Independently assess causal predictive-pathness (the pre-observation path alone supplies the next-observation prediction); normalized precision fusion; five-stream influence and stopping; oriented outer-product equivalence including the transpose convention; no memory write before prediction; through-memory gradients inside a window and detached carry across windows; visited-state loss masking; and separate environment, memory and parameter resets. Shared decoding must not leak the current target into prediction.

These are specification-level obligations. Numerical tolerances, concrete parameter layouts, executable equation/gradient comparisons and factorization equivalence remain detailed-design work.

## Temporal correspondence

Checks must establish that the arrival index maps $x_t$ to $O_t$ and the arrival action to $A_{t-1}$, and that the structural prediction for $O_{t+1}$ is formed and submitted before $O_{t+1}$ is exposed. Attractor iteration is internal computation at fixed environmental time and must not be conflated with environmental progression.

Three progressions are distinguished: the source window index (which advances for every processed window, including non-training windows), the optimizer update index (which advances only on committed applications), and the environmental arrival index. Re-indexing a source schedule by committed updates, or treating a truncation boundary as an environmental reset, is a detectable temporal error. Initial-observation handling must be checked against the disclosed EHP adaptation: $O_0$ is assimilated before $A_0$, and no initial transition destination is scored.

## Memory lifecycle verification

Inspection or analysis must distinguish preserved parameters with changed environmental memory from a parameter reset, reject a shape-compatible but semantically incompatible exchange, and test restored memory against its declared original conditions. Retrieval must be read-only on source memory. Consolidation must be checked against the declared clipping placement: for a scalar entry initially 0.8, retention 1, contributions +0.6 then −0.4 and bounds $[-1,1]$, stepwise clipping yields 0.6 whereas boundary clipping yields 1.0, so clipping placement is a formulation difference and not a realization detail.

The six coefficient boundaries (preserve, erase, passive forgetting, acquisition without forgetting, acquisition with forgetting, replace) are checked, including finite $\eta>1$, negative or nonfinite coefficients, zero or fractional dimensions and ramp/window lengths, malformed masks, bounds excluding zero, and ramp origin/saturation. A preservation phase that only zeroes $\eta$ must be rejected, because forgetting remains a write; preservation with pending factors and boundary clipping is checked as a content-changing operation.

## Learning verification

Checks cover term activation independent of coefficient values; the three-path sensory reduction; the $\|p_t-\hat p_t\|^2$, $\|g_t-g_t^{PI}\|^2$ and optional $\|p_t-p_t^x\|^2$ terms with the structural L2, conjunctive L1 and optional half-squared-weight penalties; the visited-lane reduction with its $10^{-8}$ denominator and the absence of a fabricated label for unvisited positions; and the window objective division by 25.

Optimizer checks establish the TF1 reference convention explicitly: TensorFlow-style Adam with $\beta_1=0.9$, API-default $\beta_2$, epsilon applied to the uncorrected second-moment denominator and bias-corrected effective rate. This is not the ordinary bias-corrected expression $m\leftarrow\beta_1m+(1-\beta_1)\nabla L$, $v\leftarrow\beta_2v+(1-\beta_2)(\nabla L)^2$, $\theta\leftarrow\theta-\ell_u\hat m/(\sqrt{\hat v}+\epsilon)$, and substitution without disclosed adaptation is a detectable change. Per-variable gradient-norm clipping at 2, the source rate schedule over the source window index, and one optimizer application per complete window batch are checked as declared.

Associative-learning checks separate acquisition from optimization: a memory write occurs without an optimizer step, and an optimizer step does not by itself authorize a memory write. Ramp counters, origins and saturation are checked against the model's declared counter, which is not the environmental movement counter.

## Reference-profile qualification

The paper/TF1 member and the separately identified TF2 member retain distinct objectives and run conditions. Qualification must keep explicit the prior log-scale offset none/−2, correction midpoint 400/0, action-mixing hidden bias present/absent, generative uncertainty separately parameterized/unit, and truncation windows 25/75. Matching numerical values do not erase counter, window or execution differences.

The following remain unestablished and bound the qualification: exact TensorFlow initialization equivalence; exact codebook ordering; floating-point stability of the exponential and normalized fusion; gradient equivalence; the mathematical zero-norm convention versus TensorFlow's numerical L2-normalization floor; and executable conformance of any factorization. The original complete dependency lock and publication-run provenance remain unavailable, which limits reproduction claims rather than licensing assumed settings.

Variable stream counts, arbitrary compatible Boolean connectivity, positive network widths and non-reference scale ordering are proposed EHP generalizations, not author-investigated configurations. Probabilistic _Cell_ TEM and object-vector-cell variants are outside the initial operational qualification. Profile names and logical settings select no TOML schema or complete model preset. No passing result, trained model or numerical agreement is claimed here.

# Adam-atan2

**Specification ID:** `learning.optimization.adam-atan2`  
**Depth:** D2 logical and scientific definition.

Adam-atan2 is the HRM reference network optimizer. It is the authors' implementation at the inspected revision, not the similarly named third-party package, and it is not ordinary Adam.

## Scientific formulation

For gradient $g_u$, first and second moment coefficients $\beta_1,\beta_2$ and rate $\ell_u$,

$$
m_u=\beta_1m_{u-1}+(1-\beta_1)g_u,\qquad v_u=\beta_2v_{u-1}+(1-\beta_2)g_u^2,
$$

and with decoupled decay coefficient $w$, the inspected author implementation applies

$$
\theta_u=(1-\ell_uw)\theta_{u-1}-\frac{\ell_u}{1-\beta_1^u}\operatorname{atan2}\!\left(m_u,\sqrt{v_u}/\sqrt{1-\beta_2^u}\right).
$$

## Moment estimation

Moments are exponential moving averages initialized to zero, as in ordinary Adam. The reference configuration uses $\beta_1=0.9$ and $\beta_2=0.95$; these are inspected reproduction conditions, not general defaults.

## Parameter update law

The bias correction for the first moment lies outside the arctangent, and the second moment is bias-corrected inside the square root. Substituting another Adam-atan2 formula need not be equivalent, and the optimizer has no ordinary Adam epsilon. The update uses the declared rate at committed updates with the reference warmup described below.

## Reference decay semantics

The decay enters as the multiplicative factor $(1-\ell_uw)$ on the previous parameter value, so decay scales with the current rate rather than being added to the gradient. The released MazeHard configuration uses weight decay 1; this is a reference condition, not a general default.

## Optimizer state

State comprises $m$, $v$, the update counter and the warmup/rate progress. The counter advances once per committed training batch and is shared with the sparse embedding optimizer's schedule; resumption restores the counter rather than repeating warmup.

## Configuration contract

| Setting              | Domain and presence                                                                                                  |
| -------------------- | -------------------------------------------------------------------------------------------------------------------- |
| Learning rate        | Positive finite; required unless a selected preset resolves it                                                       |
| $\beta_1$, $\beta_2$ | Dimensionless in $[0,1)$; required unless a preset resolves them                                                     |
| Decay $w$            | Finite nonnegative; required unless a preset resolves it                                                             |
| Warmup $W$           | Nonnegative integer committed optimization steps; $0$ disables warmup                                                |
| Clipping             | None in the reference profile; any addition requires a separately identified qualified variant                       |
| Rate schedule        | Constant after warmup in the selected reference profile; at update index $u<W$ the rate is the base rate times $u/W$ |

No ordinary Adam epsilon exists for this optimizer. Substituting an ordinary Adam implementation, another Adam-atan2 formula or an unverified similarly named dependency is not a configuration alternative.

## Verification and reference fidelity

Reference-fidelity checks shall verify the moment recurrences, bias-correction placement outside the arctangent for the first moment, absence of an epsilon, the multiplicative decay factor, warmup counter origin and restoration, and the shared counter with the embedding optimizer. Dependency versions and numerical kernels remain recorded conditions of any actual run; this document claims neither executed conformance nor numerical equivalence to the original training run.

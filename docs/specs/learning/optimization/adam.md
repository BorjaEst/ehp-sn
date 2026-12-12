# Adam

**Specification ID:** `learning.optimization.adam`  
**Depth:** D2 logical and scientific definition.

Adam is the selected ordinary optimizer of the initial EHP operational profiles. Its moments, bias correction, epsilon placement and decay semantics are part of the formula; they are not interchangeable with a similarly named variant.

## Scientific formulation

With gradient $g_u$ at committed update $u$, first-moment coefficient $\beta_1$, second-moment coefficient $\beta_2$, rate $\ell_u$ and epsilon $\epsilon>0$,

$$
m_u=\beta_1m_{u-1}+(1-\beta_1)g_u,\qquad v_u=\beta_2v_{u-1}+(1-\beta_2)g_u^2,
$$

followed by the bias-corrected update $\theta_u=\theta_{u-1}-\ell_u\,\hat m_u/(\sqrt{\hat v_u}+\epsilon)$ with $\hat m_u=m_u/(1-\beta_1^u)$ and $\hat v_u=v_u/(1-\beta_2^u)$.

## Moment estimation

Moments are exponential moving averages of the gradient and squared gradient with initial value zero at the first update. They are optimizer state, retained across updates and restored on faithful continuation. The coefficients are dimensionless in $[0,1)$.

## Bias correction

The initial zero initialization biases early moments toward zero; the bias-corrected estimates divide by $1-\beta^u$. The placement of epsilon relative to the bias correction is part of the formula. The documented TensorFlow 1.15 Adam contract applies epsilon to the uncorrected second-moment denominator with a bias-corrected effective rate; that convention is a separately identified reference member, not the ordinary EHP placement above, and a native optimizer may substitute only if it preserves the selected law or the substitution is disclosed as an adaptation.

## Parameter update law

The rate is positive and finite and has parameter-update units. The selected EHP profile uses a constant rate at committed updates; an omitted rate is invalid, and an omitted schedule means constant only where the profile permits it. Optimizer progression advances only on committed updates.

## Weight decay

Coupled weight decay is part of the gradient term with coefficient $w\ge0$; decoupled decay is a distinct formula and AdamW is a separate unselected optimizer. The EHP profile default resolves an omitted decay to zero. Objective-level parameter penalties are separate from optimizer decay and are not silently substituted for it.

## Optimizer state

State comprises $m$, $v$ and the update counter $u$, plus the declared rate-schedule progress. It is restored with the continuation condition and is never reset by a new environment; a new curriculum stage resets it only where the declared protocol says so.

## Configuration contract

| Setting              | Domain and presence                                                                        |
| -------------------- | ------------------------------------------------------------------------------------------ |
| Learning rate        | Positive finite; required, no numerical default                                            |
| $\beta_1$, $\beta_2$ | Dimensionless in $[0,1)$; omission resolves to $0.9$ and $0.999$ where the profile permits |
| Epsilon              | Positive finite; omission resolves to $10^{-8}$ where the profile permits                  |
| Decay                | Finite nonnegative; coupled; omission resolves to zero                                     |
| Schedule             | Constant, or an identified reference schedule                                              |
| Clipping             | Disabled, or a positive finite threshold under the declared policy                         |

Missing required rates, unknown or inactive fields and unsupported combinations prevent dependent execution. The reference-compatible member states its TensorFlow API convention explicitly; a PyTorch optimizer may substitute only under a preserved-law or disclosed-adaptation condition.

## Verification

Checks shall verify the moment recurrences, bias correction, epsilon placement, decay treatment, counter advancement only on commits and state restoration. Numerical equivalence to a named reference implementation is not claimed without recorded evidence.

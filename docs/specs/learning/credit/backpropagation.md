# Backpropagation

**Specification ID:** `learning.credit.backpropagation`  
**Depth:** D2 logical and scientific definition.

Backpropagation attributes objective gradients through a differentiable computation graph. It is the conventional credit-assignment method of the initial neural models; the selected procedures define where gradients flow and where they are deliberately restricted.

## Scientific formulation

For a differentiable graph computing an objective $L$ from parameters $\theta$, backpropagation computes the gradient of $L$ with respect to each intermediate value and parameter by applying the chain rule in reverse topological order. The computation does not define the objective, the authorized parameter set or the update rule; those remain model- and procedure-owned.

## Computational graph differentiation

A value participates in differentiation only where the graph records its dependence. Constants, detached values and values produced by discrete decisions do not contribute a derivative path. A discrete admission decision is therefore a fixed gate for the backward pass, whereas values read from a retained memory may remain differentiable even though the stored values themselves are not updated.

## Gradient propagation

Gradients propagate from the objective to the parameters authorized to change. Reduction and scaling precede the optimizer commit and follow the declared aggregation contract; gradient clipping, if enabled, applies after gradient computation and reduction and before the commit. Missing gradients do not contribute a component, but every required gradient path must be present; a nonfinite gradient or norm is an explicit numerical failure, not a successful update.

## Recurrent differentiation

Recurrent computation may be differentiated through the full unrolled history or through a restricted path. Truncated backpropagation through time carries actual forward state but detaches gradient history at window boundaries; the HRM reference restricts differentiation to the final low and high update of each segment and detaches carried state between segments. Suppressing gradients does not skip forward computation, and the retained forward values remain scientifically meaningful.

## Gradient restrictions

| Restriction             | Meaning                                                                                                                              |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Gradient detachment     | Forward values are preserved; the backward path through the detached history ends at the boundary.                                   |
| Stop-gradient operation | A declared input is treated as a constant for differentiation, for example a detached diagnostic supplied to an uncertainty network. |
| Fixed gate              | A discrete decision contributes no derivative and is not replaced by a surrogate unless an explicit modification supplies one.       |

A restriction is part of the model's scientific definition when it shapes what the model can learn, not an optimization convenience to be removed silently.

## Shared-parameter attribution

A parameter used in several computations receives the sum of its incoming gradient contributions, accounted once. Tied weights, shared projections and parameters that interpret retained memory therefore require an explicit sharing declaration; a trainable label on a shared tensor cannot override a stricter frozen dependency elsewhere.

## Native implementation

Conventional backpropagation uses native automatic differentiation facilities of the common computational foundation. Manual gradient assignment and custom differentiable operations are admissible where their semantics fit and are declared; no EHP-specific differentiation engine is required.

## Verification

Verification shall trace the declared differentiable path, confirm deliberate detachments and fixed gates, confirm that gradients do not flow into forbidden parameters or retained values, and confirm that required paths are present. Comparisons of gradient values and numerical stability are detailed-design obligations.

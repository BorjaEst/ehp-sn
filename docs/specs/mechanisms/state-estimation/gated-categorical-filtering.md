# Gated categorical-state filtering

**Specification ID:** `mechanisms.state-estimation.gated-categorical-filtering`  
**Depth:** D2 logical and scientific definition.

MC-13 is an optional mechanism: a convex gated normalized update of a categorical state under a transition matrix and categorical evidence. It is retained for separately selected structured-reasoning investigations only and has no required consumer in the initial RCMM model; the identifier is not reused for another mechanism.

## Scientific formulation

$$
c'=(1-\gamma)c+\gamma\operatorname{normalize}\left((T^{\mathsf T}c)\odot\rho\right).
$$

## Information inputs and outputs

Runtime inputs are a categorical state $c\in\Delta^{d_z-1}$, a finite nonnegative row-stochastic transition matrix $T\in\mathbb R^{d_z\times d_z}$, finite nonnegative evidence $\rho\in\mathbb R^{d_z}$ and a finite advancement gate $\gamma\in[0,1]$. Outputs are the updated categorical state and no persistent state of its own.

Transition- and gate-producing learned networks remain model-owned and are not part of this generic operation.

## Gated normalized update

The update treats transition and evidence as a candidate distribution and interpolates between the previous state and that candidate under the gate. The normalized candidate is required before interpolation; the operation is not a renormalization of an arbitrary vector.

## Scientific constraints

Require $Z=\mathbf 1^{\mathsf T}\left[(T^{\mathsf T}c)\odot\rho\right]>0$ before evaluating the normalized candidate. All preconditions apply even at $\gamma=0$: zero normalizers, invalid transition matrices, nonfinite values and incompatible dimensions or domains reject the operation rather than invoke a fallback or skip validation. For valid inputs, $\gamma=0$ preserves $c$, $\gamma=1$ returns the normalized candidate, and intermediate gates preserve the simplex by convexity. Supply or derive a positive integer categorical size $d_z$, and require compatible categorical interpretation across all inputs.

## State and differentiability

The categorical state is a retained working state of the consuming model; the mechanism owns no acquired-memory write. The operation is differentiable in valid inputs and in the gate; a learned gate network's parameters belong to the model. This mechanism is not part of the initial RCMM composition, and it does not replace the model's selected GRU recurrence or its learned semantic reasoning.

## Configuration contract

No independent hyperparameters, trainable parameters or dedicated preset are required. Dimension $d_z$ is supplied or uniquely derived; it is not independently configurable where composition determines it. Missing or invalid dimensions, non-stochastic transitions, negative or nonfinite evidence and out-of-range gates are rejected. Numerical tolerances and stabilization remain detailed-design obligations.

## Verification

Acceptance checks the $\gamma=0$ and $\gamma=1$ endpoints, simplex preservation for intermediate gates and all rejection cases. Numerical tolerances, stabilization and executable conformance remain detailed-design and verification obligations ([engineering verification](../../foundations/verification.md)).

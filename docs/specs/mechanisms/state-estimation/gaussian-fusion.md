# Normalized Gaussian fusion

**Specification ID:** `mechanisms.state-estimation.gaussian-fusion`  
**Depth:** D2 logical and scientific definition.

MC-05 fuses two same-coordinate Gaussian estimates with diagonal uncertainty into one normalized product distribution. It has no parameters, no persistent state and no configuration of its own.

## Scientific formulation

The normalized Gaussian product is

$$
(\sigma_t^q)^{-2}=(\sigma_t^{PI})^{-2}+(\sigma_t^x)^{-2},\qquad
\mu_t^q=(\sigma_t^q)^2\odot\left[\mu_t^{PI}\odot(\sigma_t^{PI})^{-2}+\mu_t^x\odot(\sigma_t^x)^{-2}\right].
$$

An unnormalized average is not a substitute and changes the deterministic inference mean even though no latent sampling occurs.

## Information inputs and outputs

Inputs are two finite mean vectors in the same nonempty interpreted coordinate domain and two compatible finite, strictly positive standard-deviation vectors. The output is the fused mean and uncertainty in that domain. All inputs are unchanged by the operation.

## Gaussian product computation

Equal input uncertainties yield the arithmetic mean. Lower uncertainty receives greater precision weight. Fused uncertainty is strictly lower than either input uncertainty coordinatewise. These properties are guarantees of the law, not empirical claims.

## Representation compatibility

Both inputs must share coordinate interpretation and dimension; matching array shapes alone do not establish that two distributions estimate the same quantity. Incompatible representations prevent the operation. A consumer that fuses path-integrated and sensory-inferred distributions must establish that both are expressed in the same structural coordinate domain.

## Differentiability

The operation is stateless apart from explicit inputs and differentiable on its valid domain. Producer uncertainties may be treated as detached diagnostics by their own owners; that stop-gradient rule belongs to the producing model, not to fusion. Where a producer derives uncertainty from retrieved-code magnitude and sensory reconstruction error, those diagnostics are supplied as stop-gradient inputs under the model's formulation.

## Configuration contract

Representation dimensions are derived from the inputs and are not independently configurable. There are no trainable parameters, persistent state, independent hyperparameters or required dedicated preset. Positive finite scales, compatible representations and the same coordinate domain are preconditions; nonfinite values and nonpositive scales prevent the operation rather than invoking a fallback. The operation returns new mean and uncertainty values and leaves inputs unchanged. Numerical stabilization and precision tolerances remain detailed-design obligations, without changing the selected law.

## Verification

Checks: equal-uncertainty arithmetic mean; precision-weighted asymmetry; coordinatewise uncertainty reduction; rejection of incompatible representations, nonfinite values and nonpositive scales; and unchanged inputs. Executed numerical conformance remains a verification obligation ([engineering verification](../../foundations/verification.md)).

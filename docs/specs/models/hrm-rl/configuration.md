# Configuration

**Specification ID:** `models.hrm-rl.configuration`  
**Depth:** D2 logical and scientific definition.

HRM-RL configuration is **not closed**. The selected scientific direction does not supply an operational controller formulation, so no controller, horizon, reward, learning or compatibility contract is selected here. Withholding these values is a scientific gap, not an implementation choice; a configuration can be declared only after MCFG-04 is resolved.

## Reasoning-core parameters

Reused reasoning-core settings are those accepted for the compatible HRM-ACT core ([hierarchical architecture](../hrm-act/configuration.md#hierarchical-architecture-parameters)): hidden dimension, high and low cycles, block depths, head count, expansion, positional profile and RMS epsilon, together with the categorical head. The core's initialization buffers, gradient policy and buffer persistence are preserved, not reconfigured. A changed reasoning core is a different comparison condition and is recorded as such.

## Controller parameters

The controller observation mapping, its feature, projection or pooling function, any history, the controller architecture, hidden widths and output parameterization are open. Reuse of the two-output control head where compatible is proposed, not selected. No controller parameter family has an admissible domain or default.

## Computation horizon parameters

An explicit finite segment bound is required by the proposed formulation. Its value, its boundary semantics, the first admissible halt, decision timing and forced-horizon submission remain open; no horizon inherits a default of 16. Because the horizon is not selected, no admissible-domain table is asserted.

## Reward parameters

The task-quality term and the per-segment cost $c$ are proposed; $c$ has no default, including zero. Cost units, the domain of $c$, the terminal reward on invalid or unevaluable outputs and any shaping are open. No numerical reward or cost value is selected.

## Learning parameters

The controller-learning algorithm, estimator, targets, discounting, optimizer, learning rate, batch composition and authorized update scope are open. The controller-only training recommendation (frozen pretrained core, embeddings, buffers and solution head) is a recommendation, not a selected configuration. No hyperparameter value is asserted.

## Configuration compatibility

No configuration contract is closed, so dependent execution is not authorized. A guessed algorithm or the superseded grid-policy estimator cannot substitute for a missing contract. Any later contract must: keep evaluator truth and its derivatives out of observations and held-out decisions; preserve the reasoning core; declare the horizon, cost domain and total reward; declare the update scope and shared-tensor permissions; and record precision, randomness and checkpoint conditions. Compatibility for RCMM transfer requires MCFG-04 resolution and successful computation-control qualification; trained parameters are not imported by implication ([RCMM learning](../rcmm/learning.md#computation-controller-learning)).

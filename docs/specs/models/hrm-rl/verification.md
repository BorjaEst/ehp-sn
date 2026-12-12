# Verification

**Specification ID:** `models.hrm-rl.verification`  
**Depth:** D2 verification obligations.

These obligations constrain the HRM-RL investigation and its qualification. They report no executed result and do not close the open formulation. Engineering verification is governed by [engineering verification](../../foundations/verification.md); reference-comparability boundaries belong to [reproduction comparability](../../experiments/evaluation/reproduction-comparability.md).

## Reasoning-core preservation

The reused reasoning computation, categorical head, parameter initialization, buffer persistence and gradient policy shall be shown to be unchanged from the compatible HRM-ACT core. A changed core, observation-dependent core input or modified gradient policy is reported as a modified investigation, not as reasoning-core preservation.

## Controller observation verification

Inspection shall establish that the observation contains only permitted internal representation: no task truth, semantic graph, evaluator feedback or derivative of the evaluation, and no held-out information. Observation timing and availability are checked against the declared contract once that contract exists.

## Computation-control verification

Decision checks shall cover CONTINUE executing a complete segment, HALT submitting the current solution, no environmental movement, no prediction repair, executed-segment counting, horizon enforcement, tie and randomness conditions, and separation of learned termination from forced horizon exit. Until the formulation is resolved, these checks cannot be instantiated.

## Reward and effort accounting

Total training reward, invalid or unevaluable handling, cost units and effort measurement shall be declared and verified before execution. Executed reasoning segments, measured computation and, where applicable, movement length are reported separately. A scientific $J$ defined only on valid solutions shall not be silently extended to unevaluable outputs.

## Learning verification

The authorized update set, frozen set, shared-tensor permissions, credit path, estimator and optimizer contract shall be verified against the declared learning profile. Test feedback shall be verified absent from training, tuning, stopping and selection; controller sampling, if used, reports its own repetition units and nested uncertainty.

## Comparison validity

The comparison against released maximum-budget HRM-ACT shall use compatible checkpoints, controlled data and exposure, held-out selection rules and independently repeated or paired uncertainty established before execution. A training-time ACT or adaptive comparator is labelled adapted evaluation. Released reference metrics and MazeHard scientific metrics are preserved separately, and evaluability, validity, optimality, conditional quality, termination reasons and effort are reported independently.

## Controller qualification

Qualification specifies the scientific criteria and progression conditions for candidate [MC-14](../../mechanisms/control/reinforcement-control.md); the `adaptive-computation` investigation supplies the evidence ([adaptive computation](../../experiments/adaptive-computation.md#controller-qualification)). Quality–effort tradeoffs and any noninferiority or improvement margins must be prespecified; no guaranteed gain, fixed cost or numerical threshold is selected. Successful qualification is required before reliance on the controller in the integrated RCMM condition. A positive result permits a transfer investigation; it neither proves RCMM performance nor authorizes reuse of trained parameters. D3 realization, held-out evidence and transfer remain unestablished.

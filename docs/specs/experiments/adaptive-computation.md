# Adaptive computation and reasoning effort

**Specification ID:** `experiments.adaptive-computation`  
**Depth:** D2 logical and scientific definition.

This investigation asks whether learned allocation of reasoning effort can preserve or improve solution quality at justified computational cost. Its scientific direction is selected; its operational definition is open.

## Research question

Can reinforcement learning improve the allocation of reasoning effort relative to solution quality? HRM-RL investigates alternative reinforcement learning of internal CONTINUE/HALT decisions, not reward learning of a categorical solution readout, using MazeHard problems and the compatible HRM reasoning core.

## Scientific targets

The investigation targets **learned computation allocation** and a **quality–effort improvement**: a learned controller that preserves or improves solution quality at lower or justified computational cost relative to the maximum-budget reference. Neither a guaranteed gain nor a numerical threshold is selected; empirical acceptance margins must be prespecified.

## Investigation composition

The model is HRM-RL reusing the compatible HRM reasoning computation and categorical head; the task is MazeHard under authorized partitions; no binding is established for HRM-RL, and reuse of the MazeHard–HRM binding for HRM-RL is not established. Learning is LP-05, which targets internal CONTINUE/HALT decisions; the operational contract remains open ([HRM-RL formulation](../models/hrm-rl/formulation.md)). HRM-ACT serves as the reference comparator, not the training target.

## Experimental conditions

- **Reasoning-core compatibility.** The reused core, its initialization buffers and its gradient policy are preserved and shown unchanged.
- **Controller learning conditions.** Observation definition, reward and cost, credit assignment, algorithm, update scope and horizon require selection before execution.
- **Computation horizon.** A finite explicit segment bound is required; its value and boundary semantics are open and no default of 16 is inherited.

## Comparison design

The comparison uses two conditions: released maximum-budget HRM-ACT as the reference, and the learned computation-control condition. A training-time ACT or adaptive comparator is labelled adapted evaluation, not released-code evaluation. The design establishes compatible checkpoints, controlled data and exposure, held-out selection rules and independently repeated or paired uncertainty before execution; evaluation uses matched seeds or checkpoints with paired analysis as the primary comparison where paired.

## Evaluation protocol

- **Quality–effort comparison.** Report scientific quality and computational effort separately.
- **Termination outcomes.** Report evaluability, validity, optimality, conditional quality, termination reasons, executed segments and measured effort; movement length is separate from inference cost.
- **Held-out controller performance.** Held-out decisions receive no evaluator feedback; test feedback cannot train, tune, stop or select the policy.

Quality–effort tradeoffs and any noninferiority or improvement margins are prespecified. No oracle best-of trajectories, prediction repair or test feedback are permitted.

## Investigation configuration

No controller, horizon, reward, cost or learning configuration is closed. Configuration review rejects execution before selection and compatibility assessment, and rejects any guessed algorithm or reuse of the superseded sampled-grid estimator.

## Controller qualification

The investigation supplies the evidence for computation-control qualification of candidate [MC-14](../mechanisms/control/reinforcement-control.md). Qualification compares against released maximum-budget HRM-ACT while preserving its reference metrics separately from MazeHard scientific metrics, and requires prespecified criteria, compatible checkpoints, controlled exposure and independent or paired uncertainty. Successful qualification is required before integration into RCMM; a positive result permits a transfer investigation and neither proves RCMM success nor implies reuse of trained parameters.

## Readiness and limitations

The revised scientific direction is selected, but its operational definition and configuration are not closed. LP-05 cannot execute a guessed algorithm or reuse the superseded grid-policy estimator. Detailed-design realization, controller qualification, held-out evidence and RCMM transfer remain unestablished.

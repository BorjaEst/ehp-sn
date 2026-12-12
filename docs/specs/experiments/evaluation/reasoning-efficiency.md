# Reasoning efficiency and computation-control qualification

**Specification ID:** `experiments.evaluation.reasoning-efficiency`  
**Depth:** D2 logical and scientific definition.

This document defines how solution quality and reasoning effort are compared and how a computation controller is qualified for integration.

## Reasoning efficiency

Reasoning efficiency concerns the relation between **solution quality** and **reasoning effort**. The three quantities are distinct: scientific solution quality, reasoning effort measured in declared units, and measured computational cost such as elapsed time, energy or memory. None substitutes for another, and effort is never inferred from route or candidate length.

## Quality–effort comparison

A comparison reports quality and effort separately. A declared segment count $C_{\mathrm{reasoning}}=K$ can compare runs using the same segment computation; counts across architectures require justified equivalence or additional elapsed-time, energy or memory measurements. A model may halt with an invalid answer or reach its computation limit with an optimal one. A benefit in efficiency shall not silently redefine an invalid answer as acceptable.

## Computational effort accounting

Effort is accounted in the units of the selected model: executed reasoning segments for RCMM and HRM-RL, executed segments for HRM. Candidate movement count, controller decisions and measured hardware effort are recorded separately and are not interchangeable. An explicit EHP update or workload budget remains a training-execution concern, not an efficiency measurement.

## Learned and forced termination

Termination reasons are distinguished: learned halt, forced horizon or budget exit, interruption and error. A submitted answer at budget exhaustion lacks learned termination, and a learned halt does not establish goal attainment. Prospective solution competence and learned termination competence are assessed separately, and a valid optimal plan at budget exhaustion supports construction without demonstrating learned termination.

## Reference comparison conditions

The comparison against released maximum-budget HRM-ACT preserves its reference metrics separately from task scientific metrics. A training-time ACT or adaptive comparator is labelled adapted evaluation, not released-code evaluation. Compatible checkpoints, controlled data and exposure, held-out selection rules and independently repeated or paired uncertainty are established before execution.

## Controller evaluation methodology

Evaluation reports evaluability, validity, optimality, conditional quality, termination reasons, executed segments and measured effort, with movement length separate from inference cost. Held-out decisions receive no evaluator feedback; test feedback cannot train, tune, stop or select the policy. Controller sampling, if selected, defines its own repetition units and nested uncertainty, and no oracle best-of trajectories or prediction repair is permitted.

## Scientific qualification criteria

Quality–effort tradeoffs and any noninferiority or improvement margins must be prespecified. No guaranteed gain, fixed cost or numerical success threshold is selected. Qualification distinguishes scientific quality, effort, learned versus forced termination and held-out generalization.

## Qualification and progression

Successful scientific qualification is required before integration of candidate [MC-14](../../mechanisms/control/reinforcement-control.md) into RCMM. The dependent composition may be defined and reviewed beforehand, but empirical reliance awaits qualification. A positive HRM-RL result permits a transfer investigation; it neither proves RCMM success nor implies reuse of trained parameters. Qualification is a scientific progression gate, not a software dependency between complete models, and independent memory and reasoning work may continue.

# Verification

**Specification ID:** `models.hrm-act.verification`  
**Depth:** D2 verification obligations.

These obligations verify HRM-ACT against its [scientific formulation](formulation.md) and the reference conditions it claims. They specify what shall be checked; they report no executed result. Engineering verification is governed by [engineering verification](../../foundations/verification.md) and reference-comparability boundaries by [reproduction comparability](../../experiments/evaluation/reproduction-comparability.md).

## Scientific formulation fidelity

The implementation shall preserve current-cycle high-state updates, the carried low state across cycles, persistent random initialization buffers, the detached segment carry, the final-pair gradient approximation, Stablemax when reproducing the released MazeHard configuration, exact-label ACT rewards, half-weighted halt/continue losses, the separate no-gradient lookahead and maximum-budget evaluation. The paper's displayed previous-low index and informal reset language shall not silently overwrite the selected operational recurrence; any adoption of the paper's indexing instead is a disclosed modified formulation.

## Hierarchical computation correspondence

Checks shall distinguish the selected recurrence from plausible alternatives: low and high transforms applied in the declared order with the current cycle's low result in the high update; shared parameters across cycles and iterations; independent high/low depths and parameters; complete prefix position coverage; the derived attention head width and SwiGLU width including rounding ties and 256-alignment boundaries; fixed noncausal equal-head attention without query/key normalization; and both positional profiles with rotations applied to queries and keys but not values. A changed reference architecture is reported as a modified investigation.

## Adaptive computation verification

Control checks shall exercise one segment, multiple segments, Q ties, the exploratory minimum, forced exploration and the maximum budget independently of maze success. The lookahead shall be verified not to execute a committed segment, and the continue-target loss shall be absent at $M_{\max}=1$. Evaluation shall be verified to bypass learned early halting, exploration and optimizer effects and to execute exactly the maximum budget.

## State lifecycle verification

Lifecycle checks shall distinguish: new-problem reset from continuation; buffer persistence from redrawing; truncation detachment from state erasure; per-slot isolation in a batch; halted-slot admission of a new problem; and compatible checkpoint restoration. No check may accept a target, evaluator topology or one problem's carry leaking into another slot.

## Learning verification

Learning checks shall verify the differentiable path through only the final low/high pair and downstream heads; disconnected gradients across segments; the Stablemax formulation and unchanged argmax; the half-weighted Q-loss terms; the separate optimizers for disjoint network and embedding parameter sets; sparse updates only for addressed embedding rows; warmup counter restoration on resumption; and the declared workload conversion. Numerical optimizer equivalence, kernel behaviour and precision conformance remain detailed-design verification.

## Reference evaluation correspondence

A reproduction claim shall identify the primary source result and the recorded comparison conditions before execution. Where an unchanged released evaluation is claimed, exact-label accuracy at the identified 16-segment budget is compared with the specifically transcribed source or checkpoint value, reporting EHP minus that value with uncertainty and known metric and provenance differences. Scientific route validity, optimality and quality are reported separately from the benchmark metric, and intermediate-segment outputs assess refinement without implying monotonic improvement. Historical equivalence remains bounded by task provenance limits ([MazeHard](../../tasks/mazehard.md#dataset-audit-and-reproduction-boundary)); absent comparable source conditions permits only an adapted comparison, and no historical metric equivalence is inferred.

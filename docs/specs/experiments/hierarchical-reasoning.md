# Hierarchical reasoning and iterative refinement

**Specification ID:** `experiments.hierarchical-reasoning`  
**Depth:** D2 logical and scientific definition.

This investigation asks whether hierarchical recurrent computation can support iterative solution refinement, using HRM-ACT on MazeHard with the released computation as the selected preferred operational baseline.

## Research question

Can hierarchical recurrent computation support iterative solution refinement? The investigation compares the identified released-data exact-label accuracy and stopping and training conditions, while reporting scientific route validity, optimality, quality and effort independently.

## Scientific targets

- **Hierarchical reasoning.** Iterative refinement across segments under the selected current-cycle recurrence.
- **Iterative refinement.** Intermediate segment outputs assessed against the final output; refinement does not imply monotonic improvement.
- **Source benchmark reproduction.** Exact-label accuracy at the identified reference evaluation, reported as EHP minus the specifically transcribed source or checkpoint value with uncertainty and known metric and provenance differences.

## Investigation composition

HRM-ACT is composed with MazeHard through the MazeHard–HRM binding; learning uses the reference supervised profile with Stablemax and the reference half-weighted halt/continue losses. The task owns mask validity, optimality and scientific quality; the model owns the reference computation and stopping protocol.

## Experimental conditions

- **Original benchmark partitions.** Authorized unchanged MazeHard partitions, with generated alternative layouts or difficulty distributions treated as separately scoped investigations.
- **Reference computation budget.** The released 16-segment evaluation condition; fixed-budget comparisons do not silently change reference stopping.

## Comparison design

A reference benchmark comparison reports the EHP value against the transcribed source or checkpoint value with uncertainty and known differences. Intermediate-segment comparison assesses refinement rather than guaranteed improvement. Fixed-budget comparison holds computation budgets fixed without changing reference stopping semantics. Metric and provenance differences are reported rather than absorbed.

## Evaluation protocol

- **Exact-label accuracy.** On completed valid-label examples under the released evaluation.
- **Scientific route validity.** The submitted mask's represented route assessed under the task's conditions, without repair.
- **Scientific optimality.** Separate from exact-label accuracy and from validity.
- **Reasoning effort.** Executed segments and measured computation, separate from route length.

Historical metric equivalence is not inferred; absent comparable source conditions permits only an adapted comparison.

## Investigation configuration

The reference profile — architecture, positional encoding, prefix, exploration, maximum segments and Stablemax — is recorded, together with the execution precision condition and the optimizer preset. A modified architecture or precision is a recorded modified investigation.

## Readiness and limitations

No training run, checkpoint correspondence or benchmark reproduction exists. HRM checkpoint and source benchmark results are not available, and original-run dependency provenance is incomplete. The investigation therefore supports, at most, an adapted comparison whose comparability is declared before execution.

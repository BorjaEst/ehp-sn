# Sparse SignSGD

**Specification ID:** `learning.optimization.sparse-signsgd`  
**Depth:** D2 logical and scientific definition.

Sparse SignSGD is the HRM reference optimizer for the shared puzzle embedding. It is distinct from ordinary SignSGD and from Adam: it has no moments and no epsilon, and it updates only addressed rows.

## Scientific formulation

The optimizer aggregates sparse gradients by puzzle identifier and applies a sign update with decoupled weight decay. Only addressed embedding rows receive the decay and the sign step. The sign is taken from the summed gradient for that identifier, not from an individual example's gradient.

## Sparse gradient representation

A sparse gradient identifies addressed rows and their aggregated values. Absence of a sparse entry is not an invented zero-gradient dense update: unaddressed rows are not updated by the sign step and do not receive the decay in a way that would mimic a dense zero-gradient step. The representation and its aggregation by puzzle identity belong to the procedure; the embedding's meaning remains the model's responsibility.

## Gradient aggregation

Gradients for each puzzle identifier are summed before the sign is taken. Distributed reduction, if used, must preserve that aggregation and produce the same addressed set; it requires procedure-specific qualification.

## Parameter update law

The addressed row receives the sign of its aggregated gradient, scaled by the declared rate, together with decoupled weight decay. The precise arithmetic placement of decay relative to the sign step remains a detailed-design realization obligation; no ordinary moment or epsilon term exists. A change to the sign rule, the aggregation or the decay placement is a different optimizer, not a configuration variation.

## Update scope

The sparse optimizer acts on the puzzle-embedding parameter set only. It is disjoint from the network optimizer's parameter set, and both share the same committed-update counter for the declared schedule. A prefix-free model has no puzzle embedding and therefore no active sparse-embedding optimizer ([HRM architecture](../../models/hrm-act/architecture.md#solution-prediction)). Supplying embedding settings to a prefix-free model is rejected.

## Configuration contract

| Setting                | Domain and presence                                                 |
| ---------------------- | ------------------------------------------------------------------- |
| Learning rate          | Positive finite; required unless a preset resolves it               |
| Decay                  | Finite nonnegative; decoupled; required unless a preset resolves it |
| Moments and epsilon    | None; supplying them is inactive and rejected                       |
| Addressed-set behavior | Fixed; unaddressed rows are not dense zero-gradient updates         |

## Verification and reference fidelity

Checks shall verify aggregation by identifier, sign application, addressed-row restriction, decoupled decay, disjointness from the network optimizer and shared counter progression. Reference values and the dependency set of the released configuration remain recorded run conditions; this document claims neither executed conformance nor numerical equivalence.

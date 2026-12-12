# Scheduled attractor retrieval

**Specification ID:** `mechanisms.memory.associative.attractor-retrieval`  
**Depth:** D2 logical and scientific definition.

MC-03 owns iterative associative retrieval with declared connectivity, retention and per-stream finite schedules. It computes a retrieved conjunctive state from an interpreted cue and a compatible memory matrix and leaves that memory unchanged.

## Scientific formulation

For $F$ streams let $\mathbf R=(R_1,\ldots,R_F)$ with $R_f\in\mathbb N_{>0}$ and $R_{\max}=\max_f R_f$, where $R_f$ is an iteration count. Initialize $h_0^f=f_p(u^f)$ and, for $r=0,\ldots,R_{\max}-1$, apply

$$
h_{r+1}^f=\begin{cases}
f_p\!\left(\kappa h_r^f+\sum_{f'\in\mathcal C_f}M^{ff'}h_r^{f'}\right), & r<R_f,\\[6pt]
h_r^f, & r\ge R_f.
\end{cases}
$$

All updates use the preceding iteration's states simultaneously. Inactive streams preserve their values and remain available as sources according to the connectivity relation. Return $h_{R_{\max}}$; initialization is not counted as an iteration. The source memory is never modified.

## Information inputs and outputs

Inputs are an interpreted cue per stream, a compatible associative memory with declared block structure, a Boolean inter-stream connectivity relation, a retention coefficient and the per-stream iteration schedule. The output is the retrieved conjunctive state per stream. Generative and sensory-cued reads may share this mechanism with distinct masks, schedules and memory instances; they are not required to share memory content.

## Associative representation

Each cue stream has dimension $d_p^f$ and each associative block $M^{ff'}$ maps $d_p^{f'}$ source coordinates to $d_p^f$ destination coordinates. Connectivity must agree with the supplied memory's stream interpretation and supported blocks; matching array sizes alone is insufficient. The activation $f_p$ is the clipped leaky-ReLU with interval $[-1,1]$ and negative slope 0.01 in the stated operation order, and it is fixed, not configurable.

## Inter-stream connectivity

Connectivity $\mathcal C$ is a required Boolean relation over the $F$ streams in which $f'\in\mathcal C_f$ permits source $f'$ to destination $f$. Hierarchical, uniform and explicit relations are expressed by the same relation, and direction is meaningful. Retrieval connectivity is declared separately from the transition connectivity of a model's propagation mechanism and does not silently change it.

## Iterative attractor computation

The retention coefficient $\kappa\in[0,1]$ is an explicitly supplied finite real. This domain is an EHP support restriction, not a universal mathematical limitation of attractor networks: at $\kappa=0$ there is no explicit self-retention term, $0<\kappa<1$ attenuates it and $\kappa=1$ gives the preceding state full coefficient. Negative or greater-than-one coefficients are unsupported. A single schedule vector covers uniform, hierarchical (coarser streams finish earlier) and explicitly heterogeneous counts; no schedule-type parameter or separate implementation is required.

Zero per-stream counts, unbounded iteration, convergence-based termination, dynamic activation or reactivation, learned or observation-dependent budgets, and asynchronous updates using partially updated current-iteration states are outside the initial scope. Finite scheduling with bounded activation does not require convergence: the retention domain does not guarantee convergence, which also depends on memory, connectivity and activation. No arbitrary numerical maximum is imposed; practical execution budgets belong to experiment and execution controls and cannot silently truncate a selected retrieval.

## Retrieval schedule

The schedule $\mathbf R$ is a required vector of $F$ finite positive integers measured in retrieval updates, with $R_{\max}$ derived and not independently adjustable. Uniform and hierarchical schedules are represented in the recorded TEM reference inspection; arbitrary heterogeneous schedules are a formulation-preserving extension at mechanism level, not an established TEM reference configuration. The retrieval schedule belongs to the read contract, not to orchestration freedom to substitute arbitrary attention.

## State and differentiation

The transient iterates $h_r^f$ are local to the operation and are not retained environmental knowledge. Differentiation follows the enabled updates and preserved-state paths; implemented realizations determine whether gradients are retained through all iterations or truncated. Memory writes belong to [MC-04](oriented-update.md), not to this mechanism.

## Configuration contract

| Parameter or setting                  | Domain and logical meaning                                                | Presence and default                                                            |
| ------------------------------------- | ------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| Stream count $F$                      | Positive integer                                                          | Required or derived unambiguously from supplied stream declarations; no default |
| Stream dimensions $\mathbf d_p$       | Vector of $F$ positive integers                                           | Required; no default                                                            |
| Connectivity $\mathcal C$             | Boolean relation over $F$ streams                                         | Required; no default                                                            |
| Retention $\kappa$                    | Finite real in $[0,1]$, dimensionless                                     | Required; no default                                                            |
| Schedule $\mathbf R$                  | Vector of $F$ finite positive integers measured in retrieval updates      | Required; no default                                                            |
| Maximum iterations $R_{\max}$         | Maximum of $\mathbf R$                                                    | Derived, not an independent setting                                             |
| Activation $f_p$                      | Clipped leaky-ReLU, interval $[-1,1]$, slope 0.01, stated operation order | Fixed, not configurable                                                         |
| Synchronization and inactive behavior | Simultaneous preceding-state updates; preserve previous value             | Fixed, not configurable                                                         |

Dimensions and connectivity may be supplied by the consuming model's resolved configuration; this does not authorize implicit defaults. The mechanism validates its own settings and input compatibility before retrieval; missing, unknown, inactive, invalid or incompatible settings prevent dependent execution and identify the violated condition ([configuration](../../../foundations/config.md)). Inter-component compatibility and effective-setting provenance remain experiment-composition responsibilities.

## Verification

Documentation-level checks: $\kappa=0$ and $\kappa=1$; $R_f=1$; unequal counts; inactive-stream source availability; simultaneous updates against the equation; rejection of missing, nonfinite or out-of-range retention, zero, negative or fractional counts, schedule-length mismatch, and incompatible cue, block or connectivity declarations. A coupled unequal-count case must distinguish preceding-state updates from asynchronous updates. Concrete numerical arithmetic and nonfinite-result handling remain detailed-design and verification obligations; these are specified checks, not executed implementation evidence ([engineering verification](../../../foundations/verification.md)).

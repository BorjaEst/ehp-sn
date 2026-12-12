# Oriented associative update

**Specification ID:** `mechanisms.memory.associative.oriented-update`  
**Depth:** D2 logical and scientific definition.

MC-04 owns the oriented associative write: an inferred conjunctive code, a retrieved code, a previous memory and effective coefficients yield an updated memory. Coefficient schedules and consolidation timing belong to the consuming model; the mechanism owns the update law, admissible coefficient domains, connectivity masks and clipping semantics.

## Scientific formulation

For column-valued inferred code $p_t$, retrieved code $\hat p_t$, retention $\lambda_t$ and remembering $\eta_t$, the unmasked defining contribution and unclipped recurrence are

$$
D_t=\eta_t(p_t-\hat p_t)(p_t+\hat p_t)^{\mathsf T},\qquad
M_t=\lambda_tM_{t-1}+D_t.
$$

The declared connectivity mask restricts admissible associations; absent connections remain zero. Row-acting realizations transpose both the update and the retrieval convention, accumulating $(p+\hat p)(p-\hat p)^{\mathsf T}$ and retrieving by right multiplication; the transpose is not a reason to exchange the two factors without also changing retrieval. Sensory-inference use substitutes its own retrieved code and preserves its own memory, mask and consolidation semantics. Reuse does not tie memory instances or learned parameters.

MC-04 has no independent learned parameters: all coefficients are supplied inputs, not internally trained weights.

## Information inputs and outputs

Inputs are compatible inferred and retrieved conjunctive codes, the previous memory and, per update, the effective retention and remembering coefficients. The output is the updated memory. Orientation (column or row acting) is declared by the composition and applied consistently to update and retrieval. The mechanism writes environmental knowledge whenever it is invoked, including when only forgetting occurs.

## Associative update law

The update is an oriented outer product: the difference and sum of inferred and retrieved codes are not interchangeable, and the outer-product orientation determines how the memory is later read. Replacing the formula by a symmetric or additive update is a different law, not a configuration.

| Coefficient                     | Domain                         | Meaning                                                           |
| ------------------------------- | ------------------------------ | ----------------------------------------------------------------- |
| Effective retention $\lambda_t$ | Finite real in $[0,1]$         | Retains or decays previous associations                           |
| Effective remembering $\eta_t$  | Finite nonnegative finite real | Scales the new contribution, with no arbitrary upper bound of one |

Negative retention inverts existing associations and retention above one amplifies them; both lie outside the selected retention semantics. Large valid remembering coefficients may cause saturation or instability; scientific suitability remains experiment-specific.

## Associative connectivity

Connectivity is a required Boolean relation over associative coordinates, including an explicitly full relation where appropriate. The mask determines which associations can be written and read; it is fixed within an execution condition and must agree with the retrieval interpretation of the same memory ([MC-03](attractor-retrieval.md#inter-stream-connectivity)).

## Acquisition and forgetting

The coefficient meanings give six distinguishable effects before masking and clipping:

| Retention                | Remembering | Effect                                                |
| ------------------------ | ----------- | ----------------------------------------------------- |
| 1                        | 0           | Preserve memory                                       |
| 0                        | 0           | Erase memory                                          |
| Strictly between 0 and 1 | 0           | Passive forgetting                                    |
| 1                        | Positive    | Associative acquisition without forgetting            |
| Strictly between 0 and 1 | Positive    | Associative acquisition with forgetting               |
| 0                        | Positive    | Replace previous memory with the current contribution |

For isolated decay at constant $0<\lambda<1$, an original association retains fraction $\lambda^n$ after $n$ environmental updates and has half-life $\log(1/2)/\log\lambda$. At $\lambda=0.9999$ this gives approximately $90.48\%$ after 1,000 updates and 6,931 updates per half-life, excluding later contributions and clipping; these figures do not describe an early training ramp.

A preservation phase prohibits acquisition, forgetting and any content-changing consolidation, including pending contributions and boundary clipping ([memory preservation](../foundations.md#memory-preservation)).

## Memory consolidation profiles

Without intermediate clipping, repeated recurrence over a window gives

$$
M_B=\left(\prod_{j=1}^{B}\lambda_j\right)M_0+
\sum_{i=1}^{B}\left(\prod_{j=i+1}^{B}\lambda_j\right)D_i,
$$

with the empty product equal to one; under constant retention, $M_B=\lambda^BM_0+\sum_{i=1}^{B}\lambda^{B-i}D_i$. The declared connectivity restriction applies consistently to these contributions. Dense or mathematically equivalent factorized memory is permitted provided intermediate reads, forgetting powers, masks, gradients and carried values correspond.

| Profile                  | Consolidation rule                                                                                                                                                                                      |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Unclipped                | The recurrence is applied without clipping.                                                                                                                                                             |
| Window-boundary clipping | Forgetting and associative contributions are applied within the window, then the consolidated carried matrix is clipped to $[L,U]$ at the model-declared boundary; each step is not clipped implicitly. |

Clip placement changes the scientific formulation: for an entry initially $0.8$ with retention $1$, contributions $+0.6$ then $-0.4$ and bounds $[-1,1]$, stepwise clipping yields $0.6$ whereas boundary clipping yields $1.0$. Stepwise clipping is not initially selected. Factorization alone does not establish equivalence under a changed clipping or gradient schedule.

## Clipping semantics

Clipping bounds $L,U$ are finite reals with $L<U$ and $L\le0\le U$ in memory-entry units. Containing zero preserves absent connections. Bounds are required for the clipping profile, omitted when unclipped, and never silently defaulted.

## State and differentiation

The memory is retained environmental knowledge; coefficients are per-update inputs. Within-window differentiability and boundary detachment are declared by the model and learning procedure. A discrete admission decision elsewhere may be a fixed gate, but this mechanism does not own admission. Consolidation here means incorporating accumulated contributions into carried memory, not biological hippocampal–cortical consolidation.

## Configuration contract

| Logical setting                 | Domain and units                                | Presence and default                          | Owner and meaning                                            |
| ------------------------------- | ----------------------------------------------- | --------------------------------------------- | ------------------------------------------------------------ |
| Associative dimensions          | Positive integers in representation coordinates | Required or composition-derived; no default   | Mechanism validates compatible codes, memory and orientation |
| Connectivity mask               | Compatible Boolean relation                     | Required; no default                          | Mechanism enforces declared connectivity                     |
| Effective retention $\lambda_t$ | Finite real in $[0,1]$; dimensionless           | Required per update; no default               | Mechanism input                                              |
| Effective remembering $\eta_t$  | Nonnegative finite real; dimensionless          | Required per update; no default               | Mechanism input                                              |
| Clipping policy                 | Unclipped or window-boundary clipping           | Required explicit selection; no default       | Mechanism supports the selected profile                      |
| Clipping bounds $L,U$           | Finite reals, $L<U$, $L\le0\le U$               | Required for clipping; omitted when unclipped | Mechanism clips carried entries at the declared boundary     |

Coefficient policies (constant or linear ramp), ramp lengths, counter identity and the consolidation window are model-owned settings ([TEM configuration](../../../models/tem/configuration.md)); the mechanism neither owns nor advances a training counter. Invalid or nonfinite coefficients, incompatible dimensions or masks, invalid bounds, missing required selections, inactive settings or unsupported policies fail configuration or the dependent update before memory changes; coefficients are never silently clamped and defaults are never inferred.

## Verification

Discriminating review cases: all six coefficient boundaries; finite $\eta>1$; negative or nonfinite coefficients; zero or fractional dimensions; malformed masks; bounds excluding zero; transpose-consistent reads and writes; variable-retention forgetting powers; the clipping counterexample; separate generative and inference memory instances; and preservation with pending factors. These define review and later executable obligations, not executed conformance tests. Numerical and gradient correspondence for each concrete realization and reference profile remain detailed-design and verification obligations ([engineering verification](../../../foundations/verification.md)).

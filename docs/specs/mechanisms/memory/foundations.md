# Memory foundations

**Specification ID:** `mechanisms.memory.foundations`  
**Depth:** D2 logical and scientific definition.

Memory mechanisms retain environmental knowledge across computation and expose controlled acquisition, retrieval, preservation and intervention. This document owns the shared semantics and lifecycle that every retaining mechanism inherits; the individual laws remain with the [attractor retrieval](associative/attractor-retrieval.md), [oriented update](associative/oriented-update.md) and [experiential bank](experience-bank/paired-bank.md) owners.

## Scientific memory semantics

Memory is retained acquired content, distinct from learned parameters, optimizer state and transient computation. Three scientific kinds are distinguished and shall not be conflated:

- **Generalizable knowledge** — structure that transfers beyond the experienced environment and is carried by learned parameters.
- **Environment-specific associations** — retained conjunctions bound to an identified environment, bank or memory instance.
- **Transient reasoning** — hypothetical positions, candidate routes, retrieved predictions and working state that may not be committed as acquired knowledge.

Retrieval reads retained content; acquisition changes it. The two are distinct operations with distinct permissions, and a read-only forward pass does not imply stop-gradient. Memory ownership belongs to the mechanism and its consuming model; task phase permissions decide when acquisition is admissible.

## Memory representation

Two representation families are defined. Oriented associative memory holds pairwise associations in a matrix over conjunctive coordinates with declared connectivity masks ([MC-04](associative/oriented-update.md)). The paired experiential bank holds admit-only pairs of positional and sensory representations with entry correspondence ([MC-07](experience-bank/paired-bank.md)). A representation includes not only shape but identity: coordinate interpretation, category vocabulary, positional interpretation, interpreting parameters and environment association.

Retrieval laws differ by representation: iterative attractor computation over a memory matrix ([MC-03](associative/attractor-retrieval.md)) and positional-key attention over a bank ([MC-08](experience-bank/position-key-attention.md)) are not interchangeable implementations of one "retrieval" abstraction.

## Memory acquisition and retrieval

**Local requirement — Initial memory investigations:** The mechanisms selected for initial exchangeable-memory investigations shall support controlled acquisition, preservation, retrieval, removal or retrieval disabling, restoration and compatible exchange of experiential memory. These capabilities are required within that investigation scope, not of every model. Their scientific semantics shall distinguish generalizable knowledge, environment-specific associations and transient reasoning, preserve the selected model formulation or disclose modifications, and obey task phase permissions.

**Stable clauses:** `Initial memory investigations.a` — scoped intervention capabilities; `Initial memory investigations.b` — scientific distinctions and faithful-or-disclosed computation; `Initial memory investigations.c` — task phase compliance.

No universal operation signature or memory matrix is required. Each selected operation identifies its preconditions, changed and preserved content, affected model state and observable assessment.

## Memory preservation

A preservation phase prohibits acquisition, forgetting and any consolidation operation that would modify retained content, including pending contributions or boundary clipping. Setting the remembering coefficient to zero is insufficient: even with unit retention and zero remembering, a content-changing boundary clipping is not authorized. Preservation retains the full logical memory, including pending factors, while permitting only content-preserving representation changes and authorized reads.

Where a consumer requires preservation (for example a read-only prospective rollout), both acquisition and forgetting must be disabled: zeroing the remembering coefficient alone leaves retention-times-memory writes.

## Memory lifecycle and interventions

| Operation                          | Scientific effect to specify and assess                                                                         |
| ---------------------------------- | --------------------------------------------------------------------------------------------------------------- |
| Acquire / retrieve                 | Identify what experience writes and what information retrieval makes available.                                 |
| Freeze / preserve                  | Retain environmental content while permitting authorized retrieval and working computation.                     |
| Reset / remove / disable retrieval | Distinguish erasing associations from blocking access and from resetting parameters or working state.           |
| Restore / duplicate                | Recover declared memory content or supply equivalent acquired knowledge under stated continuation conditions.   |
| Exchange                           | Substitute a scientifically compatible memory associated with an identified target environment.                 |
| Selectively perturb                | Identify changed associations, preserved state and possible collateral effects.                                 |
| Consolidate                        | Declare the authorized transformation, learning objective and representations changed between permitted phases. |

Duplication, selective perturbation and consolidation are conditional capabilities where the mechanism and selected investigation support them. Unsupported operations or incompatible inputs cannot be reported as valid interventions. New-environment reset clears environmental memory; truncation detaches history without erasing retained values; restoration requires compatible interpreting parameters.

## Memory compatibility

**Local requirement — Memory compatibility:** Memory restoration or exchange shall establish compatible representation meaning, interpreting model parameters, environment identity, observation vocabulary, spatial interpretation and update/retrieval rules. Equal tensor dimensions alone shall not establish compatibility. A separately trained encoder may assign different latent meanings; any required correspondence must be justified rather than assumed. The intervention record shall identify the memory, its source conditions and its target environment.

**Stable clauses:** `Memory compatibility.a` — scientific compatibility before restore or exchange; `Memory compatibility.b` — recorded memory, source and target conditions.

A change to a learned encoder, prior, projection, normalization, decoder or any shared parameter that determines the interpretation of retained information requires reacquisition, restoration of the compatible old context, or an explicit compatibility guarantee before reuse ([RCMM retained state](../../models/rcmm/retained-state.md#memoryparameter-compatibility)).

**Recommended — Initial exchange condition:** Acquire memories for different environments using the same fixed learned model and compatible representations; hold parameters constant when comparing original, removed, exchanged and restored memory. This bounds one source of latent incompatibility without proving successful transfer or complete separation of knowledge.

Scope is owned by the task and experiment: query-time retention follows the [Prospect formulation](../../tasks/prospect.md); intervention attribution and lesion-induced insufficiency follow [memory-dependence evaluation](../../experiments/evaluation/memory-dependence.md).

## Memory consolidation principles

Consolidation here means incorporating accumulated associative contributions into carried memory; it is not biological hippocampal–cortical consolidation, which remains outside initial scope. Without intermediate clipping, repeated recurrence over a window of length $B$ gives

$$
M_B=\left(\prod_{j=1}^{B}\lambda_j\right)M_0+\sum_{i=1}^{B}\left(\prod_{j=i+1}^{B}\lambda_j\right)D_i,
$$

with the empty product equal to one and $D_i$ the oriented contribution. With constant retention this becomes $M_B=\lambda^BM_0+\sum_{i=1}^{B}\lambda^{B-i}D_i$. The identity permits dense or mathematically equivalent factorized memory only where intermediate reads, forgetting powers, masks, gradients and carried values correspond. The declared connectivity restriction applies consistently.

Clipping placement is scientific, not storage-dependent: the unclipped profile applies the recurrence without clipping, while the window-boundary profile applies forgetting and contributions within the window and clips the consolidated carried matrix at the model-declared boundary. Factorization alone does not establish equivalence under a changed clipping or gradient schedule ([oriented associative update](associative/oriented-update.md#memory-consolidation-profiles)).

## FPC goal-directed retrieval

Goal-dependent episodic encoding and retrieval through working-memory control supplies a reference retrieval and control formulation: filtered observation, action and reward input forms a reservoir working state; at a trial boundary a value $v_i=h_{t_i}$ is stored with a key $k_i=f_k(x_{t_i})$; a query $q=f_q(x)$ retrieves

$$
v_{\mathrm{ret}}=\sum_i\frac{\exp(q\cdot k_i)}{\sum_j\exp(q\cdot k_j)}v_i,
$$

and embedded retrieved and working memories feed attention and action-value prediction.

The source is Zheng et al. (2025), _Flexible Prefrontal Control over Hippocampal Episodic Memory for Goal-Directed Generalization_. It supplies a reference, not a compatible binding: acquisition/query reset, memory-write permissions, implicit fixed-goal control and route decoding require a declared adaptation. There is no mandatory initial implementation, no complete source-code audit, and no recurrence-parameter selection asserted. "FPC" abbreviates the paper title, not a claim about frontopolar anatomy.

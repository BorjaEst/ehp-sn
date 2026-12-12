# EpisodicExperienceDataset

**Specification ID:** `contracts.task.episode-dataset`  
**Depth:** D2 logical and scientific definition.

An EpisodicExperienceDataset is the normalized contract for ordered episodic experience. It preserves temporal experience, boundaries and task-defined observation and action relationships without selecting a storage layout, loader or universal class hierarchy. Task-specific episode semantics and timing remain with the originating task; Arena's canonical timing is owned by [Arena](../../tasks/arena.md#temporal-protocol). Arena and Prospect share this foundation, not their acquisition policies.

## Scientific definition

An experience identifies its task or problem, relevant resource realizations, ordered observations and actions, available targets, boundaries and reasons, and generation context. Access views separate permitted experience from supervision and evaluator-only truth under the task's phase rules. Order is scientific order, not file or batch arrival order. Logical episode and step identities allow alignment and duplicate or omission assessment without selecting a serialization schema or loader strategy.

Optional feedback declares timing, meaning and permissions. An episode is not a training epoch, and retaining a dataset does not require regenerating experience.

## Logical information model

| Concept               | Meaning within the contract                                                                                                      |
| --------------------- | -------------------------------------------------------------------------------------------------------------------------------- |
| Episode               | An ordered experience unit with task-owned observation, action and target availability, a boundary event and continuity context. |
| Observation           | Task-defined sensory or symbolic information available at a declared sequence position.                                          |
| Action                | Task-defined transition information associated with a declared movement or step.                                                 |
| Temporal relationship | The declared scientific ordering and target alignment between observations, actions and results.                                 |
| Episode boundary      | The declared start, end and boundary reason of an episode.                                                                       |
| Generation context    | The realization identities, conditions and provenance required to interpret the experience.                                      |

The numbering of observations relative to actions is task-owned; Arena's $N$ movements, $N+1$ observations and $N$ prediction targets remain owned by [Arena](../../tasks/arena.md#temporal-protocol) and are not restated here. Boundary reasons include completion, termination and truncation, which remain distinct events; reaching the end of a stored record does not establish environmental termination. A replay chunk boundary is not by itself an episode boundary, a model reset or a gradient detach.

Targets may be derived from the observation sequence rather than duplicated in storage, and revisit truth may be derived from privileged positions. Logical containment and scoped references suffice: an episode identifier can be local to an identified dataset ([identity semantics](../core/identity.md#identity-semantics)).

## Information visibility

Access declarations identify recipient (model or binding, learner, evaluator, reporting), phase and prediction instant, scope and allowed use under REQ-0002 ([information access](../../foundations/science-arch.md#information-access)). A loader or binding supplies the history permitted at the prediction instant and associates each prediction with its task-owned target. Batching, padding and chunk boundaries cannot introduce observations early or turn a chunk boundary into an episode reset.

Replaying a record never authorizes query-time environmental acquisition, and evaluator information cannot be promoted to query input ([Prospect](../../tasks/prospect.md)). Physical colocation of privileged and permitted objects is permitted in cooperative execution but grants no access.

## Scientific guarantees

- Scientific order is preserved; reordering steps that changes temporal meaning changes the experience ([identity preservation](../core/identity.md#identity-assignment-and-preservation)).
- An executed transition without its resulting observation is incomplete experience and shall be rejected rather than repaired.
- Each yielded record retains sequence and boundary context sufficient to detect omission, duplication, unsupported ordering and padding-as-evidence, including after worker, shard or batch transformations.
- Worker replicas can duplicate iterable samples unless configured; duplicate or omitted samples are not independent evidence.
- Final-result availability, task completion, termination and truncation remain distinct.

## Representation and interchange

Ordered or list-valued Arrow data with Parquet persistence can retain episodes, and [PyTorch datasets and loaders](https://docs.pytorch.org/docs/2.15/data.html) provide consumption. Explicit episode order, observation and action counts, restricted temporal exposure, boundary reasons and history scope remain EHP guarantees. Native map-style access suits independent fixed problems; iterable access suits declared streams and ordered histories. This distinction does not require both implementations for every dataset. Concrete storage, batching and identities remain detailed-design work (Q2/Q7).

## Conformance assessment

Boundary cases include final-target retention, a reordered step, future-action or observation leakage, duplicate worker samples, an unrecorded truncation, and partition crossing. Completion, truncation, environment change and model reset are separate events and shall not be conflated. A dataset may conform while a particular binding or learning protocol remains inapplicable.

Concrete schemas, decoding and executable checks remain detailed-design work.

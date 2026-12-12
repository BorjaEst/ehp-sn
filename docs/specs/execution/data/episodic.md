# Episodic consumption

**Specification ID:** `execution.data.episodic`  
**Depth:** D2 logical and scientific definition.

Episodic consumption preserves ordered experience, boundaries and task-defined observation and action relationships. Episode semantics and privileged information remain owned by the originating task; generic sequential experience contracts supply the representation.

## Scientific definition

An experience identifies its task or problem, relevant resource realizations, ordered observations and actions, available targets, boundaries and reasons, and generation context. Access views separate permitted experience from supervision and evaluator-only truth under the task's phase rules. Order is scientific order, not file or batch arrival order. Arena instantiates the canonical sequence; Prospect acquisition reuses the foundation without inheriting Arena policy or learning paradigm.

## Experience selection

Selection identifies the episode, its admissible membership and the generation context needed to interpret it. A selected episode retains its true boundaries and terminal event; selecting a prefix is a documented condition, not an implicit truncation.

## Temporal organization

Ordered experience has an ordered index domain with task-owned availability of observations, actions and targets. A loader supplies the history permitted at the prediction instant and associates each prediction with its task-owned target. Batching, padding and chunk boundaries cannot introduce observations early or turn a chunk boundary into an episode reset. Logical episode and step identity permit alignment and duplicate or omission assessment without selecting a storage schema.

## Sequential batching

A sequence window is a delivery slice of a history; an independent sequence lane carries one compatible history. Parallel lanes hold independently identified histories, and lane reuse does not create scientific continuity. Rebatching occurs only at window boundaries, retaining stream identity; environments are never spliced and writable memory is never shared across lanes. Only histories with equal effective window length batch together, and an unmatched shorter group is processed separately.

## Experience boundaries

An episode boundary is a task-owned event with declared consequences; a consumption boundary is a delivery artefact. A replay window boundary is not by itself an episode boundary, a model reset or a gradient detach. Completion, termination, truncation and environment change keep distinct meanings, and only an event with the model's declared reset semantics triggers reset.

## Experience continuity

Continuing episodes preserve compatible preceding state; independent environments reset model-defined environmental state. Interruption retains the last completed transition and progress; skipping or repeating committed scientific steps on resumption requires a declared new condition. A partial final chunk retains its actual length and validity.

## Variable-length consumption

Padding is not evidence. A padded element is never treated as another observation, movement or target, and a validity mask records which delivered positions are real. Excluding an incomplete batch never authorizes an undeclared interruption or truncation of a scientific history.

## Information and target delivery

Delivery supplies permitted experience at the prediction instant and separately supplies authorized supervision or feedback. The model-facing view contains no target, semantic label, oracle reward or evaluator capability. Target references are resolved by the learner or evaluator, not by the model projection.

## Configuration contract

Episodic consumption uses the [consumption settings](foundations.md#configuration-responsibilities) plus the replay chunk length. Three length concepts remain distinct and separately owned:

| Length                     | Owner              |
| -------------------------- | ------------------ |
| Episode movement budget    | Task               |
| Replay chunk length        | Consumption        |
| Gradient truncation length | Learning execution |

Replay and truncation lengths may coincide but are not intrinsically one setting, and neither overrides task time or model lifecycle. For illustration only, a 500-movement episode, 25-movement learner truncation and eight parallel histories express three distinct choices; no default length, chunk length or batch size follows from the example.

## Verification

Checks shall verify that randomization reorders only admissible independent units, that movements within a history are never shuffled, that chunk boundaries do not reset or detach, that padding is distinguishable, that rebatching preserves stream identity, that no target is delivered early, and that interruption and resumption preserve committed-step correspondence.

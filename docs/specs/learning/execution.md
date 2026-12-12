# Learning execution

**Specification ID:** `learning.execution`  
**Depth:** D2 logical and scientific definition.

Learning execution coordinates update execution, initialization and reset, optimizer state, checkpoints, budgets and continuation under task and model protocols. Coordination does not redefine their science.

## Execution contract

Initialization, data access, forward computation, updates, evaluation and interruption or continuation need no universal order. At phase boundaries, binding state mappings and model update semantics are applied and the experiment records effective conditions. Training-mode changes alone do not prove all side effects disabled. Coordination checks, before a phase transition, that the binding and model, including selected adapters, support the required visibility and update permissions. A generic training loop cannot silently broaden a declared scope.

## Information and phase coordination

Learning execution composes task-authorized supervision or reward, model-owned losses and update mathematics, the permitted parameter and state scope and the declared phase and stopping conditions. It returns progress and update context to the experiment and does not redefine the task evaluator. Model-internal associative admission, gradient-based parameter updates, optimizer updates and recurrent evolution remain separate effects even when one step coordinates them.

## Temporal correspondence

| Progression       | Meaning                          | Advances when                                  |
| ----------------- | -------------------------------- | ---------------------------------------------- |
| Environmental $t$ | Task experience progression      | The task records an actual transition          |
| Computational $k$ | Internal computation progression | Internal steps or segments execute             |
| Optimization $u$  | Optimizer progression            | A committed authorized optimizer update occurs |

Optimization progression does not by itself describe associative acquisition or every state change, and no one-to-one relationship among the indices is implied. Reference-specific indices and equations retain their local definitions with declared correspondence rather than silent renaming.

## State and lifecycle coordination

| Event                | Effect                                                                                           |
| -------------------- | ------------------------------------------------------------------------------------------------ |
| State initialization | Establish compatible parameters, retained knowledge and progress; no fabricated prior experience |
| State retention      | Carry forward state under the declared continuation                                              |
| State reset          | Clear only what the model's declared reset semantics clear; learned parameters persist           |
| State restoration    | Restore mutually compatible state and reject incompatible mappings                               |

An optimizer step commits only the declared parameter set; attempts at forbidden effects invalidate the affected condition rather than broadening its permissions.

## Stateful sequence learning

A sequence window is a delivery slice of a history, a recurrent carry is the model state carried across the window, and independent sequence lanes carry separately identified compatible histories. Each stateful stream has its own positional or inference carry, memory and data cursor, preserving environmental order. Rebatching occurs only at window boundaries, retaining stream identity; environments are never spliced and writable memory is never shared across lanes.

For a bounded truncation length $W$ and positive-length history of length $N$, windows $W_i=\min(W,N-iW)$ for $i=0,\ldots,\lceil N/W\rceil-1$ are admissible, including a shorter final window. Every authorized transition is processed exactly once per completed declared traversal. Only streams with equal effective window length batch together; an unmatched shorter group is processed separately and never extended with duplicated or padded targets. The configured batch size is a maximum; actual cardinality is used in aggregation. For example, $N=12$ and $W=5$ require windows of 5, 5 and 2 with batch means over actual streams and parameter regularization once per update.

## Truncated backpropagation through time

Nonoverlapping windows carry actual forward state but detach gradient history at the boundary. Detachment preserves forward values and acquired knowledge while ending the preceding window's gradient history; it is not an environment reset. Within-window recurrence, reads, correction and permitted memory representations remain differentiable, and discrete admission decisions are fixed gates for that backward pass. No extra memory consolidation rule is invented for an unbounded paired bank. Replaying or skipping a committed transition on resumption requires a declared new condition.

## Iterative learning coordination

Iterative deep supervision applies segment-local supervision as execution proceeds; the HRM profile distinguishes newly admitted problem occurrences from continued slot segments, so a continuing segment is not a new problem exposure. Active slots retain their problem, carries and count association until a reference halt or bound releases the slot. A committed lookahead target is neither committed state nor an extra update.

## Learning phases

A phase declares its information, permitted updates and completion or interruption conditions. For Prospect, declarations cover prior learning, experiential acquisition, subsequent learning or consolidation, parameter-update permissions and between-query continuity. Acquisition consumes a finite identified actual history under frozen parameters; evaluation uses the model's finite reasoning bound. Neither is an optimizer budget.

## Update execution

An optimizer commit follows the declared reduction and any declared clipping. The authorized update scope lists model-defined complete parameter groups, shared dependencies and optimizer membership; shared parameters are updated once, frozen buffers and non-optimizer side effects are excluded. Gradient accumulation is not presumed equivalent to a larger batch when state or weights evolve. Manual local feedback and autograd feedback obey the same information permissions but need not share operation sequences.

## Loss and batch reduction

Elementary errors, within-example reduction and optimization-batch reduction are three distinct levels. Each selected profile declares its reduction: reference masks and window normalization, temporal sums with actual-sequence means and parameter regularization applied once, or sequence sums with global-batch normalization. A fixed scientific reduction is not an arbitrary configuration switch, and a shorter final batch uses its actual cardinality.

## Execution compatibility

Single-process native PyTorch with FP32 neural computation is the initial baseline. Integer indices, Boolean masks and scientific resources retain appropriate types. Device, neural precision and process or strategy conditions are recorded; no implicit accelerator or precision conversion applies. Mixed precision, gradient accumulation and distributed execution require procedure-specific qualification of reductions and scaling, gradient and commit boundaries, synchronization, state and environment isolation and continuation equivalence or disclosed differences. Unqualified conditions fail compatibility validation rather than falling back silently.

## Training budgets

Every parameter-learning run has at least one effective finite hard budget; omitted dimensions impose no additional bound. Maximum optimizer updates is the preferred primary control, not an additional mandatory budget when another effective bound exists.

| Hard budget                | Domain and counting                                                                                                                              |
| -------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| Maximum optimizer updates  | Positive integer committed commit cycles; an HRM segment training batch with its two optimizer effects is one cycle, not two steps or lookahead  |
| Maximum dataset passes     | Positive integer complete declared traversals, only with finite identified population and order; a partial traversal is recorded, not rounded up |
| Maximum processed examples | Positive integer scientific occurrence count; repeated occurrences count again; padding, dummy and missing examples do not count                 |

Configured bounds combine by logical OR over active dimensions: stop at the first reached bound, and before dispatch do not exceed any known remaining allowance. A supported smaller final batch may use the remaining example allowance; otherwise stop at the preceding complete admissible operation and record the unused allowance and limiting condition. Reference fixed windows or batches are never silently shortened to fit a budget. A budget definition cannot authorize dropping samples while claiming a completed traversal. Counters track attempted, completed and failed work separately and never reset on retry. Unbounded retries, streams or no-update work make an optimizer-only bound ineffective and require a finite enclosing workload or attempt limit or else fail budget validation.

## Training completion and stopping

Model halt or computation bounds, procedure training completion and experiment curriculum progression are separate: a model halt completes an occurrence or slot, not the training run or a correctness claim. Each run declares its hard budgets and, optionally, development-based early stopping. Early stopping requires an authorized development partition and metric, direction, a positive assessment interval in committed optimizer updates and a positive patience in assessments. Minimum improvement is finite nonnegative and defaults to zero. Ties are not improvements; undefined, missing or nonfinite required assessments cause failed execution rather than silent skipping.

Termination records all simultaneous causes with primary precedence: scientific contract violation or numerical failure is failed; external interruption is interrupted; a hard bound or an inadmissible next operation is completed within budget with unused allowance recorded; a met patience criterion is completed by early stopping. No further optimizer operation follows a reached hard bound. Early stopping never automatically restores earlier weights; the experiment explicitly selects the terminal or best-development checkpoint before held-out evaluation, and final-test information cannot control progression, stopping or checkpoint selection.

## Interruption and failure

Interruption preserves the last coherent committed model, optimizer and progress condition and separately identifies uncommitted forward, memory and gradient work. Uncommitted work is not a completed update. A numerical failure or contract violation is recorded as failed, not as interruption. Failed executions and exclusions remain visible in reporting.

## Continuation

Faithful continuation restores mutually compatible carry and memory, optimizer moments and counters, active slots and lanes, data cursor, schedule, budget and patience progress and relevant randomness. Model-only loading may define a new condition rather than a faithful resume. Committed updates are never replayed or skipped, and an incompatible restoration is refused.

## Configuration contract

The settings of the [learning procedure](procedure.md#configuration-responsibilities) apply: optimizer, rate, schedule, batch size, clipping, update scope, initialization and continuation, randomness, hard budgets and optional early-stopping conditions. Missing required values, unknown or inactive fields and unsupported combinations prevent dependent execution. Curriculum selection belongs to the experiment and declares stages, profiles, freezing or adaptation, exposure, finite stage and overall bounds, development progression criteria and retention or reset at transitions; omission means no transition.

## Verification

Discriminating cases include: resolved reference window and objective conditions without mixed presets; preserved carry and memory across detachment; chunk-as-reset and silent-tail rejection; within-window derivatives with fixed admission gates; final-pair gradients with disjoint optimizer scopes; controller checks once its contract exists; Prospect route, stop and completion traces without interpreting-parameter updates; acquisition with an inactive optimizer; evaluation without decay, feedback or carryover; execution only within workload compatibility; rejection of zero, missing or ineffective budgets and unbounded no-update work; declared curriculum transitions; compatible continuation with no duplicate or missing commits; and rejection of missing, unknown or inactive fields. These are review obligations; executable probes remain detailed-design work.

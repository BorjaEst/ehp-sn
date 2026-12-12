# Computation-control foundations

**Specification ID:** `mechanisms.control.foundations`  
**Depth:** D2 logical and scientific definition.

Computation control decides whether and how internal computation proceeds. It differs from the computation it controls: the consuming model owns its reasoning architecture, candidate representation and permitted state effects, while the control mechanism owns the observation-to-decision law and the applicable learning procedure owns credit assignment ([mechanism contract](../contract.md)).

## Internal computational operations

An internal operation is a permitted unit of computation that a controller may select or continue. Each operation has a declared effect: executing another reasoning segment, retrieving, updating working state, simulating a transformation, revising a strategy or halting. An operation may not acquire new environmental facts or commit query-derived knowledge to environmental memory where the task's permission regime forbids it ([Prospect controlled knowledge use](../../models/rcmm/retained-state.md#prospect-controlled-knowledge-use)).

Operation identity is model-owned. The mechanism neither enumerates operations for all models nor defines their scientific content.

## Control observations and decisions

A control observation is a permitted model-derived representation supplied to the controller. It never contains task truth, semantic graphs or evaluator feedback. For [MC-11](bounded-halting.md) the observation is the halt/continue logit pair and the current segment count; for the candidate [MC-14](reinforcement-control.md) it is a model-declared observation mapping over transient computation.

The decision is discrete and therefore not a differentiable gate. Decision effects — continue, halt, submit — are declared separately from observation construction and from execution of the selected operation. Ties and randomness are resolved by the declared rule and recorded as execution conditions where they affect the outcome.

## Computation budgets

A budget bounds internal computation independently of candidate or output length. Two budget conventions are defined by their owners:

- **Segment budget (RCMM):** a required positive integer $B$ counting executed reasoning segments. The controller may HALT before any segment; CONTINUE is permitted only while fewer than $B$ segments have executed; at $K=B$ the current candidate is submitted as budget exhausted without a further control decision. Immediate HALT uses zero segments; at $B=1$ one CONTINUE uses one segment regardless of candidate length ([RCMM formulation](../../models/rcmm/formulation.md#segment-budget-boundary)).
- **Decision budget (historical RCMM baseline):** a required positive integer $B$ counting policy decisions including both movements and STOP, with at most $B-1$ movements before learned STOP or $B$ movements submitted without it ([historical prefix/STOP completion](../../models/rcmm/prefix-stop.md#execution-contract)).

Neither budget is wall time, FLOPs or route length. Arithmetic or decoder operations, if measured, use separate counters. A budget does not truncate a supervised reference likelihood; an investigation requiring an entire $n$-movement reference plus STOP within a decision budget requires $B\ge n+1$ and an incompatible condition is rejected rather than silently truncated.

## Termination semantics

Termination reasons remain distinct and separately recorded: learned halt or STOP, budget exhaustion, evaluator-determined task completion, and interruption or error. Budget attainment is derived, not independently mutable state, and can hold for either learned termination at the last permitted step or exhaustion. A halt decision establishes neither goal attainment nor solution validity; budget exhaustion neither validates nor invalidates a submitted candidate. No synthetic halt is fabricated beyond a budget, and no prefix is repaired, replaced or selected using evaluator truth.

## Adaptive computation

Adaptive computation allocates variable internal effort to a problem. [MC-11](bounded-halting.md) realizes the reference halt/continue rule over hierarchical reasoning segments; the candidate [MC-14](reinforcement-control.md) studies a learned policy that selects permitted internal operations under declared bounds and objectives. Adaptive computation is investigated, not assumed: effort accounting, quality–effort comparison and controller qualification are defined by the [reasoning efficiency evaluation](../../experiments/evaluation/reasoning-efficiency.md).

The reference ACT protocol already learns reward-based halt control; it does not define the candidate operation-selection policy, which requires its own formulation, admission and empirical qualification.

## PBWM-inspired gating

Prefrontal working-memory maintenance with learned basal-ganglia gating motivates a candidate control function: learned gating of working-memory and retrieval operations ([goal-directed retrieval](../traversal.md#reference-construction-qualification)). The source is O'Reilly and Frank (2006), _Making Working Memory Work_; its PVLV learning account must not be silently replaced by generic temporal-difference learning under a fidelity claim, and the gating function is not identical to binary halting.

Goal-dependent episodic encoding and retrieval through working-memory control additionally motivates the Flexible Prefrontal Control reference computation, a published reference with no mandatory initial implementation ([scientific foundations](../../models/rcmm/formulation.md#scientific-foundations)). These sources motivate complementary computational functions; they establish no integrated model, no interchangeable implementation and no biological identification.

# State and lifecycle

**Specification ID:** `models.hrm-rl.state-lifecycle`  
**Depth:** D2 logical and scientific definition.

This document defines HRM-RL's state categories and lifecycle for the selected investigation. Decision timing and boundary semantics remain open; the state categories below are those any resolution must preserve.

## Reasoning state

Reasoning state comprises the reused high and low carries, the retained problem input, the executed-segment count $K$ and the current decoded solution. It is working computation over one problem, not acquired environmental knowledge. Its law is HRM-ACT's ([MC-10](../../mechanisms/recurrence/hierarchical-recurrence.md)).

## Controller state

Controller state comprises the permitted observation, any declared observation history, learned controller parameters and any policy-internal or sampling state. The observation contains no task truth, semantic graph, evaluator feedback or derivative of the evaluation.

## State initialization

A new problem initializes the reasoning carries from the persistent buffers, resets $K$ and initializes controller state under the declared contract. Controller parameters persist across problems and change only under authorized learning. No prior problem's observation, decision or truth is carried into a new problem unless explicitly declared as permitted state.

## Computational progression

Progress is counted in executed reasoning segments. One segment is one complete hierarchical segment. $K$ advances only on executed segments, never on HALT decisions, route movements or decoder operations; movement length is a separate quantity.

## Computation horizon

A finite explicit segment horizon bounds the episode. Its value and the behaviour at the boundary — submission without further decision, or a last permitted decision — are open. $K$ never exceeds the horizon, and a forced submission at the boundary is recorded with its own termination reason.

## Termination

Termination reasons are learned HALT, horizon exhaustion, and interruption or error. HALT submits the current complete solution without prediction repair or evaluator-guided selection. Termination establishes neither solution validity nor optimality, and a forced submission is distinguishable from learned termination.

## State retention and reset

Reasoning and controller state are reset per problem. Checkpoint restoration requires compatible reasoning-core, controller and configuration context; incompatible mappings are rejected rather than partially restored. Whether any controller state is retained between problems is a declared contract decision, not an implicit carry.

# Interactive access

**Specification ID:** `execution.data.interactive`  
**Depth:** D2 logical and scientific definition.

Interactive access is an optional consumption mode for protocols requiring ongoing action, transition, observation, feedback and termination. The initial Arena, MazeHard, RouteBind and Prospect investigations remain dataset-first, and reinforcement learning need not instantiate an environment object.

## Scientific definition

An interactive adapter declares task-owned observation, action and feedback timing, reset, termination and truncation effects and allowed state changes, and demonstrates equivalence to the task-defined scientific semantics. Method names from an external environment API do not establish that equivalence, and adopting such an API as a software dependency is distinct from adopting its temporal conventions.

## Interaction contract

The adapter presents only information the task permits at each interaction point and returns actions to the task's transition semantics. It may not grant capabilities the dataset-first task does not have, such as query-time environmental acquisition in Prospect, and it may not become a required interface of the task contract.

## Observation exchange

Observations are delivered under the task's availability rules, including cycle structure, action-arrival correspondence and initial-observation handling. A sensor model, if present, is task-owned; the adapter relays its permitted output rather than introducing a new observation law.

## Action exchange

Actions are validated against the task's action domain and directional frame. Invalid or out-of-domain actions are rejected as such, not silently mapped to a neighbouring movement. Physical movement admissibility remains task-owned.

## Feedback exchange

Feedback — reward, termination or auxiliary signal — is delivered with the task's declared meaning and timing. Evaluator truth and reference correctness remain evaluator-side and are never exposed as observation or action input.

## Interaction lifecycle

| Event            | Meaning                                                                                                                           |
| ---------------- | --------------------------------------------------------------------------------------------------------------------------------- |
| Initialization   | Establish the task-owned initial condition; no fabricated prior interaction.                                                      |
| Interaction step | One permitted action applied under the task's transition semantics, yielding the corresponding observation and feedback.          |
| Termination      | The task's declared terminal condition has occurred.                                                                              |
| Truncation       | The interaction ends for an external reason without the terminal condition; it is not completion and must not be reported as one. |

Termination, truncation, completion and interruption are distinct and separately recorded.

## Information availability

Availability follows the task's phase and prediction instants. An interaction adapter must not expose future observations, privileged state or evaluator capabilities that a dataset-first path withholds. Logical colocation does not relax the restriction.

## Configuration contract

Interactive environments have no initial configuration obligation, and no adapter is required for the dataset-first initial scope. When an interactive capability is later required, its configuration is declared with the adapter and its supported task and model variants, and unsupported combinations are rejected before execution.

## Verification

Checks shall verify task-semantic and timing equivalence, including initial-observation handling, action-domain rejection, feedback timing, and the distinction between termination and truncation. No check may accept privileged information or an interactive dependency imposed on a dataset-first task. Executable conformance remains a detailed-design obligation.

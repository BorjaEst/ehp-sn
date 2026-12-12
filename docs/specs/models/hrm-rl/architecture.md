# Computational architecture

**Specification ID:** `models.hrm-rl.architecture`  
**Depth:** D2 logical and scientific definition.

HRM-RL reuses the hierarchical reasoning core and replaces the control decision with a learned policy investigation. The controller observation contract, architecture and inference policy remain open MCFG-04 decisions; this document states the boundary and the constraints that any resolution must satisfy.

## Information inputs and outputs

Inputs are the problem tokens, the reused reasoning core's states and outputs, and the controller's permitted observation of internal representation. Outputs are a sequence of CONTINUE/HALT decisions, the executed reasoning segments, and the submitted categorical solution. The controller receives no task truth, no evaluator feedback and no derivative of the evaluation.

## Computational composition

| Component              | Responsibility                                                                                        |
| ---------------------- | ----------------------------------------------------------------------------------------------------- |
| Reasoning core         | Reuses the compatible HRM-ACT hierarchical computation and categorical head                           |
| Controller observation | Maps permitted internal representation to a control observation, independently of the problem encoder |
| Controller             | Selects CONTINUE or HALT under the declared policy                                                    |
| Segment coordination   | Executes another segment on CONTINUE and submits the current solution on HALT                         |

The exact contracts for observation construction, decision timing, first admissible halt, state effects and submission are open. Dependent composition may be defined before empirical qualification, but reliance on it awaits that qualification.

## Reasoning-core reuse

Reuse is of the compatible reasoning computation and categorical head; it does not authorize changes to the reasoning core's parameter initialization, gradient policy or buffer semantics. Reuse of the MazeHard–HRM binding for HRM-RL is not established. Preserving the reasoning core is a verification obligation ([verification](verification.md#reasoning-core-preservation)).

## Controller observation and representation

The observation shall define the permitted internal representation, its feature or projection or pooling map, any history, the timing at which it becomes available, and its state effects, independently of the problem encoder. A context-dependent or task-specific observation that changes the model's information dependencies changes the formulation and is recorded as such. Whether the reference's rejected movement-index-style observation is adopted is not assumed.

## Controller architecture

Reuse of the two-output control head where compatible is proposed, not selected merely from matching output size. Any alternative architecture requires a declared parameterization, input interpretation and equivalence argument. No architecture, hidden width or pooling scheme is selected here.

## Computation-control actions

The action space is $\{\mathrm{CONTINUE},\mathrm{HALT}\}$. CONTINUE executes another reasoning segment; HALT submits the current categorical solution without prediction repair. Neither action executes an environmental movement. A wider operation space is outside this model's initial investigation.

## Inference policy

Learned adaptive termination is the intended condition. Deterministic or stochastic control selection, tie treatment and the applicable randomness conditions require definition; none is selected here. Evaluation must not let held-out feedback influence decisions.

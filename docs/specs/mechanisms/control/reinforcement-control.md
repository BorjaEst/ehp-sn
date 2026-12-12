# Reinforcement-based computation control

**Specification ID:** `mechanisms.control.reinforcement-control`  
**Depth:** D2 logical and scientific definition.

MC-14 is a **candidate** mechanism: a learned policy selects permitted internal computation operations under declared bounds and model-specific scientific objectives. Operational formulation, independent admission and empirical qualification remain open; this document defines the boundary and the conditions of admission, not a selected algorithm.

## Scientific formulation

The candidate is independent of the consuming model's reasoning architecture, solution representation and evaluation function. The model owns its reasoning computation, candidate representation, controller-observation mapping and permitted state effects; the applicable learning procedure owns execution of the selected controller-learning algorithm. MC-14 neither changes [MC-11](bounded-halting.md) nor inherits its reference ACT algorithm or targets.

The initial investigation is CONTINUE/HALT over iterative reasoning segments. The formulation is not yet selected; no equation, objective or update law is asserted here.

## Control observation contract

A control observation contains only permitted model-derived representations. It never contains task truth, semantic graphs or evaluator feedback. The consuming model defines the observation mapping, its availability and timing; an input adapter and the controller observation are separate responsibilities.

## Internal operation space

The initial operation space is $\{\mathrm{CONTINUE},\mathrm{HALT}\}$ over iterative reasoning segments. CONTINUE executes another internal reasoning segment; HALT submits the current candidate. Neither operation executes an environmental movement. A wider operation space — retrieval, working-state update, simulation, strategy revision — is permitted only where the consuming model declares the operation's meaning and state effects.

## Controller computation

Any proposed controller computation (policy form, observation encoding, output parameterization) is part of an investigation. Naming a controller, reward or policy-gradient method selects no admitted mechanism and no learning procedure.

## Objective and feedback contract

The model-specific scientific objective and its feedback are declared with the investigation. Feedback is authorized training signal; independent evaluation truth remains evaluator-side and never reaches the controller. Reward-based route or computation-quality learning must not admit predicted observations or routes into acquired memory.

## Computation horizon

Any horizon or budget is declared by the consuming model. For RCMM the segment budget $B$ counts executed reasoning segments and is independent of candidate length ([computation budgets](../control/foundations.md#computation-budgets)). The controller neither infers nor defines the budget.

## Controller learning compatibility

HRM-RL is the initial model investigating this mechanism within `adaptive-computation` (MCFG-04). RCMM use requires scientific compatibility (MCFG-05) and successful computation-control qualification; the reference ACT protocol of HRM-ACT is not a component of either integration. A shared logit operation may be reused; distinct control semantics may not be merged ([reuse decisions](../contract.md#scientific-equivalence-and-reuse)).

## State and permitted effects

Controller state is transient or learned according to the investigation. Decisions affect internal computation and candidate submission only; they may not write environmental memory, move in the environment or read evaluator truth. Shared tensors with the reasoning model take the stricter permission.

## Configuration contract

No configuration contract is selected. A configuration can be declared only after the operational formulation is adopted; until then, missing formulation is a scientific gap rather than an implementation choice.

## Admission and qualification

Admission requires an operational scientific formulation, a declared observation and operation space, an objective and feedback contract, a learning procedure, and evidence of independent scientific meaning. Reusable allocation is conditional on independent admission under the [mechanism contract](../contract.md#admission-and-qualification). Empirical qualification is defined by the investigation's evaluation protocol ([reasoning-efficiency evaluation](../../experiments/evaluation/reasoning-efficiency.md)); no qualification result exists.

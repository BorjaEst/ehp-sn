# Cognitive control

**Specification ID:** `models.rcmm.control`  
**Depth:** D2 logical and scientific definition.

RCMM control decides whether reasoning continues or the current candidate is submitted. The mechanism is the candidate [MC-14](../../mechanisms/control/reinforcement-control.md); its observation mapping, architecture and learning remain open, and reliance on it in the integrated model is gated by computation-control qualification.

## Reinforcement-based computation control

A controller observes permitted model-derived representation $s_k$ after a segment and selects CONTINUE or HALT. CONTINUE executes another internal reasoning segment; HALT submits the current candidate. Neither action executes a route in the environment, admits memory or reads evaluation. The controller's scientific objective is the quality–effort trade-off; the operational formulation, reward mapping, credit assignment and learning algorithm remain open decisions of the `adaptive-computation` and `prospective-reasoning` investigations.

The controller does not define the reasoning architecture, the candidate representation or the evaluation function, and it does not inherit reference ACT targets or exploration rules.

## Controller observation mapping

$s_k$ contains only permitted internal representations derived from transient reasoning, retrieval and the candidate; it never contains task truth, semantic graphs or evaluator feedback. The mapping from working computation to controller observation — features, projection or pooling, history and timing — is an open MCFG-05 decision and is independent of the input adapter. The rejected movement-index observation of the historical baseline is not automatically adopted.

## Controller architecture and compatibility

Controller architecture, output parameterization, initialization, tie treatment and randomness require definition. Any reuse of a compatible control head is proposed, not selected from matching output size. Compatibility with MCFG-04 means preserved observation semantics and decision effects, not copied weights; trained HRM-RL parameters are not imported by implication.

## Internal control actions

The action space is $\{\mathrm{CONTINUE},\mathrm{HALT}\}$. CONTINUE executes one complete reasoning segment and increments the executed-segment count. HALT submits the current candidate without another segment. Neither action is an environmental movement, and neither creates a task-completion callback: task completion is determined by the evaluator after submission.

## Reasoning budget

An explicit positive integer $B$ counting executed reasoning segments is required, with no numerical default. Immediate HALT uses zero segments; at $B=1$ one CONTINUE uses one segment regardless of candidate length. At $K=B$ the current candidate is submitted as budget exhausted without a further decision or synthetic HALT. $K$ counts executed segments, never HALT decisions or candidate movements; no structural identity between $K$ and the candidate movement count $N$ is implied by the budget.

## Candidate submission and termination

Learned HALT, budget exhaustion, interruption and error are recorded as distinct termination reasons. A submitted candidate is assessed by the task only after submission; it is never repaired, replaced or selected using evaluator truth. HALT is not proof of goal attainment and exhaustion does not itself invalidate the candidate. The proposed controller objective and its cost term are defined as proposals in [learning](learning.md#computation-controller-learning) and the [prospective-reasoning investigation](../../experiments/prospective-reasoning.md); no cost value or success threshold is selected here.

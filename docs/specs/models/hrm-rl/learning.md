# Learning

**Specification ID:** `models.hrm-rl.learning`  
**Depth:** D2 logical and scientific definition.

HRM-RL controller learning is an open scientific contract. This document records the proposed objective and the decisions that remain unresolved; it selects neither an algorithm nor numerical values.

## Computation-controller learning

A proposed finite-horizon formulation runs one problem per episode. After segment $k$ the controller observes permitted internal representation $s_k$ and chooses CONTINUE or HALT; CONTINUE executes another reasoning segment, HALT submits the current categorical solution without prediction repair. A finite explicit segment horizon bounds computation independently of learned stopping.

The learning algorithm, estimator and targets, credit assignment, decision timing, first admissible halt and forced-horizon submission remain open. LP-05 cannot execute a guessed algorithm or reuse the superseded grid-policy estimator. The applicable reinforcement formulation, return and value estimation belong to the [reinforcement learning procedure](../../learning/rl.md).

## Controller learning objective

The candidate objective is

$$
\max_\phi\;\mathbb E_{\pi_\phi}\left[J(\hat y_K;q)-cK\right],
$$

where $K$ is the number of executed reasoning segments — not route length and not controller decisions — and $c$ is a proposed per-segment cost. Neither $c$ nor the horizon inherits an implicit default of 16. Empirical acceptance margins are not selected.

## Reward and computation cost

The reward term is task scientific quality. $J$ is not defined on every submitted mask; a total training reward must be selected rather than silently assigning $J=0$ to unevaluable outputs. The terminal reward on invalid or unevaluable outputs, the cost units and domain, and the relation between cost and any measured effort are open. No cost value, no reward shaping and no numerical success threshold is selected here. Reasoning effort and solution quality are independent quantities and are reported separately ([reasoning efficiency](../../experiments/evaluation/reasoning-efficiency.md)).

## Temporal credit assignment

Credit is assigned to internal CONTINUE/HALT decisions over the episode's segments. The estimator, target construction, discounting and treatment of the finite horizon remain open. The controller does not inherit the reference ACT target lookahead; that lookahead is an HRM-ACT mechanism, not a general control target.

## Parameter-update scope

Controller-only training with a pretrained core, embeddings, buffers and solution head frozen is recommended; the final scope is open. Shared tensors take the stricter frozen permission. The authorized update set, frozen set and any joint-learning alternative must be declared before execution, with credit and gradient paths for each.

## Learning coordination

No derivative or evaluator truth may enter controller observations or held-out decisions. Test feedback cannot train, tune, stop or select the policy. Controller sampling, if selected, defines its own repetition units and nested uncertainty. Optimizer execution, batching, budgets and checkpoint rules remain governed by [learning execution](../../learning/execution.md).

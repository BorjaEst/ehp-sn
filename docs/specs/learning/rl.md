# Reinforcement learning

**Specification ID:** `learning.rl`  
**Depth:** D2 logical and scientific definition.

Reinforcement learning optimizes expected return from model-selected solutions or decisions using authorized feedback. The task owns validity and quality semantics; the learning procedure realizes the declared reward, estimator and update rule. No algorithm, reward or cost value is selected by this document.

## Scientific definition

Supervised learning uses reference-target feedback in its objective. Reinforcement learning need not supply a reference solution as a learning target: an evaluator may use privileged reference structures internally without exposing them as targets or as policy inputs. Reference-free policy supervision does not imply a reference-free evaluator.

**Local requirement — Learning-paradigm independence:** Dataset-based execution shall permit reference-target supervision to be disconnected while retaining task evaluation for authorized reward computation. Switching learning procedure shall preserve the task's problem, output and validity semantics and its information restrictions. A pure reinforcement protocol shall identify the generated decisions, reward source and permitted feedback path; a hybrid protocol shall additionally identify any active reference-target or auxiliary supervision. Support remains conditional on compatible model computation rather than requiring every model to support every procedure unchanged.

**Stable clauses:** `Learning-paradigm independence.a` — disconnectable reference supervision; `.b` — preserved task and access semantics; `.c` — declared decisions, reward and feedback including hybrid supervision.

## Decision-process formulation

A decision-process formulation declares state, action, transition and termination. State is the information available to the decision-maker, not hidden task truth; action is a permitted decision; transition describes the effect of a decision; termination defines when the episode ends. A complete answer treated as one action with one reward is a contextual bandit; sequential internal reasoning requires declared state or sufficient history, transitions, stopping and credit assignment. Neither implies physical route execution.

## Reward semantics

A reward specification authorizes transformations of identified assessments into learning feedback. It declares the recipient and phase, invocation conditions, admissible information, invalid or missing-assessment treatment and cost conventions. Undefined or incompatible quality cannot silently become zero.

For applicable task-defined quality $J(\tau;q)$, final-solution feedback may use $r=J(\tau;q)$. A separately selected iterative procedure may use $r_k=J(\tau_k;q)-J(\tau_{k-1};q)-c_k$, declaring initial quality, cost units, timing and stopping conditions. These are illustrative transformations, not selected rewards; the bounded computation-control direction is authorized but its reward and cost contract remains open.

**Local requirement — Solution and reasoning objectives:** A selected learning investigation shall distinguish route validity, route quality and reasoning cost and declare their priority or tradeoff. An efficiency benefit shall not silently redefine an invalid answer as an acceptable solution.

**Stable clauses:** `Solution and reasoning objectives.a` — declared quality and cost tradeoff; `.b` — invalidity not overridden by efficiency.

A scalar illustration is $R_{\mathrm{total}}=R_{\mathrm{route}}-\lambda C_{\mathrm{reasoning}}$, with nonnegative cost and calibrated $\lambda\ge0$ in compatible units. Excessive penalties can favour an invalid fast answer over a valid one; constrained, lexicographic or calibrated alternatives require explicit assessment. No universal scalar reward or control-learning algorithm is selected.

**Selected — Initial efficiency assessment:** Report route quality and computational effort separately. A declared segment count $C_{\mathrm{reasoning}}=K$ can compare runs using the same segment computation; counts across architectures require justified equivalence or additional elapsed-time, energy or memory measurements. A model may halt with an invalid answer or reach its computation limit with an optimal one. The scientific score does not by itself solve credit assignment, operation selection or adaptive stopping.

## Return and learning objectives

A return aggregates reward over an episode; a discount factor $0\le\gamma\le1$ weights later reward. A complete-solution objective may maximize expected task quality over sampled complete answers,

$$
\max_\theta\;\mathbb E_{q\sim\mathcal D,\;\tau\sim\pi_\theta(\cdot\mid E_q,q)}[J(\tau;q)],
$$

where $E_q$ is permitted evidence and the reward is defined on the task's evaluation domain. The support comprises complete interpretable answers, including invalid ones; malformed or missing answers require a declared total learning reward, and dropping such samples changes the objective. This illustration selects no algorithm.

## Policy and value estimation

A policy selects decisions; a state-value estimate predicts expected return from a state; an action-value estimate predicts expected return from an action in a state. A learned value estimate is not access to current oracle truth: its training and query-time inputs must still satisfy the task's information rules. Value estimation requires a declared approximator, target construction and update rule.

## Temporal-difference learning

For a declared scalar quality $J_k$ of the candidate after internal step $k$, nonnegative cost $c_k$ in compatible reward units and reward $r_k$, a possible learning signal is

$$
r_k=J_k-J_{k-1}-c_k,\qquad k\ge1.
$$

For a declared Markov control state $s_k$ — or an explicitly modeled sufficient history or belief state — value estimate $V$ and discount $\gamma$, a temporal-difference residual for the transition $s_k\to s_{k+1}$ is $\delta_k=r_{k+1}+\gamma V(s_{k+1})-V(s_k)$. Bootstrapping means the target uses an estimate rather than only realized reward. The illustration is not a claim that the control state is fully observable or Markov in every model; terminal and bootstrap treatment, scale, cost, horizon and credit assignment require separate definition before adoption.

With zero cost and $\gamma=1$ the sum of quality increments telescopes to $J_K-J_0$ over a finite trace; with discounting or action-dependent costs that observation does not establish policy invariance. If invariance to a base reward is required, the conditions of Ng, Harada and Russell (1999) apply, including shaping of the form $\gamma\Phi(s_{k+1})-\Phi(s_k)$ and applicable terminal and boundedness conditions. Computational costs may intentionally change the objective and cannot be called harmless shaping without justification.

## Feedback regimes

| Regime                                           | Source of decisions and feedback                                                                                         |
| ------------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------ |
| Supervised learning                              | Problems with reference targets used by the objective.                                                                   |
| Offline reinforcement learning                   | Previously collected, fixed decision and reward trajectories used for learning.                                          |
| Reinforcement learning with verifiable rewards   | Fixed or generated problems with newly sampled solutions and algorithmically computed rewards under a declared verifier. |
| Interactive environmental reinforcement learning | New decisions cause external environmental transitions and associated observations and rewards.                          |

Static problems do not establish offline reinforcement learning: fresh solution or cognitive-trajectory sampling with computed rewards differs from fixed logged action–reward learning. Verifiable-reward learning is a candidate only with algorithmically verifiable declared rewards; it selects no algorithm and proves no scientific adequacy. Internal computation feedback — reward on internal operations — does not imply physical exploration.

## Complete-solution learning

Treating a complete answer as one action with one task-quality reward is a contextual bandit. A different valid shortest route remains acceptable under the task's conditions. Arena retains its own prediction semantics; adopting reward-based learning does not convert it into a route task or select an Arena reward.

## Sequential decision learning

Sequential internal decision learning requires declared state or history, transitions, stopping and credit assignment. The revised HRM-RL investigation targets internal CONTINUE/HALT decisions; it neither executes environmental movements nor inherits the reference ACT reward, lookahead or exploration as its algorithm ([HRM-RL learning](../models/hrm-rl/learning.md)). Whole-core cognitive reinforcement learning remains a separate investigation.

## Offline reinforcement learning

Offline learning uses fixed previously collected decision and reward trajectories. It requires declared coverage, reward provenance and update semantics, and it does not authorize interactive environmental access. Acquisition replay in Prospect is not offline reinforcement learning: it advances over already acquired facts without fresh environment calls or model-controlled actions.

## Solution quality and reasoning cost

Nonrouting investigations use their task-defined metrics; routing investigations report coverage, validity, optimality, conditional route quality and effort separately. Reasoning effort and candidate or route length are independent quantities and are never structurally identified. Invalidity is not overridden by efficiency, and efficiency is not inferred from a single quality measure.

## Information availability

**Local requirement — Cognitive-control feedback access:** If learning uses task-derived candidate correctness, quality increments or oracle-based rewards, their availability shall be declared by phase. Such privileged signals shall be withheld during independent prospective evaluation, including indirect access through stopping, diagnostics or strategy selection. A learned permitted value estimate is not access to current oracle truth; its training and query-time inputs must still satisfy the task. Halt, continue or retrieval decisions during evaluation must operate without those privileged signals.

**Stable clauses:** `Cognitive-control feedback access.a` — declared training feedback access; `.b` — no privileged prospective evaluation or control feedback.

## Configuration responsibilities

The estimator, policy or value parameterization, discount, terminal and bootstrap treatment, cost units, reward transformation, batch and trajectory construction, optimizer and update scope are declared by the selected procedure. None has an implicit default. The revised computation-control profile has no selected configuration; an unselected algorithm cannot be supplied as a default ([HRM-RL configuration](../models/hrm-rl/configuration.md)).

## Verification

Verification shall establish that reference supervision is genuinely disconnected where claimed, that rewards derive only from authorized assessment, that evaluator truth is absent from policy inputs and held-out decisions, that terminal and truncation treatment is declared, and that validity, quality and effort are reported separately. Algorithm-specific conformance cannot be verified before an algorithm is selected.

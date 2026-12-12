# Bounded halt/continue control

**Specification ID:** `mechanisms.control.bounded-halting`  
**Depth:** D2 logical and scientific definition.

MC-11 owns the bounded halt/continue decision over reasoning segments: given finite halt/continue logits, the current segment count and a configured maximum, it decides whether another segment executes. It does not define correctness reward, target lookahead or scientific task completion.

## Scientific formulation

Let $u_k^h,u_k^c$ be the two logits from the designated high-state token at segment $k$. For segment index $1\le k\le M_{\max}$, the training decision is

$$
\operatorname{halt}\iff k\ge M_{\max}\ \lor\ \bigl(k\ge m_{\min}\ \land\ u_k^h>u_k^c\bigr).
$$

The comparison is strict: ties continue unless the maximum budget forces halt.

## Information inputs and outputs

Inputs are the current segment count, finite halt/continue logits and the configured maximum (plus exploration settings in exploratory training). The output is a discrete halt/continue decision and its reason. The mechanism owns neither the observation construction that produces the logits nor the learning that shapes them.

## Halt/continue decision rule

The rule compares the two logits subject to an exploratory minimum and a hard maximum. The maximum forces termination independently of the learned comparison. A halt decision establishes neither correctness nor goal attainment.

## Training-time exploration

Exploratory training additionally requires a finite $\varepsilon\in[0,1]$, without an implicit default. Each training wrapper invocation supplies the current segment count and finite logits and realizes its exploratory minimum: for $M_{\max}\ge2$, with probability $\varepsilon$ draw $m_{\min}$ uniformly from $\{2,\ldots,M_{\max}\}$, otherwise $m_{\min}=1$ (no extra minimum). For $M_{\max}=1$ the method terminates after the first segment without exploration sampling. The released MazeHard values $M_{\max}=16$ and $\varepsilon=0.1$ are reference-profile selections only. Exploration uses experiment-coordinated randomness, and its realized condition is execution information, not a learned parameter.

## Computation bounds

$M_{\max}$ is a positive integer requiring no mechanism default. The maximum bounds continuation independently of the internal cycle count $N$ within a segment. For $M_{\max}=1$ a continue-target loss is omitted by the learning profile; the mechanism itself only terminates after one segment. Reference evaluation executes exactly the maximum segment budget.

## Evaluation-mode behavior

Reference evaluation disables exploration and learned early stopping, preserves parameters and runs every problem to $M_{\max}$. A shorter adaptive policy is a separately declared extension. Suppressing early stopping does not constitute a scientific claim about the learned policy's quality.

## Configuration contract

| Setting                               | Domain and presence                                                      |
| ------------------------------------- | ------------------------------------------------------------------------ |
| Maximum segment count $M_{\max}$      | Required positive integer; no mechanism default                          |
| Exploration probability $\varepsilon$ | Finite in $[0,1]$; required for exploratory training, inactive otherwise |

Missing required settings, inadmissible budgets, probabilities, counts or logits and incompatible invocation conditions prevent dependent execution and identify the violated condition. Exploration settings are inactive outside exploratory training and are rejected as supplied settings there. Randomness conditions are supplied and recorded by the experiment.

## Verification

Acceptance covers strict comparison, ties, enforced minima, single-segment execution, forced termination and maximum-budget evaluation. Q-value learning, target lookahead, correctness rewards and task completion are outside MC-11 and are owned by [HRM learning](../../models/hrm-act/learning.md). Executed control-behavior verification remains an engineering obligation ([engineering verification](../../foundations/verification.md)).

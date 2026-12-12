# Prospective route reasoning

**Specification ID:** `experiments.prospective-reasoning`  
**Depth:** D2 logical and scientific definition.

This investigation asks whether acquired environmental knowledge can support the construction of novel optimal routes without additional environmental exploration. It is a scientific extension, not a reproduction of a published result.

## Research question

Can acquired environmental knowledge support the construction of novel optimal routes without additional environmental exploration? The investigation studies RCMM on Prospect under the selected initial formulation, with independent evidence, novelty and memory-dependence controls.

## Scientific targets

- **Prospective reasoning.** The model returns a valid or optimal route from retained knowledge without additional environmental acquisition.
- **Compositional route novelty.** Every optimal route of an eligible query lacks an equivalent or conservatively excluded reverse exposure ([exposure](evaluation/prospect-compositional-exposure.md)).
- **Acquired-memory dependence.** Controlled comparisons attribute performance to acquired environmental relationships rather than fixed action policies, complete-route retrieval or privileged inputs.

These assessments do not infer one another and predict no empirical success.

## Investigation composition

The model is RCMM under the selected initial formulation; the task is Prospect; the binding is the acquisition-grounded profile; learning comprises LP-07 acquisition and open reasoning/control contracts; evaluation submits a complete revisable candidate for independent task assessment. RouteBind is no prerequisite. The decoder exchange and corrected learning contracts remain open.

## Experimental conditions

- **Prior-learning conditions.** Declared prior learning and exposure, accounted for in novelty judgments.
- **Environmental acquisition.** LP-07 consumes a finite identified actual history under frozen parameters; completion is consumption of that history.
- **Evidence sufficiency.** The task's evidence-sufficiency condition for a common optimal answer holds for each query.
- **Compositional exposure.** Prior, acquisition and earlier-query exposure is accounted for under the declared continuity regime.
- **Independent queries.** Prescribed acquired state is restored and previous-query learning or carryover is prevented; cumulative regimes are separate conditions.

## Comparison design

The design includes an intact-memory condition, counterbalanced environmental realizations requiring different optimal spatial answers under familiar semantics, action and history-only controls, and, where scientifically compatible, memory removal and compatible restoration. At least two environments with incompatible optimal action sets remain required. Opposite-direction answers illustrate environmental dependence but establish neither novelty nor memory use alone.

## Evaluation protocol

- **Route validity and optimality.** Task-owned, assessed after submission; empty-route semantics follow the task's initially-satisfied goal interpretation.
- **Independent novel-route evidence.** Exposure matches, symmetry choices and eligibility judgments are recorded for each investigation rather than assumed.
- **Memory-dependence evidence.** Interventions state their actual scientific effects; an ablation that removes required query inputs does not isolate memory contribution.
- **Reasoning effort.** Executed reasoning segments are recorded separately from candidate movement count and measured computation.

## Investigation configuration

The investigation configuration selects the RCMM formulation, the Prospect variant, the acquisition-grounded binding and LP-07 with its declared history. Reasoning and controller learning, candidate decoding and the reasoning budget remain to be selected; missing scientific semantics are not filled by configuration.

## Cognitive-control integration

A proposed integration uses candidate [MC-14](../mechanisms/control/reinforcement-control.md) with the corrected iterative formulation, not a whole HRM model. The dependent composition may be defined and reviewed before HRM-RL execution, but MCFG-04's unresolved contract prevents finalizing controller architecture or learning, and successful computation-control qualification gates reliance on it. A candidate Prospect total reward is the task's scientific $J$ on valid routes, including 1 for a valid optimal empty route, with explicitly proposed zero reward for invalid or unevaluable submissions; this does not extend the domain of scientific $J$ or erase coverage and admissibility failures. The proposed objective is

$$
\max_\phi\;\mathbb E_{\pi_\phi}\left[R_{\mathrm{task}}(\hat\tau_K)-cK\right],\qquad c\ge0,
$$

with finite explicitly declared $c\ge0$ and $K$ the executed internal reasoning segments, not route movements or control decisions. Zero and positive cost are explicit experimental conditions. Task reward, $cK$, quality, $K$, $N$ and measured computation are reported separately, and no structural identity between $K$ and $N$ is permitted. A controller-only condition freezes the representation and reasoning and preserves acquired knowledge; reasoning-learning and combined-learning conditions require their own credit and update contracts. No oracle prefix selection, repair or test feedback is permitted.

## Readiness and limitations

The investigation is defined but not executable end to end: decoder semantics, corrected reasoning and controller learning, reward mapping, budgets and exact acceptance criteria remain open. Controller reliance is gated by qualification. No empirical result, numerical threshold or RCMM performance claim is asserted.

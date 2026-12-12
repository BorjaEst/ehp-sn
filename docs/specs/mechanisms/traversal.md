# Spatial traversal computation

**Specification ID:** `mechanisms.traversal`  
**Depth:** D2 logical and scientific definition.

Spatial traversal is a candidate family of reusable computational responsibilities: uniform sampling from supplied eligible movements, assessment of interpreted routes under supplied spatial and applicable semantic constraints, and cost or quality comparison under a declared objective. These are computational responsibilities, not new mechanism admissions or a mandated decomposition. Tasks retain movement policy, criterion selection, evidence sufficiency and information permissions.

## Computational scope

The family covers four responsibilities that may be composed or implemented separately: trajectory generation, spatial route assessment, categorical progression assessment and semantic-constrained joint assessment, with route costing and comparison. Unit length can be a subordinate operation; joint assessment can compose checks. Reusable evaluation grants no model access to task truth.

## Trajectory generation

Uniform sampling from supplied eligible movements is a candidate reusable operation: given an enumerated eligible set, it returns one movement under declared randomness ([Arena](../tasks/arena.md), [Prospect](../tasks/prospect.md)). Eligibility itself is task-owned; the operation neither infers nor relaxes it. Arena trajectory generation and Prospect movement sampling remain governed by their task specifications ([Arena](../tasks/arena.md), [Prospect](../tasks/prospect.md)).

## Spatial route computation

A reusable spatial assessment interprets a supplied route against a supplied structure: position membership, movement admissibility and overall spatial route validity, with route length as a separate measured quantity. Each check is a distinct responsibility with its own preconditions; composing them into one joint check does not make them equivalent operations. The spatial structure and its interpretation are supplied by the task; the computation does not decide applicability.

## Categorical progression computation

Categorical progression is assessed against task-owned semantic conditions: whether an interpreted transition is admissible, whether it advances a declared categorical condition, and whether a route satisfies the task's progression requirements. Conflicting labels for admissibility and chosen advancement are task-owned distinctions and must not collapse into one predicate ([RCMM scientific foundations](../models/rcmm/formulation.md#scientific-foundations)).

## Semantic-constrained route computation

A joint route assessment composes spatial validity with semantic constraints and reports the combined result with the contributing checks identified. The composition does not establish that a route is optimal, and it does not select or repair a submitted route. Semantic admissibility, dependencies, optional advancement and completion remain owned by the task that declares them ([Prospect](../tasks/prospect.md#route-validity-and-completion)).

## Route cost and optimality comparison

Route cost is measured under a declared objective; a reusable comparison reports whether one declared candidate is at least as good as another under that objective. A comparison presupposes that both candidates were assessed under compatible spatial, semantic and completion conditions. Comparisons do not establish reproduction or validity by themselves.

## Reference-construction qualification

Constructing constrained reference solutions — for example a reference route under spatial and semantic constraints — requires separate qualification and does not select a solver. A task that supplies reference routes owns their scientific meaning, evidence sufficiency and dataset-generation policy; a reusable construction operation must be assessed against that objective before any claim that its output is a valid reference. Search, graph and product-state constructions are scientific instruments, not mandatory neural mechanisms ([reasoning mechanisms](../models/rcmm/reasoning.md#learned-semantic-reasoning)).

## Verification and reuse boundaries

Reuse of any traversal responsibility requires the compatibility and equivalence evidence of the [mechanism contract](contract.md#scientific-equivalence-and-reuse); a shared family name establishes nothing. Assessment cases must distinguish spatial validity from semantic admissibility, route length from computation cost, and a valid from an optimal route. No solver, heuristic or numerical tolerance is selected here; implementation and numerical conformance remain detailed-design obligations ([engineering verification](../foundations/verification.md)).

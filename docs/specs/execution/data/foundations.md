# Consumption foundations

**Specification ID:** `execution.data.foundations`  
**Depth:** D2 logical and scientific definition.

Data consumption governs access, selection, organization, delivery and continuity of scientific information while preserving its identities, references and availability. It is complementary to task–model binding, not a stage of a prescribed runtime pipeline.

## Scientific definition

Structured and episodic datasets instantiate the information contracts with task-defined problems, reference data, context and provenance. Tasks own record meaning and correctness; consumption owns organization and loading. The same permitted instances may support supervised, reinforcement or hybrid learning, and evaluator references need not become learning targets. Initial investigations are dataset-first: evaluation consumes prepared artifacts and needs no simulator.

## Consumption contract

Access declarations identify recipient (model or binding, learner, evaluator, reporting), phase or prediction instant, scope and allowed use. Reachability is not authorization, and replay cannot promote evaluator information to query input. Each yielded record retains sequence and boundary context sufficient to detect omission, duplication, unsupported ordering and padding-as-evidence, including after worker, shard or batch transformations.

The consumption contract preserves task ordering and separates replay chunking from gradient truncation. Choosing a loader establishes neither partition integrity, exposure accounting nor temporal continuity.

## Information access and delivery

Bindings project authorized inputs; learners receive authorized supervision and feedback; evaluators resolve privileged truth. Missing reference resolution never silently regenerates resources, and physical colocation in cooperative execution does not relax the logical access restriction. A consumer receives information through its declared contract rather than through knowledge of the producer.

## Scientific identity preservation

Dataset identity resolves membership or selection and the formulation it instantiates. Each problem resolves scoped identity, context and resources, initial conditions, objective, constraints and reference roles. Distinct partitions alone do not prove independence. Row order and batch offsets are not universal problem identities: shuffling, filtering and batching preserve identity and correspondence, and a shuffled record remains the same scientific object.

## Information availability

Availability is defined by phase and prediction instant. A prediction view contains the permitted history and current evidence but not the withheld target; corrected reconstruction and its memory write become available only after the target observation exists. Final-result availability, task completion, termination and truncation remain distinct meanings and are not inferred from one another.

## Producer-independent consumption

A consumer depends on the declared information contract, not on undocumented producer knowledge. Existing compatible artifacts may replace regeneration. An implicit dependency on producer internals, an undeclared interpretation or a missing interpretation context blocks the dependent claim rather than being recovered by convention.

## Consumption composition

Consumption uses the preferred dataset and loader facilities of the common computational foundation, with task-specific bindings rather than a universal data interface. Loader configuration — sampler replacement, worker replication, padding, shuffling and dropped records — shall preserve declared partitions, exposure, temporal order and scientific aggregation populations. Stateful sequences require a justified allocation that does not split or interleave environmental histories incompatibly. Replay chunk lengths remain independent of gradient-window lengths and may not alter initial-observation applicability or target timing. Worker counts, pinned memory and prefetching are execution infrastructure, not independent scientific parameters, and remain constrained by scientific ordering, membership, visibility and continuity.

## Configuration responsibilities

| Setting                   | Domain and presence                                                             | Constraints                                                                          |
| ------------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| Dataset selection         | Valid dataset reference; required                                               | Compatible with the selected task and formulation                                    |
| Membership selection      | Declared partition or admissible subset; required                               | Preserve scoped identities and grouping                                              |
| Batch size                | Positive integer; required for batched consumption                              | Count independent problems or compatible histories, not arbitrary temporal fragments |
| Ordering policy           | Sequential or randomized admissible units; required                             | Preserve scientific temporal order within histories                                  |
| Replay chunk length       | Positive integer of sequential movements; conditional on chunked replay         | Preserve history, target alignment and boundary correspondence                       |
| Incomplete-batch handling | Retain or explicitly exclude; required where incomplete batches arise           | Exclusion requires experimental permission and recorded affected membership          |
| Sampling randomness       | Declared experiment-coordinated random source; required for stochastic ordering | Preserve selection, exposure and reproducibility conditions                          |

Missing required settings, unsupported ordering or exclusion and incompatible datasets or memberships reject dependent consumption rather than silently selecting defaults or changing the assessment population.

## Compatibility and verification

Selected learning profiles that retain all authorized samples and use actual-cardinality and remainder semantics are not overridden by generic consumer exclusion; reference-compatible window, batch and slot profiles retain their own semantics. A finite budget may end a partial traversal with its unconsumed suffix recorded, but that is not a completed pass or a silently excluded dataset member.

Verification shall inspect that declared partitions, exposure, order and aggregation populations survive loader transformations; that no target is available at the prediction instant; and that missing interpretation context blocks rather than degrades the claim. Concrete syntax and executable loader validation remain detailed-design obligations ([engineering verification](../../foundations/verification.md)).

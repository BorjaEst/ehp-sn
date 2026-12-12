# Structured consumption

**Specification ID:** `execution.data.structured`  
**Depth:** D2 logical and scientific definition.

Structured consumption selects, indexes, samples, batches and collates task-defined problems while preserving their scientific identity. Record meaning remains task-owned; this document owns organization and loading.

## Scientific definition

Structured datasets instantiate the information contracts with task-defined problems, references, context and provenance. Native Python records and collections, Arrow tables or NumPy arrays carry values where sufficient, graph structures carry topology and the common loader facilities supply access. No universal schema and no repeated materialization of shared context in every record is required.

## Information selection

Selection identifies the dataset, its formulation and the admissible membership for the phase. Membership selection preserves scoped identities and grouping; a subset is not a new scientific dataset, and selection cannot silently change the assessment population. Incomplete-batch handling is explicit: exclusion requires experimental permission and recorded affected membership.

## Dataset indexing

Indexing retrieves a problem by its scoped identity, not by file position or batch offset. Re-indexing, sharding or shuffling preserves identity and correspondence, and missing reference resolution never silently regenerates a resource.

## Sampling

Sampling is governed by selection, ordering and multiplicity:

| Concern             | Meaning                                                                                                                     |
| ------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Sample selection    | Which admissible units enter consumption; constrained by membership and phase permissions.                                  |
| Sample ordering     | Sequential or randomized over admissible independent units; scientific temporal order within a history is never randomized. |
| Sample multiplicity | How often a unit is consumed; repeated exposure is recorded and must preserve declared membership and grouping.             |

Stochastic ordering requires a declared experiment-coordinated random source. Row order is not a universal problem identity, and a randomized unit that belongs to a history is ordered within that history by the history's rules, not by the sampler.

## Batching

Batch membership and cardinality are scientific: the batch size counts independent problems or compatible histories, not arbitrary temporal fragments. Only streams with equal effective sequence lengths may share a sequential batch, and an unmatched shorter group is processed separately rather than extended with duplicated or padded targets. Actual batch cardinality, not a configured maximum, is used in aggregation.

## Information collation

Collation assembles per-problem values for delivery without altering their meaning. Shared context may be referenced rather than copied, and derived or cached values must invalidate when their source context changes. Padding is not evidence: an added element is not an observation, movement or target.

## Identity and reference preservation

Every delivered record retains its scoped identity, dataset identity, provenance and reference availability. Shuffling, filtering and batching preserve these; a collated batch is a delivery structure, not a new scientific entity. Evaluator-only references never enter a model-facing batch field.

## Configuration contract

The dataset selection, membership selection, batch size, ordering policy, replay chunk length where applicable, incomplete-batch handling and sampling randomness of the [consumption contract](foundations.md#configuration-responsibilities) apply. Batch size, ordering or exclusion unsupported by the selected learning profile rejects the composition. Loader infrastructure settings are not scientific configuration.

## Verification

Checks shall verify that membership and grouping survive sampling and batching; that scientific order within histories is preserved; that actual cardinality drives aggregation; that padding is distinguishable from real content; that identity and provenance survive transformation; and that target or evaluator fields are absent from model-facing delivery. Executable loader validation remains a detailed-design obligation.

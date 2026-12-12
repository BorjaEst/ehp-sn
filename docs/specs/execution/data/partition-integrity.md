# Partition integrity

**Specification ID:** `execution.data.partition-integrity`  
**Depth:** D2 logical and scientific definition.

Partition integrity preserves declared membership, grouping and information separation wherever partition constraints apply. It is cross-cutting across structured, episodic and interactive consumption, not a consumption mode. Tasks own task-specific grouping and independence constraints; experiments own partition selection; consumption preserves and enforces them.

## Scientific definition

**REQ-0007 — Partition integrity:** Where partition constraints apply, dataset representations, loaders and interactive sampling shall preserve declared membership and grouping, maintaining the intended separation of learning and evaluation information. Information visibility follows the access rules of the [consumption foundations](foundations.md#information-access-and-delivery).

**Stable clauses:** `REQ-0007.a` — preserved declared membership and grouping where applicable; `REQ-0007.b` — maintained intended learning/evaluation information separation.

Training, development and evaluation are possible population roles, not a mandatory three-way split. The meaningful grouping unit is task-dependent; per-record random splitting is not assumed sufficient.

## Partition membership

Membership identifies which records or admissible selections belong to a declared condition. Membership identities and lineage are preserved; a partition is distinguished by its declared condition, not by name alone. Membership declared at the task or experiment level cannot be silently changed by a loader, sampler or batch policy.

## Scientific grouping and independence

Candidate grouping units include environment realizations, trajectories or episodes, query families and semantic structures where the task permits variation. The task and hypothesis determine which are scientifically relevant. RouteBind's fixed semantic graph across partitions is intentional, whereas accidental reuse of spatial environments could invalidate a claimed new-environment comparison. Prospect queries sharing an acquisition history must be considered together when establishing independence, because a record-level split cannot by itself control query continuity.

Distinct partitions alone do not prove independence; an explicit independence constraint declares the scientific separation the experiment claims.

## Sampling restrictions

Randomization may reorder only task-admissible independent units. It may not shuffle movements within a history, break a declared continuation, or move a grouped example into another partition. Split ratios and random seeds are experiment-owned only when partitions are generated.

## Exposure accounting

Exposure is counted at the unit the hypothesis requires:

| Exposure                      | Meaning                                                               |
| ----------------------------- | --------------------------------------------------------------------- |
| Example exposure              | Individual records consumed.                                          |
| Experience exposure           | Ordered histories or episodes consumed.                               |
| Resource-realization exposure | Underlying environments, datasets or generators that instances share. |

Reported exposure distinguishes examples, experiences and resource realizations as relevant. Repeated consumption preserves declared membership, grouping and exposure restrictions, and exposure is checked against actual prior conditions rather than believed novelty.

## Repeated consumption

Repeated consumption of the same unit is recorded as repetition, not as new independent evidence. Repeated passes, checkpoint reuse and continued training preserve the declared separation; a repeated evaluation population is not a fresh test. Where a negative overlap case is deliberately constructed to assess enforcement, it is documented as such rather than reported as an independent comparison.

## Partition isolation

Undeclared membership, grouping violations or exposure leakage cannot be reported as a valid independent comparison. Isolation covers partitions, their grouping, their exposure history and the information visibility of evaluator-side truth across all consumption modes. Concrete membership encodings and executable enforcement remain detailed-design obligations.

## Verification

Checks shall verify declared membership and lineage through loader transformation; enforced grouping; admission of only independent units to randomized reordering; recorded exposure at the required unit; and absence of information leakage across partitions. An explicit overlapping negative case is required to demonstrate that enforcement rejects a violation rather than merely that the happy path passes.

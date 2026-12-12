# ProblemDataset

**Specification ID:** `contracts.task.problem-dataset`  
**Depth:** D2 logical and scientific definition.

A ProblemDataset identifies a set of problems under a common scientific context, with reference correspondence and declared partitions. It organizes problems; it does not own their formulation, validity or evaluation ([Problem](problem.md), [routing](../../tasks/routing.md)).

## Scientific definition

A ProblemDataset is an identified collection of problems with formulation, context, initial conditions, objectives, applicable constraints and reference correspondence. Each problem resolves its resource realizations and permissions. Tasks with routing semantics use routing profiles rather than unrelated dataset abstractions ([RouteBind](../../tasks/routebind.md), [Prospect](../../tasks/prospect.md), [MazeHard](../../tasks/mazehard.md)).

Dataset identity resolves membership, selection and formulation. Partition membership, grouping unit, exposure history and transformations preserve the declared independence conditions; distinct partitions alone do not prove independence. Tasks define grouping units; experiments select partitions; dataset consumption preserves and enforces them ([partition integrity](../../execution/data/partition-integrity.md)).

## Logical information model

| Concept                  | Meaning                                                                           |
| ------------------------ | --------------------------------------------------------------------------------- |
| Dataset identity         | Identified membership and selection scope of the dataset.                         |
| Problem membership       | The problems belonging to the dataset under scoped identities.                    |
| Reference correspondence | The references associated with problems and their distinct scientific roles.      |
| Dataset partition        | A declared membership grouping with its own identity and independence conditions. |

Row order and batch offsets are not universal problem identities. A problem and its references may be identified locally to the dataset. Reference correspondence links problems to references with distinct roles; it does not establish that every reference is a supervision target ([Reference](reference.md)).

No universal random split or fixed ratio default is selected. Partition identity is distinct from dataset identity, and grouping units such as environment realizations, query families or semantic structures are task-supported choices ([partition integrity](../../execution/data/partition-integrity.md#scientific-grouping-and-independence)).

## Scientific guarantees

- Dataset identity and problem membership resolve consistently with the selected formulation.
- Shuffling, filtering and batching preserve problem identity and reference correspondence.
- Missing reference resolution never silently regenerates resources ([retention and explicit reuse](../core/artifacts.md#artifact-acquisition-and-persistence)).
- Undeclared membership, grouping violations or exposure leakage cannot be reported as a valid independent comparison (REQ-0007).
- An Undetermined partition or correspondence judgment prevents the dependent comparison rather than being silently discarded from the declared population.

## Representation and interchange

Native records, [Arrow tables](https://arrow.apache.org/docs/python/data.html), NumPy arrays and NetworkX structures carry values and graph structure; [PyTorch Dataset and DataLoader](https://docs.pytorch.org/docs/2.15/data.html) supply access. No universal schema or repeated materialization of context is required. Concrete membership encodings and persistence remain detailed-design work.

## Conformance assessment

Inspection covers partition crossing, undeclared membership, grouping violations, exposure leakage and duplicated or omitted records after shard or batch transformations. A partition identity inferred from a filename or row range is insufficient evidence of the declared separation. Missing required settings or unsupported selection reject dependent consumption rather than silently selecting defaults or changing the assessment population.

Concrete enforcement remains detailed-design work.

# AcquisitionQueryCorrespondence

**Specification ID:** `contracts.task.acquisition-query`  
**Depth:** D2 logical and scientific definition.

AcquisitionQueryCorrespondence declares the scientific relation between an acquisition history and a prospective query. It associates existing records; it is not another dataset wrapper and not permission to expose endpoint truth to a model. The relation is Prospect-specific in its conditions, while its generic interpretation belongs to shared contract support ([Prospect](../../tasks/prospect.md)).

## Scientific definition

AcquisitionQueryCorrespondence declares the relation below. It associates existing records, not another dataset wrapper or permission to expose endpoint truth to the model. Several queries may share a history but retain independent query and working-state identities.

## Logical information model

| Relation scope               | Required information and meaning                                                                                                                                                                                                                    |
| ---------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Acquisition                  | Dataset or episode, actual admitted history scope, true boundaries, terminal event or endpoint, and relevant scientific environment resources and regime.                                                                                           |
| Query entitlement            | Associated prospective problem identities, query initial state, permitted retained-knowledge and preparation condition, and access permissions: which history and conditions license each query.                                                    |
| Prior and continuity context | Prior-learning or exposure condition and selected independence regime.                                                                                                                                                                              |
| Model and binding            | Compatible scientific state under the memory preservation and lifecycle rules; multiple models may produce distinct retained representations from the same history ([models](../../models/contract.md), [Prospect](../../tasks/prospect.md)).       |
| Responsibility               | Generic interpretation belongs to shared contract support; Prospect construction and assessment to preparation; task applicability and query validity to the task; selection and recording to the experiment; the permitted sequence to the loader. |

| Concept                       | Meaning                                                                                    |
| ----------------------------- | ------------------------------------------------------------------------------------------ |
| Acquisition history reference | The identified history, its admitted scope and its true boundaries.                        |
| Acquisition endpoint          | The terminal event or endpoint at which acquisition ended and from which the query begins. |
| Query entitlement             | The conditions and permissions under which a specific query may be posed.                  |
| Prior and exposure context    | Prior learning, earlier-query exposure and the selected independence regime.               |
| Retained-knowledge condition  | The permitted retained knowledge and its required preservation during reasoning.           |

Mismatched history or endpoint, changed relevant realizations or unsupported acquisition conditions block applicability; equal observation labels prove no correspondence. Acquisition feedback requires regime authorization, and oracle-derived prospective training feedback is a separate reference and use, never retroactive acquisition evidence.

## Information visibility

Query-phase model access exposes neither privileged live task objects nor simulator capabilities. Physical colocation is permitted in cooperative execution, but every reachable path retains the same logical access restriction. The evaluator knows the physical endpoint but shall not directly supply its privileged identity to the model; endpoint grounding enters only through the model's permitted state ([Prospect](../../tasks/prospect.md)).

A loader supplies the permitted sequence, and independent queries restore the prescribed acquired state, excluding prior-query predictions, feedback, gradients and persistent caches unless they are demonstrably unchanged permitted derived information ([Prospect](../../tasks/prospect.md)).

## Scientific guarantees

- The relation associates existing records and introduces no additional dataset wrapper.
- Each query retains an independent query and working-state identity, even when several queries share one acquisition history.
- Retained environmental knowledge is preserved during prospective reasoning; permitted reasoning may retrieve, combine, transform and derive, but shall not acquire new environmental information or revise retained environmental knowledge ([Prospect](../../tasks/prospect.md)).
- Endpoint grounding and compatible state are preserved at query initialization; a failed compatibility argument blocks the affected query condition rather than every possible investigation.
- Equal observation labels, matching dimensions or unchanged raw memory bytes do not establish correspondence or compatibility.

## Representation and interchange

An experience dataset and a problem dataset are linked by this correspondence ([EpisodicExperienceDataset](episode-dataset.md), [ProblemDataset](problem-dataset.md)); records retain sequence and boundary context sufficient to detect omission, duplication, unsupported ordering and padding-as-evidence, including after worker, shard or batch transformations. Native map-style access suits independent fixed problems and iterable access suits ordered histories. Concrete schemas and executable checks remain detailed design.

## Conformance assessment

Inspection covers a mismatched endpoint or history, a changed relevant realization, an unsupported acquisition condition, model access to endpoint truth, prior-query carryover, and equal labels treated as correspondence. A query whose entitlement, endpoint or retained-knowledge condition cannot be established is inapplicable or Undetermined; it is not silently reclassified as model failure.

Task applicability, contract conformance and experiment recording remain separate judgments ([contract conformance](../core/conformance.md)).

# Reference

**Specification ID:** `contracts.task.reference`  
**Depth:** D2 logical and scientific definition.

A Reference is identified information linked to a problem, episode or instant, carrying a declared role, applicability, provenance and permissions. References support supervision, evaluation, optimality comparison, benchmark reproduction and acquisition context without themselves defining task correctness.

## Scientific definition

A reference is identified information linked to a problem, episode or instant, with role, applicability, provenance and permissions. Roles include evaluation, supervision, optimum, benchmark label and acquisition context; one reference need not enumerate every correct answer.

## Logical information model

| Concept                  | Meaning                                                                                                  |
| ------------------------ | -------------------------------------------------------------------------------------------------------- |
| Reference identity       | Scoped identity of the reference information, distinct from problem, supervision and dataset identities. |
| Subject correspondence   | The problem, episode or instant the reference applies to, and the correspondence of its entities.        |
| Reference provenance     | Origin and processing conditions of the reference information.                                           |
| Applicability conditions | The conditions under which the reference is valid and may be used.                                       |

Reference identity is distinct from problem identity, dataset membership and supervision identity ([task identity and context](../../tasks/contract.md)). Provenance records origin and processing conditions but does not prove reproducibility ([artifact acquisition](../core/artifacts.md#artifact-acquisition-and-persistence)). Applicability includes the governing formulation, the subject correspondence and, for external benchmarks, the identified source revision.

## Reference roles

| Role                 | Meaning and limit                                                                                                            |
| -------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| Supervision          | Evidence or targets supporting learning; a canonical training reference does not redefine task correctness.                  |
| Evaluation reference | Truth used by an evaluator; it need not become a model input or a learning target.                                           |
| Optimum reference    | A valid optimal answer used for comparison; tied optima remain scientifically optimal.                                       |
| Benchmark label      | A source-defined answer used for reference-compatible reporting, which may reject a different scientifically optimal answer. |
| Acquisition context  | Recorded acquisition conditions and history used to interpret a prospective problem.                                         |

Supervision, evaluation, optimum, benchmark and acquisition roles overlap only with explicit permission. Waypoint roles remain distinct from decisions to predict, assess or expose them in learning ([routing](../../tasks/routing.md#spatial-semantic-routing)). Replacing an optimum reference with another optimal answer can preserve problem identity while changing reference information ([Problem](problem.md)).

For an externally defined benchmark, the benchmark label and the scientific answer set are distinct: exact-label agreement is not universal correctness, and all valid shortest alternatives count as scientifically optimal ([MazeHard](../../tasks/mazehard.md)). Supervision semantics require a declared target-selection and alternative-solution treatment ([learning procedure](../../learning/procedure.md)).

## Information visibility

A reference link does not authorize model access. Truth retained for interpretation or evaluation is not thereby a model input, and target availability does not imply input permission (REQ-0002, [information access](../../foundations/science-arch.md#information-access)). Evaluator-only references remain evaluator-side, including during an independent prospective query ([Prospect](../../tasks/prospect.md)).

## Scientific guarantees

- Reference identity, subject correspondence, role, applicability and permissions resolve consistently.
- Alternate optima remain acceptable independently of canonical supervision.
- A missing reference prevents the dependent comparison; no fabricated optimum or numeric success substitutes for unavailable evidence.
- A reference with an unresolved subject, role or applicability condition leaves the dependent judgment Undetermined.
- Provenance does not establish reproducibility or source-use authorization.

## Representation and interchange

Tables can retain problems and references; source revision and bytes remain identified for externally defined benchmarks, and conversion preserves original problems, reference answers and partition membership for reproduction investigations ([MazeHard](../../tasks/mazehard.md)). Concrete encodings remain detailed-design work.

## Conformance assessment

Inspection covers a reference linked to a different problem, a stale or unidentified source revision, a reference role conflated with model input, exact-label agreement treated as universal correctness, and an alternate optimal reference treated as an invalid problem. Missing or inapplicable references remain distinguishable from invalid answers.

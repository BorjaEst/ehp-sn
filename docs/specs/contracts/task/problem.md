# Problem

**Specification ID:** `contracts.task.problem`  
**Depth:** D2 logical and scientific definition.

A Problem is an identified scientific problem posed under an exact task formulation. It binds resources, initial conditions, an objective and constraints into one queryable instance. Route validity, progression and quality are owned by [routing](../../tasks/routing.md); the task formulation boundary and resource interpretation by the [task contract](../../tasks/contract.md).

## Scientific definition

A problem references the exact task formulation, resources, initial conditions, objective, permitted views, reference roles and applicable evidence conditions. Problem information contracts govern interpretation of ordered positions or compatible movements as a candidate answer; completeness and validity remain task judgments ([complete-route solution](../../tasks/routing.md#complete-route-solution)).

Problem identity, supervision identity, dataset membership and partition identity are distinct scopes. A problem identifier can be local to an identified dataset, without a UUID or a separate file for every record.

## Logical information model

| Concept                    | Meaning                                                                                                     |
| -------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Problem identity           | Scoped identity of the problem within its dataset or formulation.                                           |
| Task formulation reference | The exact task formulation under which the problem is defined.                                              |
| Scientific context         | Resource realizations, environment conditions and correspondence required to interpret the problem.         |
| Initial conditions         | The declared start, initial semantic condition or other starting configuration required by the formulation. |
| Objective                  | The task-defined objective, including applicable quality ordering where declared.                           |
| Constraints                | Applicable movement, information, boundary and formulation conditions.                                      |

A change within the task's declared scientific scope is a configuration; a change to defining scientific assumptions, information restrictions or solution-validity semantics requires an explicitly distinguished formulation ([task formulation boundary](../../tasks/contract.md#task-formulation-and-configuration)). A new start or goal changes the problem; replacing a reference answer with another optimal answer can preserve the problem while changing reference information ([Reference](reference.md)).

## Information visibility

Construction and reference access need not be model-visible, and truth retained for interpretation or evaluation is not thereby a model input (REQ-0002, [information access](../../foundations/science-arch.md#information-access)). Each problem declares its permitted views; reachability is not authorization. Hidden semantic structure, oracle capabilities and evaluator-only truth remain outside model-facing records and callbacks ([RouteBind](../../tasks/routebind.md), [Prospect](../../tasks/prospect.md)).

## Scientific guarantees

- Every problem resolves its resource realizations, scoped identity, formulation and permissions.
- Applicability is determined from declared identities, interpretation and relevant scientific properties; matching labels, shapes or file formats alone do not establish compatibility ([REQ-0001](../../foundations/science-arch.md#scientific-independence-and-interoperability)).
- A referenced formulation, objective or constraint that cannot be resolved prevents claims depending on it.
- A task rejects an unsupported construction condition rather than silently changing the problem, and reports an inapplicable problem separately from an invalid artifact.

## Representation and interchange

Native Python records and collections, Arrow tables, NumPy arrays and NetworkX structures carry values where sufficient. No universal schema or repeated materialization of context in every record is required; shuffling, filtering and batching preserve identity and correspondence. Concrete encodings remain detailed-design work.

## Conformance assessment

Inspection checks that the formulation, resources, initial conditions, objective and constraints resolve, that permitted views exclude hidden and privileged information, and that reference roles remain distinct from model inputs. Missing references and inapplicable formulations remain distinguishable from invalid answers. No fabricated optimum substitutes for unavailable evidence.

Concrete validators remain detailed-design work.

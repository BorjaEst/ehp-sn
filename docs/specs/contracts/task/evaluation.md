# Evaluation specification

**Specification ID:** `contracts.task.evaluation`  
**Depth:** D2 logical and scientific definition.

An Evaluation specification declares how a problem and its submitted answer are interpreted, which measurements apply, which acceptance conditions hold, which references and computational capabilities are required, and where assessment is unavailable. It is evaluation information, not an embedded evaluator or a duplicated resource set.

## Scientific definition

Every dataset-first task produces, with its prepared task instance, an evaluation specification. The specification states problem and answer interpretation, applicable measurements and acceptance conditions, necessary resources and references, computational capabilities, access scope and unavailable or inapplicable cases. Capabilities and references may be supplied independently; embedded executable code and duplicated resources are not required. No enclosing object or embedding of every evaluator in the dataset is required.

## Logical information model

| Concept                             | Meaning                                                                                           |
| ----------------------------------- | ------------------------------------------------------------------------------------------------- |
| Problem and answer interpretation   | The answer form, its interpretation conventions and the resources needed to read it.              |
| Measurement definition              | The scientific quantity or judgment to be measured, with its domain and meaning.                  |
| Acceptance conditions               | The task-defined conditions under which an answer is accepted, and the treatment of alternatives. |
| Required references                 | References needed for measurement or comparison, with their roles and visibility.                 |
| Required computational capabilities | The computations needed to assess answers, which may be supplied independently.                   |

Measurements retain task-defined meanings: spatial validity, semantic progression, optimality and reasoning efficiency are distinct assessments ([route quality and optimality](../../tasks/routing.md#route-quality-and-optimality)). A scalar quality does not replace scientific measurements, and aggregate reporting is owned by [aggregation](../../experiments/evaluation/aggregation.md). Acceptance conditions recognize every valid alternative rather than only a canonical reference ([multiple-solution acceptance](../../tasks/routing.md#complete-route-solution)).

## Assessment scope and availability

An assessment identifies its subject, governing definition and clauses, intended operation, checked scope, result, reasons and evidence or missing dependencies ([assessment exchange](../core/conformance.md#assessment-exchange)). Uninterpretable answers, invalid routes, missing references and inapplicable measurements remain distinguishable. No fabricated optimum or numeric success substitutes for unavailable evidence.

Assessment availability states where a measurement cannot be applied, including missing references and unsupported capabilities. An Undetermined assessment prevents the dependent claim rather than being silently recoded as a model failure ([aggregate scientific evaluation](../../experiments/evaluation/aggregation.md)).

## Scientific guarantees

- Capabilities and references are supplied independently; assessment does not require embedded executable code or a duplicated resource set.
- Measurement definitions do not redefine task validity to match a preferred training target ([routing quality](../../tasks/routing.md#route-quality-and-optimality)).
- Valid alternative optima remain acceptable independently of a canonical reference.
- A reference-free policy supervision does not imply a reference-free evaluator ([reinforcement learning](../../learning/procedure.md)).
- Access scope and unavailable cases are declared, and evaluation-only truth is not exposed to a model through the evaluation pathway.

## Representation and interchange

Evaluation information is exchanged as an assessment of the subject, scope, result, reasons and evidence ([assessment exchange](../core/conformance.md#assessment-exchange)); tables can retain measurement definitions and acceptance conditions. Concrete schemas remain detailed-design work.

## Conformance assessment

Inspection distinguishes an unevaluable answer, an invalid route, a missing reference and an inapplicable measurement; a complete candidate at budget exhaustion remains evaluable. A measurement applied outside its declared domain, or a scalar score substituted for a required scientific measurement, is nonconforming within the checked scope. Aggregate population and denominator handling is verified at its owner ([aggregation](../../experiments/evaluation/aggregation.md)).

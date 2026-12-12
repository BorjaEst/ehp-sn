# ExperimentalRecord

**Specification ID:** `contracts.experiment-record`  
**Depth:** D2 logical and scientific definition.

An execution record associates a scientific investigation with its conditions, outcomes and relevant output artifacts. It relates existing scientific entities; it does not require a universal record envelope, database schema or tracking service.

## Scientific definition

Results, checkpoints, figures and reports are not interchangeable with the identity or validity of the scientific information they reference. A condition reference identifies its defining scientific content; names, paths and external tracking identifiers alone are insufficient, and independently reused artifacts remain consumable without a tracking service. Complete effective configuration, scientific states and source or exposure conditions cannot be inferred from logged metrics or model weights.

## Logical information model

| Entity or relation                          | Information and guarantee                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Investigation → run conditions              | An investigation has one or more identified run conditions. Each run references the investigation identifier and identifies its hypothesis or comparison arm, task, model, binding and learning formulations, effective configuration, software and source context, permitted phases and applicable randomness. A changed scientific condition is not silently folded into the same result population.                                                             |
| Run → scheduled unit                        | Each intended evaluation occurrence has a scheduled-unit identity, unique within its run and declared population. It references its problem or episode, input realizations, partition and group membership and planned evaluation condition before its outcome is known. Repeated occurrences of the same problem are distinguishable without creating new scientific problem identities.                                                                          |
| Scheduled unit → attempts                   | A unit may have zero, one or several execution attempts. Each attempt references the same scheduled unit plus its own execution, start and stop conditions, actual phase and state context and completion, interruption or error reason. A retry is not automatically an additional independent scientific sample; the declared protocol fixes which attempt or combined result enters reporting, and selection cannot retrospectively prefer successful attempts. |
| Attempt → submission                        | An attempt may have no submission or the submissions authorized by its task protocol. Each submission records the actual native output and its prediction-preserving interpretation, stopping or budget context and applicable model, parameter and knowledge context. Missing output is retained as absence associated with the scheduled unit, not deletion of that unit. An intermediate segment output is distinct from a final evaluation submission.         |
| Submission or absence → task assessment     | An assessment identifies its subject, governing task clauses, admissibility evidence and evaluation conditions, answer evaluability, validity, optimality or quality where defined, and reasons for unknown or failed checks. Quality is not invented for missing or unevaluable answers, and the evaluator's reference information remains associated but access-controlled.                                                                                      |
| Population → aggregate                      | Every reported aggregate identifies its scheduled population, the unit-to-assessment selection rule, membership in the admissibility, evaluability, validity and optimality populations, all exclusions and reasons, aggregation and repetition units and weighting. All counts are reconstructable from membership without inferring a denominator from successful outputs.                                                                                       |
| Retained state → acquisition and parameters | A retained knowledge snapshot identifies its acquisition experience and history, endpoint, resource declarations and correspondence, model and parameter condition, intervention and preserved state scope. The same experience across models need not yield the same state. Stored knowledge and interpreting parameters are assessed jointly before restoration or exchange.                                                                                     |
| Exposure evidence → eligibility             | Eligibility assessments reference the declared prior, acquisition and query exposure histories, episode boundaries, relevant representation and scientific correspondences, completeness or unknown status and the criterion. They preserve a matching or exclusion witness, or evidence sufficient for the claimed absence of matches. Unknown relevant exposure does not become negative exposure evidence.                                                      |

## Identified run conditions

A run condition identifies the scientific formulations, the effective configuration with resolved and derived values and their provenance, the relevant software and source revisions, the environment and execution context, the permitted phases and the applicable randomness conditions. Scientific input identity, condition identity, execution-attempt identity and assessment identity answer different questions: a reference-answer change may preserve problem identity but requires a changed reference condition, and a new runtime seed changes run conditions without changing the dataset.

## Execution and scientific outcomes

**Local requirement — Execution and scientific outcomes:** Execution records and reported results shall distinguish execution completion, evaluation validity, task outcome and scientific finding. Incomplete or erroneous execution shall not automatically be interpreted as an unsuccessful task prediction or as evidence against a hypothesis.

| Dimension           | Illustrative outcomes                                                   |
| ------------------- | ----------------------------------------------------------------------- |
| Execution status    | Completed, interrupted, computational budget exhausted, execution error |
| Evaluation validity | Valid, invalid, undetermined, not evaluated                             |
| Task outcome        | Successful prediction, unsuccessful prediction, no evaluable prediction |
| Scientific finding  | Supporting, opposing or inconclusive evidence concerning the hypothesis |

An incorrect semantic–spatial route under valid conditions is a scientifically valid unsuccessful prediction; an implementation-defect crash yields no evidence against the hypothesis; a budget-exhausted outcome may be a valid unsuccessful outcome only under prespecified experimental consequences; and a correct route using unauthorized information is an invalid evaluation.

## State and continuation records

A retained knowledge snapshot records the acquired bank and endpoint, the interpreting parameter context and the preserved scope, as above. A continuation snapshot identifies a consistent computational cut: parameters and optimizer state and counters, relevant recurrent and acquired memory, initialization buffers, random-generator state where needed, dataset, episode and query position and partition, phase permissions, effective configuration and required software or environment conditions. Its scope is determined by the declared continuation claim, not by the storage tool.

Associated output and assessment progress identifies what has already been committed, so resumption does not unknowingly repeat an optimizer update, admission or evaluation occurrence.

## Exposure and eligibility evidence

Exposure evidence preserves the origin of each history (prior learning, acquisition or query), its ordered steps, true episode boundaries and interpretation context, together with the correspondence applied. Eligibility evidence records the nonempty optimum-answer population and a match, absence or undetermined judgment for every relevant optimum under the declared criterion, including conservative reverse-route exclusion. Symmetry and correspondence choices are part of the evidence, not an implementation detail.

## Scientific guarantees

The record preserves reconstruction of populations and denominators, distinction of the four outcome dimensions, uniqueness of scheduled-unit identity, provenance of conditions and association of retained knowledge with its interpreting parameters. A failed or missing record blocks the dependent aggregate or reproduction claim; it is not repaired by silently inventing an outcome. Duplicate delivery of one submission does not increase population counts, and conflicting submissions or results retain distinct attempt and condition context or remain unresolved.

## Representation and interchange

Concrete schemas, persistence mechanisms and deduplication remain detailed-design work. The model is information content, not a mandatory class layout, and it adds no universal record envelope. An assessment is reusable only while its subject and relevant governing definitions and conditions are unchanged.

## Conformance assessment

Review checks that every reported aggregate is reconstructable from unit membership; that attempts, retries and duplicate deliveries do not inflate counts; that missing outputs remain associated with scheduled units; that no quality is invented for unevaluable answers; that retained knowledge and interpreting parameters are jointly assessed; and that continuation claims correspond to consistent cuts. Executable reconstruction and replay probes remain detailed-design obligations ([reproducibility verification](../experiments/reproducibility.md#reproducibility-verification)).

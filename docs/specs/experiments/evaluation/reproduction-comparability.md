# Scientific reproduction and comparability

**Specification ID:** `experiments.evaluation.reproduction-comparability`  
**Depth:** D2 logical and scientific definition.

Reproduction is an evidence claim. It requires an identified target, a declared comparability argument and an assessable criterion; stored artifacts or model fidelity alone do not establish it.

## Scientific reproduction targets

**Local requirement — Scientific reproduction targets (Selected):** Each reproduction investigation shall identify the particular source finding, figure, analysis or numerical benchmark result targeted, its conditions, adaptations, comparator and assessable evaluation criterion before execution. Numerical benchmark reproduction and reproduction of scientific phenomena shall be reported separately. The initial target phenomena establish scientific scope, not achieved outcomes or invented success thresholds. Run-specific numerical targets, uncertainty and precision criteria and comparability shall be recorded before results are interpreted. A result under Arena conditions supports those conditions; broader published-result reproduction requires evidence of relevant comparability.

**Stable clauses:** `Scientific reproduction targets.a` — identified target and pre-execution criterion; `.b` — separate reproduction categories; `.c` — recorded numerical and comparability conditions.

## Reproduction categories

| Category                           | Meaning                                                                                                                                                  |
| ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Scientific phenomenon reproduction | An independent experiment supports the specified source phenomenon under justified comparable or adapted conditions and controls.                        |
| Numerical benchmark reproduction   | Comparable dataset, metric, selection and execution conditions support comparison to a recorded numerical reference, with uncertainty and discrepancies. |

A numerical comparison reports the EHP value minus the specifically transcribed source or checkpoint value with uncertainty and known metric and provenance differences. Absent comparable source conditions permits only an adapted comparison.

## Reference conditions

A reproduction identifies its reference formulation, the inspected implementation revision where relevant, the reference configuration and the adaptations or modifications applied. Reference profiles retain distinct conditions — for example TEM paper/TF1 versus TF2 window, objective and optimizer settings — and a complete member is selected rather than mixing reference defaults.

## Model fidelity and task adaptation

Formulation fidelity, reference computational correspondence, reproduction of scientific findings, quantitative benchmark reproduction, scientific adaptation and scientific extension are independently assessed claims. Model fidelity alone does not establish reproduction, and preserving computation does not establish empirical reproduction. Task adaptation changes compatible task or representation conditions without necessarily changing the model, and its effect on comparability is disclosed.

## Comparability criteria

**Local requirement — Scientific claims and comparability:** Claims shall identify the model formulation, intentional modifications, task adaptations and applicable experimental conditions. Model fidelity alone shall not establish reproduction. A reproduction claim shall state its objective, methodology establishing relevant comparability and evaluation criteria. Equivalence of phenomena or conclusions across adapted tasks requires evidence: Arena–TEM findings apply to Arena conditions unless broader comparability is demonstrated. Exploratory claims remain bounded by their contract.

**Stable clauses:** `Scientific claims and comparability.a` — declared formulation and conditions; `.b` — reproduction objective, comparability and criteria; `.c` — evidence-bounded cross-task equivalence.

## Reproduction evidence and claim boundaries

Reproduction evidence names the target, the conditions, the comparator, the uncertainty and the exclusions. Initial targets include TEM structural transfer and conjunctive memory, TEM-t first-return generalization and retrieval efficiency, and HRM exact-label accuracy with separate scientific route quality. Claims do not extend beyond their declared conditions, and absence of comparable source conditions or provenance restricts the claim rather than supplying assumed settings. No reproduced result is asserted here.

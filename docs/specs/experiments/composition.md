# Experiment

**Specification ID:** `experiments.composition`  
**Depth:** D2 logical and scientific definition.

An experiment owns its hypothesis, composition and methodology; it selects compatible scientific realizations, tasks, models, bindings and learning procedures, coordinates execution and evaluation, and records conditions and outputs. Components retain their scientific ownership, and existing artifacts may replace regeneration.

## Scientific definition

An execution record associates a scientific investigation with its conditions, outcomes and relevant output artifacts. Results, checkpoints, figures and reports are not interchangeable with the identity or validity of the scientific information they reference. Analysis uses the scoped tooling selected for the project without selecting a universal statistical estimator.

## Investigation identity

**Selected — Investigation identity and naming:** An investigation is identified by its scientific objective and research question. One lowercase kebab-case identifier names both its specification owner and its directory under the experiments tree, preferring two or three words. The task, model, binding and learning procedure are declared as separately identified relationships of the investigation or run condition, not as parts of the identifier. Changing a component or procedure does not rename the investigation when its objective is unchanged; it defines a distinct run condition. A change of scientific objective defines a different investigation.

A run condition identifies the task and model formulations, supported mechanism and adapter selections and the learning procedure. A change to information dependencies or computational responsibility can change the model formulation without renaming the investigation: a context-dependent attention alternative in `prospective-reasoning` may need a distinct RCMM formulation, not merely a different projection setting. A matched comparison declares the task formulation held fixed and records every difference.

## Scientific composition

### Identified investigations

Where the owners support compatible alternatives, an experiment may vary an adapter while retaining matched computational, exposure, learning and evaluation conditions, or explicitly account for unavoidable differences. Examples are fixed versus learned TEM-t sensory representation, reference token embedding versus a modified MazeHard–HRM encoder, and linear versus nonlinear RCMM memory-to-working adaptation. These are comparison designs, not new required investigations or already supported settings.

| Investigation            | Model                           | Task      | Binding                                          | Learning or acquisition                                                                   | Prediction or evaluation                                                                                |
| ------------------------ | ------------------------------- | --------- | ------------------------------------------------ | ----------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `associative-memory`     | TEM                             | Arena     | Arena–TEM                                        | Reference predictive procedure from Arena experience                                      | Predict the next observation against the withheld arrival observation                                   |
| `attention-memory`       | TEM-t                           | Arena     | Arena–TEM-t                                      | Selected operational member from Arena experience                                         | Predict the next observation, preserving positional state and bank lifecycle                            |
| `hierarchical-reasoning` | HRM-ACT                         | MazeHard  | MazeHard–HRM                                     | Reference supervised learning on authorized problems                                      | Maximum-segment released evaluation; interpret the mask without repair                                  |
| `adaptive-computation`   | HRM-RL                          | MazeHard  | None established                                 | LP-05 targets internal CONTINUE/HALT decisions; contract open                             | Planned quality–effort comparison against maximum-budget HRM-ACT                                        |
| `semantic-routing`       | HRM-RL (proposed, not selected) | RouteBind | Model-independent submission; model binding open | Bounded evidence profile selected; learning and control roles open                        | RouteBind route assessment; any quality–effort comparison requires a declared protocol                  |
| `prospective-reasoning`  | RCMM                            | Prospect  | Prospect–RCMM                                    | LP-07 acquires actual experience; corrected reasoning and control learning contracts open | Independent queries submit a complete revisable candidate; corrected protocol and decoder exchange open |

In `adaptive-computation`, HRM-ACT serves as the reference comparator, not the LP-05 training target. Reuse of the MazeHard–HRM binding for HRM-RL is not established.

## Composition compatibility

Composition selects only supported formulations and compatible adapters. Component compatibility, information access, lifecycle correspondence and learning permissions are validated before dependent execution; an unsupported combination is rejected rather than converted into a scientific failure. Progressive investigation may reproduce a reference, isolate its mechanisms, test an explicit modification and then investigate compatible integration; these are scientific comparisons, not mandatory stages or dependencies.

## Investigation configuration

The investigation selects its configurations from the compatible supported settings of its task, model, binding and learning profile. Effective configuration, including defaults resolved and derived values, is recorded with its provenance. The configuration does not redefine constituent science.

## Experimental conditions

Conditions include the scientific controls of [evaluation methodology](evaluation/methodology.md): partitions and groups, development and final-test separation, workload and compute budgets, independent seeds, matched pair conditions, novelty and exposure evidence, and intervention scopes. Final-test feedback cannot guide optimization or checkpoint selection.

## Execution coordination

An execution attempt references its scheduled unit, its own start and stop conditions, actual phase and state context and completion, interruption or error reason. A retry is not automatically an additional independent scientific sample; the declared protocol fixes which attempt or combined result enters reporting, and selection cannot retrospectively prefer successful attempts. A scheduled unit has a unique identity within its run and population and references its problem, input realizations, partition membership and planned condition before its outcome is known.

## Evaluation coordination

Evaluation is task-owned and occurs after submission. The experiment coordinates validity checks, assessment populations, aggregation and uncertainty, and preserves the separation of evaluability, validity, optimality and quality ([aggregation](evaluation/aggregation.md)).

## Scientific progression

Scientific reproduction targets are declared before execution. Each reproduction investigation identifies the source finding, figure, analysis or numerical benchmark targeted, its conditions, adaptations, comparator and assessable evaluation criterion. Numerical benchmark reproduction and reproduction of scientific phenomena are reported separately, and the initial target phenomena establish scope, not achieved outcomes or invented thresholds.

## Execution records and outputs

**REQ-0005 — Scientific traceability:** Experiments shall retain or reference the scientific inputs and identities, effective configurations, applicable randomness conditions, relevant software and source revisions, evaluation conditions, and outputs needed to examine or attempt reproduction of the reported investigation.

**Stable clauses:** `REQ-0005.a` — retained or referenced scientific inputs and identities; `.b` — effective configurations and applicable randomness; `.c` — relevant software and source revisions and evaluation conditions; `.d` — outputs supporting examination or attempted reproduction.

Provenance enables examination and reproduction attempts; equivalence requires investigation-specific criteria and independent verification. Records distinguish reproduction of an EHP investigation from reproduction of external results, and retain adapter identities, mappings, parameter contexts, exposure and state conditions sufficient to distinguish a changed adapter from a changed model, binding or retained-state condition.

## Execution and scientific outcomes

**Local requirement — Execution and scientific outcomes:** Execution records and reported results shall distinguish execution completion, evaluation validity, task outcome and scientific finding. Incomplete or erroneous execution shall not automatically be interpreted as an unsuccessful task prediction or as evidence against a hypothesis.

| Dimension           | Illustrative outcomes                                                   |
| ------------------- | ----------------------------------------------------------------------- |
| Execution status    | Completed, interrupted, computational budget exhausted, execution error |
| Evaluation validity | Valid, invalid, undetermined, not evaluated                             |
| Task outcome        | Successful prediction, unsuccessful prediction, no evaluable prediction |
| Scientific finding  | Supporting, opposing or inconclusive evidence concerning the hypothesis |

These dimensions are distinct; the examples establish neither a universal status enumeration nor a tracking architecture. A finding concerns the hypothesis and available evidence and does not follow automatically from a single task outcome. For aggregate reporting, records retain membership, decisions and reasons sufficient to reconstruct the authoritative populations and denominators ([reproducibility](reproducibility.md)).

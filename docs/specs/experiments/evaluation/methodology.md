# Evaluation methodology

**Specification ID:** `experiments.evaluation.methodology`  
**Depth:** D2 logical and scientific definition.

Evaluation interprets task-owned measurements relative to a declared hypothesis. The task owns correct solutions and metrics; the experiment owns comparison design, controls, repetitions, uncertainty and hypothesis-relative interpretation; models own their diagnostics.

## Scientific definition

**Local requirement — Instantiated investigation controls (Selected):** For investigations involving training, model selection or held-out generalization, before those activities each investigation shall establish applicable partitions grouped by meaningful environment or problem identity, separate development from final evaluation where used, and prespecify development-based selection criteria where selection is performed. These conditions remain mandatory for the selected held-out investigations; substrate-generation-only investigations do not acquire a training-partition obligation. Final-test feedback shall not guide optimization or checkpoint selection. Runs shall declare finite workload and compute budgets and recorded independent random seeds; where a paired comparison is selected, its arms shall use matched seeds or checkpoints and paired analysis as the primary comparison. Uncertainty shall account for independent training runs and environment or query dependence rather than treating correlated steps as replicates. Run-specific seed counts, sample sizes, optimizer budgets and precision targets are justified before execution; no universal numeric budget is imposed. Failed executions and exclusions remain visible, novelty is checked against actual exposure and equivalence, and routing investigations report coverage, validity, optimality and conditional route quality with effort separately.

**Stable clauses:** `CTRL.a` — applicable partition and group selection with development and final-test separation; `CTRL.b` — prespecified development selection and no test-derived optimization or checkpoint choice; `CTRL.c` — finite recorded workload and compute budgets with justified seed, sample and precision conditions; `CTRL.d` — matched seeds or checkpoints and paired analysis where paired comparison is selected; `CTRL.e` — uncertainty accounting for training, environment and query dependence; `CTRL.f` — visible failures and exclusions, verified exposure and separate quality and effort reporting.

## Hypothesis-relative evaluation

A finding concerns the declared hypothesis and the available evidence. The same measurement may support, oppose or leave a hypothesis inconclusive under different declared comparisons. Each investigation declares its hypothesis, comparison arms, controls and assessable criterion before execution.

## Scientific finding validity

**Local requirement — Scientific finding validity:** Incorrect implementation or inadequate experimental controls shall not be interpreted as a negative scientific finding about the investigated hypothesis.

A methodologically supported RouteBind learning failure may inform alternative-model research, but evidence availability is not model success. Bounded sufficient-information regimes still require instance-level evidence checks. An implementation-defect crash yields no evidence against the hypothesis; a correct route obtained through unauthorized information is an invalid evaluation.

## Experimental comparison

A comparison declares matched conditions, its baseline and intervention arms, and every difference that prevents equal-condition interpretation. Matched pairs share seeds or checkpoints and are analysed as pairs; unmatched conditions are reported as such rather than pooled. A computational budget exhausted outcome may be a valid unsuccessful task outcome only under prespecified experimental consequences consistent with task evaluation.

## Learning-strategy comparison

**Local requirement — Learning-strategy comparison:** Investigations comparing supervised baselines, multiple-reference supervision, curricula, reinforcement, hybrid or modular hybrid learning shall declare and justify controls for data and exposure, model capacity, optimization and computation budgets and oracle-information access. They shall report differences that prevent equal-condition interpretation and assess retained capabilities where preservation is claimed. Hybrid learning or auxiliary objectives shall not be assumed intrinsically superior. The comparison stays within the support and phase restrictions of the learning procedures.

**Stable clauses:** `Learning-strategy comparison.a` — declared comparison controls; `.b` — reported noncomparability and claimed retention assessment.

## Prospect attribution and controls

**Local requirement — Prospect attribution and controls:** Prospect comparison design and controls shall account for the declared relationships between queries, including any influence of earlier queries, their feedback or intervening learning on later evaluation. Claims shall distinguish prospective reasoning under independent-query conditions from effects of cumulative adaptation or consolidation where investigated. An investigation attributing performance to environmental memory shall control unintended alternative information pathways; a consolidation claim shall have evidence distinguishing it from memorization, retrieval or other learning effects.

**Stable clauses:** `Prospect attribution and controls.a` — query influence and independent versus cumulative claims; `.b` — alternative-path controls for memory attribution; `.c` — evidence for consolidation attribution.

## Development and checkpoint selection

Learning conditions instantiate finite effective bounds, per-profile occurrence and commit counters, first-reached stopping and failure or interruption precedence. Report distinct histories, problems, queries, repeated occurrences, transitions, active segments, optimizer commits and evaluator calls rather than treating them as interchangeable exposure. Prespecify the terminal or best-development checkpoint for subsequent evaluation; selecting the best requires a declared development criterion and deterministic tie treatment, with the earliest qualifying checkpoint in the initial patience policy. Termination itself does not restore parameters, and final test never selects a checkpoint, stage or stopping rule.

## Computational composition attribution

**Local requirement — Computational composition attribution (Proposed):** Investigations shall account for the computational, representational and learned contributions of selected mechanisms and adapters when interpreting results. Successful composition alone establishes neither representational equivalence nor competence of a constituent. Use compatible matched conditions or interventions appropriate to the claim; identify changed information, parameterization, exposure and effort, and qualify attribution where effects cannot be separated. Success with a permitted feature encoder and a hierarchical recurrence does not establish that the recurrence alone learned relational reasoning; performance with a learned retrieval-to-working adapter does not independently establish a memory, adapter or recurrence effect.

## Feasibility controls

Before training-scale comparisons, architectural probes separate failure sources: input validity, evidence availability, binding correctness, reference fidelity and experimental controls. Controls that supply privileged structures are clearly distinguished diagnostics and cannot count as successful task execution when they violate the owning regime. A memory ablation that also removes required query inputs does not isolate memory contribution. Feasibility probes can falsify an integration assumption on a counterexample without estimating general scientific performance.

## Statistical uncertainty

**Local requirement — Aggregation and uncertainty units (Selected):** Experiments shall declare meaningful repetition and aggregation units and account for relevant dependence in uncertainty estimates. Correlated trajectories from one environment are not automatically independent replicates for environmental-generalization claims. Environment realizations, independent training runs, semantic structures or query groups may be appropriate units according to the hypothesis. Pooling, weighting and admissibility exclusions shall be explicit. No universal statistical estimator or mandatory tracking framework is selected; quality and effort remain separate, and segment counts across architectures require justified equivalence.

**Stable clauses:** `Aggregation and uncertainty units.a` — declared repetition and aggregation units with dependence; `.b` — explicit pooling, weighting and exclusions.

Numbers of environments, seeds, repetitions, uncertainty estimates and acceptance thresholds require a concrete investigation design; none are invented here.

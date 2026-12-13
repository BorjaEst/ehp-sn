# Aggregate evaluation

**Specification ID:** `experiments.evaluation.aggregation`  
**Depth:** D2 logical and scientific definition.

Aggregate reporting distinguishes scheduled execution, scientific admissibility, answer evaluability, solution validity and optimality. Every denominator and population is reported so that the aggregate can be reconstructed from membership.

## Evaluation populations

**Local requirement — Aggregate evaluation populations (Selected):** Aggregate reporting shall distinguish scheduled execution, scientific admissibility of assessment, answer evaluability, solution validity and optimality.

For the declared query population, let $N$ be scheduled queries, $\mathcal A$ the scientifically admissible assessments, $\mathcal E\subseteq\mathcal A$ those with evaluable complete answers, $\mathcal V\subseteq\mathcal E$ those with valid solutions and $\mathcal O\subseteq\mathcal V$ those with optimal solutions, with counts $N_a,N_e,N_v,N_o$. Then

$$
0\le N_o\le N_v\le N_e\le N_a\le N.
$$

Admissibility concerns whether inputs, information access, protocol and evaluation conditions support scientifically valid assessment; it does not require successful or evaluable output. An otherwise admissible query with missing or malformed output remains in $N_a$ and outside $N_e$. Corrupted inputs or unauthorized information invalidate the affected assessment rather than establishing ordinary model failure.

## Aggregate measurements

| Metric                         | Definition                                              | Meaning                                                                            |
| ------------------------------ | ------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| Evaluation admissibility       | $N_a/N$                                                 | Scheduled fraction supporting valid scientific assessment                          |
| Evaluable-output coverage      | $N_e/N_a$                                               | Admissible fraction producing complete evaluable answers                           |
| Valid-solution rate            | $N_v/N_a$                                               | Admissible fraction solved validly                                                 |
| Optimal-solution rate          | $N_o/N_a$                                               | Admissible fraction solved optimally                                               |
| Conditional mean route quality | $\overline J_{\mathcal E}=\sum_{i\in\mathcal E}J_i/N_e$ | Quality on evaluable answers, including interpretable invalid answers with $J_i=0$ |

Conditional quality is accompanied by coverage and solution rates. Scheduled totals and operational rates such as $N_e/N$, $N_v/N$ and $N_o/N$ are retained where used; they describe operational yield rather than silently counting inadmissible cases as scientific model failures. Task-specific nonrouting metrics retain their declared domains, and route-quality notation is not imposed on prediction tasks.

**Stable clauses:** `Aggregate evaluation populations.a` — distinct declared assessment populations; `.b` — reported denominators, exclusions and undefined zero denominators; `.c` — conditional quality reported with coverage and solution rates.

## Population membership and exclusions

Execution errors, exclusions and unevaluable outcomes retain their reasons; neither favourable scores nor missing answers authorize post hoc population changes. An admissibility judgment is not inferred from output quality, and a missing answer is absence associated with its scheduled unit, not deletion of that unit.

## Undefined measurements

A zero denominator makes the corresponding metric undefined, not automatically 0 or 1. Undefined or incompatible quality cannot silently become zero, and no scientific quality is invented for missing or unevaluable answers.

## Aggregation units and weighting

Pooling and weighting across units are explicit. Repetition and aggregation units follow the hypothesis: environments, independent training runs, semantic structures or query groups may be the unit, and correlated steps are not pooled as independent replicates. Route quality and reasoning effort remain separate and are never combined into one unqualified score.

## Aggregation and uncertainty

Uncertainty accounts for the declared units and their dependence, including independent training runs and environment or query dependence. Paired comparisons use paired analysis as the primary comparison. No universal estimator is selected.

## Reporting requirements

A worked illustration: $N=N_a=100$, $N_e=80$, $N_v=60$, $N_o=40$, with mean quality $0.75$ on 20 valid suboptimal answers and 20 evaluable invalid answers, gives admissibility 1, coverage 0.8, valid rate 0.6, optimal rate 0.4 and conditional quality $(40+20\cdot0.75)/80=0.6875$. Ten perfect answers and ninety missing answers under admissible conditions instead give conditional quality 1, coverage 0.1 and valid and optimal rates 0.1. Reporting states the population, the metric, the counts, the denominator and the reasons for exclusions for every aggregate.

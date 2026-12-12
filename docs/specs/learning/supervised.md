# Supervised and predictive learning

**Specification ID:** `learning.supervised`  
**Depth:** D2 logical and scientific definition.

Supervised and predictive learning optimizes a model against reference targets or experience-derived targets. Target meaning and correctness remain task-owned; the model owns which predictions and losses its formulation requires.

## Scientific definition

Supervised learning uses reference-target feedback in its learning objective. Self-supervised predictive learning derives its target from permitted experience — for example the withheld next observation of a sequential history. Both preserve the task's correctness semantics: a canonical training reference does not redefine what counts as a correct answer.

**Local requirement — Routing learning support:** RouteBind and Prospect shall support compatible supervised learning, quality-aware learning, curriculum learning, reinforcement learning and hybrid investigations under task-defined validity, quality and evidence conditions. Support means these strategies can execute without changing the scientific problem or its information restrictions; it does not prescribe one training framework, guarantee learnability or require every model to support every strategy without a disclosed modification.

## Information inputs and targets

A reference target is task-supplied supervision used by an objective; it is never a prediction-time model input. An experience-derived target is constructed from permitted experience under the model's formulation, such as the next observation of an ordered history. Prediction–target correspondence declares which prediction occurrence a target supervises, including boundary cases such as the initial observation, which is assimilated but is not a withheld-target prediction.

**Local requirement — Supervision semantics:** A learning protocol shall declare its target-selection and alternative-solution treatment. A canonical training reference shall not redefine task correctness. Whole-sequence alternatives shall be distinguished from independently interchangeable output positions; a splice of two valid routes must still satisfy joint validity. Producing one good route and representing the diversity of the entire solution space are separate objectives; exhaustive enumeration is not required for initial solution construction.

**Stable clauses:** `Supervision semantics.a` — declared target and alternative treatment; `.b` — task correctness independent of training reference; `.c` — whole-sequence versus local interchangeability.

## Predictive objectives

A predictive objective supervises a prediction of future or withheld information; a reconstruction objective supervises the reconstruction of an observed input from inferred state. They are distinct even when they share a decoder: corrected reconstruction is not a next-observation prediction, and computing both in one function does not authorize exposing the target to the predictive path early.

## Predictive losses

| Loss                             | Use                                                 | Contract                                                                                                                    |
| -------------------------------- | --------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Cross-entropy                    | Categorical prediction against a categorical target | Native compatible operation; coefficient, mask and reduction are model-owned.                                               |
| Binary cross-entropy with logits | Independent binary targets or completion prediction | Native where equivalent; the target meaning and target occurrences remain model- or task-owned.                             |
| Squared error                    | Consistency between a state and its prediction      | The inspected TEM helper defines it as half the sum of componentwise squares; a different convention changes the objective. |
| Regularization penalties         | Structural, conjunctive or parameter penalties      | Coefficients, schedules and enabled terms are declared; a nonzero coefficient does not imply term activity.                 |

A generic loss call does not select coefficients, visitation masks, normalization or enabled terms. Substitution of one loss for another is not equivalent unless declared and assessed.

## Stablemax sequence objective

The released HRM configuration uses Stablemax rather than softmax. With $s(z)=z+1$ for $z\ge0$ and $s(z)=1/(1-z)$ otherwise, $P_j(c)=s(z_{jc})/\sum_a s(z_{ja})$; the implementation adds a tiny epsilon in the negative branch. Argmax is unchanged because $s$ is increasing. For nonignored label indices $I_b$ the per-segment sequence loss is $\sum_b|I_b|^{-1}\sum_{j\in I_b}-\log P_{bj}(y_{bj})$. Softmax cross-entropy is a supported configured alternative and is not equivalent to the released MazeHard loss ([HRM learning](../models/hrm-act/learning.md#solution-prediction-objective)).

## Alternative-solution supervision

| Approach                                      | Functional purpose and limit                                                                  |
| --------------------------------------------- | --------------------------------------------------------------------------------------------- |
| Canonical target                              | Consistent supervised baseline; evaluation still accepts other valid solutions.               |
| Multiple references or set-valued supervision | Support coherent alternatives; coverage of the accepted set must be declared.                 |
| Dynamic oracle                                | Supervise actions admitting an appropriate continuation under a declared sequential protocol. |
| Quality-aware supervision                     | Distinguish valid answers of different task-defined quality.                                  |
| Reinforcement learning                        | Evaluate generated answers or permitted control decisions through authorized rewards.         |

**Illustrative objective — not selected:** For a finite nonempty set $\mathcal A(q)\subseteq\mathcal S^*(q)$ of distinct accepted optimal reference routes and a normalized complete-route distribution $P_\theta(\tau\mid E,q)$,

$$
\mathcal L_{\mathrm{set}}=-\log\sum_{\tau\in\mathcal A(q)}P_\theta(\tau\mid E,q),
$$

where $E$ is permitted model evidence. The marginal likelihood sums complete alternatives, not independently accepted positions whose splice may be invalid. Zero accepted probability gives infinite idealized loss; numerical treatment, reference selection and exact realization remain unselected. The objective requires neither uniform probability across alternatives nor every valid solution, and it is an author-provided candidate, not required loss or performance evidence.

## Loss reduction and aggregation

Elementary errors, within-example reduction and optimization-batch reduction are distinct. Each selected profile declares its fixed reductions: reference masks and window normalization, temporal sums with actual-sequence means, or sequence sums with global-batch normalization. Route loss in the historical RCMM baseline is not normalized by token count. Reductions that are scientifically fixed are not arbitrary configuration switches.

## Information availability

Targets, masks, semantic labels, oracle rewards and diagnostics are learner or evaluator views. They are unavailable to the model at the prediction instant, and an auxiliary field cannot route evaluator truth back into the model. Training-only masks never become model inputs.

## Configuration responsibilities

The objective selection, enabled terms and coefficients, alternative-solution treatment, reduction and batch cardinality are declared by the model or learning profile. Missing mandatory targets or an empty authorized learning population prevent an update. Inactive coefficients and disabled terms are omitted rather than assigned guessed defaults.

## Verification

Checks shall verify prediction–target correspondence, target unavailability at the prediction instant, the declared reduction and masks, exact Stablemax behavior if claimed, alternative-solution coverage claims, and rejection of missing or empty supervision. Executable numerical conformance remains a detailed-design obligation.

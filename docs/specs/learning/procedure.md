# Learning procedure

**Specification ID:** `learning.procedure`  
**Depth:** D2 logical and scientific definition.

A learning procedure supplies reusable algorithms, optimization, feedback mechanisms, objective formulations and update execution under scientific constraints. Executing an objective does not transfer scientific ownership: task targets and rewards remain task-owned, model-defining losses, feedback and update rules remain model-owned, and reusable mechanisms are governed by the [mechanism contract](../mechanisms/contract.md).

## Scientific definition

No universal learning interface, loss, optimizer or training framework is prescribed. Learning paradigms are supported scientific choices, not the exclusive organizing principle of the architecture. The selected initial profiles are the TEM, TEM-t, HRM, HRM-RL, Prospect–RCMM baseline, acquisition and evaluation profiles; general offline reinforcement learning, feedback alignment, target propagation, predictive-coding learning and equilibrium propagation remain extension capabilities, not initial implementation obligations.

## Learning contract

**REQ-0008 — Learning protocol:** Each concrete learning investigation shall declare the information available in each phase, the updates permitted in that phase, and the conditions for completion or interruption. Learning execution shall follow that declared protocol, subject to information access and model semantics.

**Stable clauses:** `REQ-0008.a` — declared phase information; `.b` — permitted updates; `.c` — completion and interruption conditions; `.d` — execution follows the declared protocol and governing access and model semantics.

A regime label supplies no update permission. There is no single learning lifecycle required of every model, and model-internal stopping semantics remain model-owned.

For each selected trainable adapter, the procedure identifies parameter membership and sharing, authorized feedback, objective contribution, credit assignment, update scope and state effects. Shared parameters are accounted for once with their complete incoming signals; intersecting update scopes cannot silently double-update a parameter.

## Learning dimensions

| Dimension                    | Responsibility                                   | Illustrative choices                                                       |
| ---------------------------- | ------------------------------------------------ | -------------------------------------------------------------------------- |
| Computational architecture   | Representation and transformation of information | Attention, GRU, hierarchical recurrence                                    |
| Learning paradigm            | Information driving learning                     | Supervised, self-supervised, reinforcement                                 |
| Learning objective           | Quantity or behavior to optimize                 | Prediction error, solution quality, expected return                        |
| Credit assignment            | Attribution of learning signals to components    | Backpropagation, feedback alignment, target propagation, predictive coding |
| Update mechanism             | Modification of parameters or retained knowledge | Adam, SignSGD, Hebbian updates                                             |
| Learning procedure lifecycle | Ordering and conditions of learning operations   | Stateful sequence learning, deep supervision, rollout learning             |
| Execution infrastructure     | Execution on available hardware                  | PyTorch, supporting execution infrastructure                               |

These dimensions are analytical, not disjoint class families: a mechanism may span responsibilities, supervision need not use conventional backpropagation, reward learning does not select neural backpropagation, and associative acquisition need not use an optimizer. Temporal credit assignment (for example temporal differences across decisions) is distinguished from neural attribution to parameters.

## Information inputs and feedback

- **Reference-target feedback** supplies targets used by a supervised objective. The target is not a prediction-time input.
- **Reward feedback** transforms identified assessments or outcomes into learning signal, declaring recipient, phase, invocation conditions, admissible information, invalid or missing-assessment treatment and cost conventions.
- **Local learning signals** are supplied within a component by a locally defined objective and need not flow through one global backward operation.

Datasets need not store rewards, and computations may be supplied independently. For Prospect, acquisition feedback and oracle-based prospective training feedback retain distinct provenance, timing and access ([acquisition-grounded binding](../execution/task-model/profiles/acquisition-grounded.md)).

## Objective semantics

Three levels are distinguished and never conflated:

| Level                 | Meaning                                                                                                |
| --------------------- | ------------------------------------------------------------------------------------------------------ |
| Scientific assessment | Task-defined quality of a submitted solution or prediction.                                            |
| Learning objective    | The quantity a procedure optimizes, including the selected transformation of assessment into feedback. |
| Optimization loss     | The model or learner's differentiable (or otherwise computable) expression minimized or maximized.     |

A loss is not synonymous with assessment or reward, and undefined or incompatible quality cannot silently become zero. A separately selected iterative procedure may use quality increments with a declared cost, initial quality, timing and stopping conditions; these remain transformations, not selected rewards ([reinforcement learning](rl.md#reward-semantics)).

## Learning ownership

Task owners define validity, quality, reference roles and permissions; models own defining losses, feedback pathways and model-specific update rules; mechanisms own their laws; learning execution owns optimization, scheduling and phase coordination; experiments select and compose compatible capabilities and record conditions. Higher-level components may use native facilities directly; allocation follows scientific responsibility, not abstraction level or consumer count.

## Learning composition

Learning effects may be independent (disjoint state and objectives), joint (a combined objective over shared parameters) or auxiliary (an additional objective sharing features). Each composition declares its signal sources, receiving parameter and state groups, assignment rule and commit boundary; concurrent or staged learning declares whether signals are combined under one objective, applied in a defined sequence or applied to disjoint state. Any interaction that changes a constituent procedure's defining gradient or update law is a disclosed scientific modification, not a generic scheduler choice.

## Hybrid learning

Hybrid procedures combine compatible paradigms without overriding constituent permissions. For MazeHard–HRM, reference categorical supervision and exact-label correctness targets retain their source meanings; an exact reference-label loss does not distinguish every scientifically invalid prediction from every valid alternative, and quality-aware or reinforcement protocols must declare their objectives, curriculum and effect on reference stopping control. Architectural extensibility to hybrid procedures is mandatory; implementing every hybrid is not an initial requirement.

## Curriculum learning

**Local requirement — Curriculum conditions:** A selected curriculum shall declare the capability or problem-distribution changes it makes, its progression and stopping conditions and its access to reference information. Where multiplicity or an optimality gap controls selection, their candidate space and assessment basis shall follow the task's own conditions. Curriculum selection shall preserve partitions and held-out information, including any feedback used to advance stages.

**Stable clauses:** `Curriculum conditions.a` — declared curriculum, progression and access; `.b` — scoped multiplicity or gap basis; `.c` — preserved held-out conditions.

**Recommended — Initial learning strategy:** Investigate independently developed compatible capabilities and progressively quality-aware supervised learning followed by reinforcement fine-tuning. An initial curriculum can move from a unique valid answer, to a unique optimum among unequal valid answers, to multiple optima or near-optima, then broader solution spaces and reasoning control. Capability development and problem progression are independent curriculum dimensions; exact thresholds and stage transitions remain protocol decisions, and multiplicity alone does not establish difficulty. Structured training distributions follow the precedent of Bengio et al. (2009), _Curriculum Learning_; the specific EHP curriculum and modular integration are project recommendations, not demonstrated consequences of that paper.

## Compatibility and extensibility

Compatibility accounts for recurrence, shared parameters, auxiliary objectives, temporal dependencies, memory effects and update ordering. An alternative paradigm is not automatically a drop-in replacement, and a new credit-assignment method supplies its own applicable logical profile and verification criteria. Extending the ecosystem does not require universal interchangeability or implementation of unselected paradigms.

## Configuration responsibilities

Each profile resolves the applicable dimensions below with fixed settings, derived conditions, experiment inputs and inactive fields kept distinct. Missing required rates or batch sizes, unknown or inactive fields, inadmissible values and unsupported combinations prevent dependent execution. No new configuration hierarchy follows, and defaults are author-selected EHP defaults for the stated profiles, not claims about original reference learning.

| Setting                         | Meaning and domain                                                                             | Presence and constraints                                                                                                                                       |
| ------------------------------- | ---------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Ordinary Adam                   | Positive finite rate; $\beta_1,\beta_2\in[0,1)$; positive finite epsilon; finite decay $w\ge0$ | Fixed optimizer in the stated profiles; rate explicit with no numerical default; omitted coefficients resolve to $0.9$, $0.999$, $10^{-8}$ and coupled decay 0 |
| Rate schedule                   | Constant at committed updates, or identified reference schedule                                | Omission means constant where permitted; omitted rate is invalid; no schedule catalogue                                                                        |
| Batch size                      | Positive integer maximum concurrent histories or complete examples                             | Required without default for optimization; actual cardinality drives aggregation                                                                               |
| Clipping policy                 | Disabled, or global L2 norm over the complete authorized gradient set                          | Optional; omission means disabled; enabled requires a positive finite threshold                                                                                |
| Update scope                    | Model-defined complete groups, shared dependencies and optimizer membership                    | Required or derived; no double updates, frozen buffers or non-optimizer side effects                                                                           |
| Initialization and continuation | Compatible parameters, scientific state, resources and optimizer or progress conditions        | Required initial condition; resume activates full compatibility checks                                                                                         |
| Randomness                      | Experiment-coordinated sources where stochastic operations are active                          | Required with recorded effective conditions; no universal seed or bitwise claim                                                                                |

Aggregation distinguishes elementary errors, within-example reduction and optimization-batch reduction; the fixed scientific reductions of each selected profile are not arbitrary configuration switches. Procedural detail belongs to [learning execution](execution.md) and the optimizer owners.

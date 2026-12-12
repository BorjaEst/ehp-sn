# Credit assignment foundations

**Specification ID:** `learning.credit.foundations`  
**Depth:** D2 logical and scientific definition.

Credit assignment attributes a learning signal to the parameters, representations or decisions responsible for an outcome. It is a dimension of a learning procedure, not a synonym for backpropagation and not a property of the optimizer.

## Scientific definition

Two kinds of credit assignment are distinguished and kept separate:

- **Neural credit assignment** attributes an error or objective value to intermediate representations and parameters.
- **Temporal credit assignment** attributes an outcome to decisions or states at different times within an episode.

A sequential decision problem requires temporal credit assignment; a feed-forward prediction objective may require only neural attribution. Neither implies the other, and a procedure may require both.

## Neural credit assignment

Neural attribution propagates a learning signal from an objective through the computation to the parameters authorized to change. Conventional backpropagation is one method ([backpropagation](backpropagation.md)); feedback alignment, target propagation, predictive coding and equilibrium propagation are extension alternatives ([alternatives](alternatives.md)). The method used is part of the procedure's scientific definition, not an implementation detail that may be exchanged silently.

## Temporal credit assignment

Temporal attribution distributes outcome credit across decisions in an episode. Temporal-difference learning uses a value estimate and a bootstrap target ([reinforcement learning](../rl.md#temporal-difference-learning)); supervised whole-sequence likelihood assigns credit to each emitted decision under the declared factorization. Temporal credit assignment concerns decisions over time; it does not itself describe which neural parameters receive a gradient.

## Learning-signal propagation

A learning signal may propagate through automatic differentiation, through manually supplied local signals or through an iterative inference and update process. Manual local feedback and autograd feedback obey the same information permissions but need not share representations or operation sequences. Extending the ecosystem does not require universal interchangeability of propagation methods.

## Parameter and state attribution

Every learning effect identifies its signal source, receiving parameter or state group, mathematical assignment rule and commit boundary. Shared parameters are accounted for once with their complete incoming signals, and intersecting update scopes cannot silently double-update a parameter. Retained memory and optimizer state are distinct targets of attribution from learned parameters.

## Scientific compatibility

An alternative credit-assignment method is not automatically a drop-in replacement. Compatibility accounts for recurrence, shared parameters, auxiliary objectives, temporal dependencies, memory effects and update ordering. Where the credit method is constitutive of a selected reference formulation, replacing it creates an identified scientific variant requiring separate evaluation.

## Extension levels

EHP supports extension at four levels rather than reducing every method to a replacement backward operation.

| Level                | Responsibility                                              | Candidate realization                                             |
| -------------------- | ----------------------------------------------------------- | ----------------------------------------------------------------- |
| Operation            | Extend an individual differentiation rule                   | A custom differentiable operation where appropriate               |
| Module               | Encapsulate feedback, parameters or local learning state    | A parameterized module with compatible custom feedback            |
| Network coordination | Route feedback or construct local targets across components | Feedback distribution; forward and inverse coordination           |
| Learning procedure   | Coordinate inference, feedback and update phases            | Activity inference with local learning; free and perturbed phases |

These levels describe extension responsibilities, not selected algorithms. Architectural support is established here; implementation of the alternatives is not an initial-baseline requirement.

Custom operations, modules and gradient hooks are implementation facilities only where their semantics fit; no EHP tensor framework or automatic differentiation engine is required, and manual signals and non-autograd procedures remain legitimate.

# Alternative credit assignment

**Specification ID:** `learning.credit.alternatives`  
**Depth:** D2 logical and scientific definition.

Feedback alignment, direct feedback alignment, target propagation, predictive coding and equilibrium propagation are **extension-only** credit-assignment alternatives. They are not selected algorithms, not initial implementation requirements and not drop-in replacements for backpropagation.

## Scientific scope

Each alternative supplies its own learning-signal semantics and therefore its own applicable logical profile and verification criteria. Naming a method selects neither an algorithm nor a compatibility claim; adoption requires compatibility with the model's recurrence, shared parameters, auxiliary objectives, temporal dependencies, memory effects and update ordering ([credit assignment foundations](foundations.md#scientific-compatibility)).

## Feedback alignment

Feedback alignment replaces the transpose of the forward weight matrix in the backward pass with a fixed or differently learned feedback matrix, so that forward and backward weights need not be symmetric. It retains a backward propagation of error and requires a declared feedback-matrix source, initialization and update rule.

## Direct feedback alignment

Direct feedback alignment additionally needs network-level error distribution: the output error is projected directly onto hidden layers through feedback connections rather than layer-by-layer through the forward weights. It therefore requires a declared network coordination responsibility, not only a per-layer rule.

## Target propagation

Target propagation constructs local targets for each layer instead of propagating gradients, and typically requires an inverse or learned inverse mapping. Difference target propagation propagates target differences. It requires declared local-target construction, inverse-learning semantics and update ordering across layers.

## Predictive coding

Predictive coding requires iterative activity inference before parameter learning: the procedure initializes activity, establishes permitted observations and targets, infers latent activity, computes local signals and updates authorized parameters. The phases are procedure-specific and cannot be silently reordered.

## Equilibrium propagation

Equilibrium propagation requires phase-specific equilibrium computation — for example a free phase and a perturbed phase — and updates derived from the difference between phases. It requires declared equilibrium conditions, phase ordering and the conditions under which the resulting update corresponds to the intended objective.

## Computational and learning compatibility

Compatibility accounts for recurrence, shared parameters, auxiliary objectives, temporal dependencies, memory effects and update ordering; an alternative is not automatically interchangeable with backpropagation or with another alternative. Manual signals and non-autograd learning procedures remain legitimate, and a procedure may combine mechanisms without becoming a universal interface.

## Admission and qualification

An alternative is admitted only with an operational definition, a declared learning-signal contract, compatibility evidence for at least one consumer and verification criteria appropriate to the claimed equivalence or advantage. A failed equivalence blocks the reuse claim for that substitution, not the feasibility of a faithful specialized implementation ([mechanism reuse](../../mechanisms/contract.md#scientific-equivalence-and-reuse)). No alternative in this document is adopted or demonstrated.

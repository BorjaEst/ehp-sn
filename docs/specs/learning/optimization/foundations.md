# Optimization foundations

**Specification ID:** `learning.optimization.foundations`  
**Depth:** D2 logical and scientific definition.

Optimization turns an authorized reduction of gradients into committed parameter changes. It owns neither the objective nor the credit-assignment method, and it cannot broaden the declared update scope.

## Scientific definition

A parameter update is committed when the optimizer applies its rule to the authorized gradient set and advances. Reads, predictions, batch arrivals and uncommitted forward or memory work are not updates. Optimization progression $u$ advances only on a committed authorized optimizer update.

## Parameter update semantics

An update rule is mathematical, not interchangeable: ordinary Adam, the declared author Adam-atan2 and sparse SignSGD are distinct formulas with distinct state and distinct epsilon conventions. A native implementation may substitute only where it preserves the selected law; a similarly named third-party package establishes nothing.

The optimizer applies exactly one commit per declared cycle. Where a model's update cycle contains more than one optimizer effect — for example a network optimizer and a sparse embedding optimizer — the cycle counts once for budgets and counters even though both effects occur.

## Parameter groups

Parameter groups partition the authorized trainable set by optimizer membership, moment coefficients, rate and decay. Groups may be disjoint by construction, for example network parameters and embedding tables with separate optimizers. A shared parameter belongs to one group and receives the sum of its incoming signals once; shared tensors take the stricter frozen permission where any component is frozen.

## Gradient processing

Gradient clipping is optional. When disabled, gradients are used as computed. When enabled with threshold $c>0$, the global L2 norm $G=(\sum_{p\in P}\lVert g_p\rVert_2^2)^{1/2}$ is computed over the complete authorized gradient set $P$; if $G\le c$ gradients are unchanged, otherwise each is multiplied by $c/G$. Clipping occurs after gradient computation and reduction and before the optimizer commit. Per-variable or value clipping is not an EHP profile option, although reference profiles retain their own source behaviour.

A missing gradient contributes no component, but every required gradient path must be present. A nonfinite gradient or nonfinite norm causes an explicit numerical failure before any update, never a successful clipped update.

## Optimizer state

Optimizer state comprises moment estimates, update counters and any optimizer-specific state. It is learning-execution state, distinct from model parameters, retained environmental knowledge and transient computation. Faithful continuation restores it together with parameters, scientific state, progress and randomness; model-only loading may define a new condition. A new problem, environment or curriculum stage does not reset optimizer state unless the declared protocol says so.

## Learning-rate scheduling

The selected EHP profiles use a constant rate $\ell_u=\ell_0>0$ at committed updates, or an identified reference schedule with its own origin and counter. An omitted rate is invalid; an omitted schedule means constant only where the profile permits it. Reference schedules retain their source counter even where that counter differs from committed updates, and reference warmup is expressed in committed optimization steps with $W=0$ disabling it. There is no general catalogue of cosine, cyclic or plateau schedules.

## Update scope and compatibility

An update scope lists model-defined complete groups, shared dependencies and optimizer membership; frozen buffers and non-optimizer side effects are excluded. Gradient accumulation is not presumed equivalent to a larger batch when state or weights evolve. Mixed precision, distributed execution and synchronization require procedure-specific qualification of scaling, reductions, commit boundaries and state isolation, or disclosed differences. Unqualified conditions fail compatibility validation rather than falling back silently.

## Configuration responsibilities

| Setting             | Domain and presence                                                                             |
| ------------------- | ----------------------------------------------------------------------------------------------- |
| Optimizer           | Selected formula and its state; required                                                        |
| Learning rate       | Positive finite; explicit, no default                                                           |
| Moments and epsilon | Within the selected formula's domain; omission resolves only to the profile's declared defaults |
| Decay               | Finite nonnegative; coupled or decoupled as the formula declares                                |
| Schedule            | Constant or identified reference schedule                                                       |
| Clipping            | Disabled, or enabled with a positive finite threshold                                           |
| Update scope        | Model-defined groups and shared dependencies                                                    |

Missing required values, unknown or inactive fields and unsupported combinations prevent dependent execution. The formula-specific owners define domains and fidelity conditions ([Adam](adam.md), [Adam-atan2](adam-atan2.md), [sparse SignSGD](sparse-signsgd.md)).

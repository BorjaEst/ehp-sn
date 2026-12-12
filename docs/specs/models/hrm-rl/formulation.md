# Scientific formulation

**Specification ID:** `models.hrm-rl.formulation`  
**Depth:** D2 logical and scientific definition.

HRM-RL investigates alternative reinforcement learning of internal computation control for hierarchical reasoning. Its direction is selected; its operational formulation is not closed, and this document preserves the open decisions rather than resolving them by assumption.

## Scientific definition

HRM-RL investigates alternative reinforcement learning of internal CONTINUE/HALT decisions, not reward learning of a categorical solution readout. The research question is whether learned allocation of reasoning effort can preserve or improve solution quality at justified computational cost.

This revision supersedes the former solution-head continuation investigation, its matched objective and optimizer assumptions and its sampled-grid reporting protocol as the definition of HRM-RL. Solution-head reinforcement learning is an unselected future investigation, not an active initial requirement. Original HRM-ACT already has Q-learning-inspired halt/continue control; HRM-RL does not introduce reinforcement learning into a previously non-reinforcement model.

## Scientific foundations

The reasoning computation, categorical head and reference control protocol are those of [HRM-ACT](../hrm-act/formulation.md); source fidelity remains owned there and no new model execution or biological validation is claimed. The control mechanism is the candidate [MC-14](../../mechanisms/control/reinforcement-control.md), whose formulation, admission and qualification remain open. The initial investigation is `adaptive-computation` ([adaptive computation](../../experiments/adaptive-computation.md)).

A BG-inspired functional mechanism for reinforcement-based selection of internal cognitive actions is the intended interpretation, not a full basal-ganglia model.

## Relationship with HRM-ACT

HRM-RL reuses the compatible hierarchical reasoning computation and categorical solution head and investigates alternative control. HRM-ACT remains the released reference: its hierarchical inner computation produces the high and low states, categorical solution logits and control logits, and its outer wrapper coordinates continuation. Released evaluation always uses the maximum segment count, whereas learned early halting operates during training.

MC-11's reference ACT targets and exploration rules are not automatically the new controller's algorithm. HRM-RL does not inherit the reference ACT reward definition, target lookahead or training protocol as its control algorithm.

## Scientific comparison boundary

The investigation compares learned allocation of reasoning effort with released maximum-budget HRM-ACT. A training-time ACT or adaptive comparator must be labelled as adapted evaluation, not released-code evaluation. A positive HRM result permits a transfer investigation toward RCMM; it neither proves RCMM success nor implies reuse of trained parameters. Reuse targets compatible controller and learning principles, not an import of the complete HRM-RL model.

A proposed pairing of HRM-RL with RouteBind for the `semantic-routing` question is not selected: it would require a compatible formulation, permitted inputs and training-only supervision, native-output correspondence to RouteBind's ordered-route submission, and defined learning, control and evaluation roles ([semantic routing](../../experiments/semantic-routing.md)).

## Historical formulation

The former supervised solution-head continuation investigation and its sampled-grid dual reporting protocol are retained only as historical comparison. They do not define HRM-RL, its controller objective, its estimator or its evaluation contract. The retained reference ACT protocol of HRM-ACT is the reference baseline, not the HRM-RL learning procedure.

# Computational architecture

**Specification ID:** `models.hrm-act.architecture`  
**Depth:** D2 logical and scientific definition.

The defining equations, recurrent mechanism and control rule remain owned by the [scientific formulation](formulation.md), [MC-10](../../mechanisms/recurrence/hierarchical-recurrence.md) and [MC-11](../../mechanisms/control/bounded-halting.md). This document defines how HRM-ACT composes them.

## Information inputs and outputs

Inputs are problem tokens with withheld targets, learned token and prefix embeddings, positional encoding, persistent initialization buffers for the two recurrent levels, and the problem's slot in a batch. Outputs are the native categorical solution mask, the halt/continue logits, the segment output and the retained carry. Neither targets nor evaluator topology enter the recurrent input.

For the reference MazeHard composition the input is a 900-token problem with vocabulary size 6 and a single blank prefix identifier; only the 900 problem tokens are scored. Section [MazeHard](../../tasks/mazehard.md) owns the mask interpretation, and the binding owns token and label correspondence.

## Computational composition

The problem encoder supplies interpreted tokens to the coupled hierarchical recurrence; the categorical head decodes a candidate solution; the ACT readout supplies its own control evidence to bounded halt/continue control. The hierarchical recurrence is an independently meaningful mechanism composed by HRM-ACT, not a model-specific artifact of it.

| Event                      | Collaboration and state effect                                                                                   | Ordering and preservation                                                                  |
| -------------------------- | ---------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| New problem in a slot      | Bind tokens, embed, initialize $H/L$ from persistent buffers, reset segment accounting                           | No target or evaluator topology in recurrent input; continuing slots are not reset         |
| Segment                    | Run $T$ low updates then the high update per cycle for $N$ cycles; retain the low state across cycles            | $N$ cycles precede the output and control heads; the same problem persists across segments |
| Training gradient boundary | Record only the final low/high pair and downstream heads; detach carried state between segments                  | No full backpropagation through time or gradient through prior segments                    |
| Training control           | Compute reference correctness and the no-gradient lookahead target; apply exploration and strict halt comparison | Lookahead is not a committed segment; ties continue; the maximum forces termination        |
| Reference evaluation       | Disable learned early halting and exploration, execute the maximum segment budget, decode the native mask        | No repair or conversion of an invalid output into a successful route                       |
| Slot completion            | Submit the output and allow a new-problem initialization in the slot                                             | One problem's carry and truth must not mix with another's                                  |

## Input representation

HRM-ACT owns token and optional puzzle-prefix embeddings and selects a positional profile. For rotary encoding the embedded input is scaled by $\sqrt d$; for learned absolute positions it is scaled by $\sqrt{d/2}$ and added to a trainable $s\times d$ positional table covering the complete configured sequence. The released MazeHard configuration uses 900 maze tokens, six vocabulary entries, a 512-dimensional shared blank puzzle embedding and rotary positional encoding. Maze identifiers are all zero in the builder; the prefix is not a per-test-maze identity. Prefix-free composition changes the sequence extent and the control head's input position and is identified as modified.

## Hierarchical representation

High and low carries share hidden dimension, sequence extent, positions, head count, positional profile, expansion and RMS epsilon, but have independently configurable block counts and independent learned parameters. The carries are working computation, not an environmental memory bank. Initialization vectors are independently sampled persistent non-trainable buffers: drawn once at construction, broadcast across internal positions on problem admission, retained in checkpoints and not redrawn on reset.

## Hierarchical recurrent computation

Each cycle runs $T$ low updates, each of which adds the current high carry and the embedded problem to the previous low state, and then one high update that adds the current cycle's low result to the previous high state. The same high module is reused across high cycles and the same low module across low iterations; recurrence depth creates no new parameterized blocks. Feedforward and attention conventions, positional rotations and derived widths are owned by MC-10.

## Solution prediction

The categorical head is an untied bias-free linear map of shape $V\times d$ applied to the final high state, retaining only problem-token outputs. For the reference MazeHard composition it has 3,072 trainable scalars. No hidden head layers, alternative pooling or weight tying are initially proposed. Each output position decodes its arg-max class; the result is an annotated mask whose scientific interpretation, validity and optimality belong to the task.

## Adaptive computation

The halt/continue head is an affine two-output map with shape $2\times d$ and two biases, reading the first final high-state token — the prefix token when present, otherwise the first problem token — with 1,026 trainable scalars in the reference composition. The control rule, exploratory minimum, strict comparison, forced maximum and evaluation bypass are owned by MC-11. A computation segment is one complete $N$-cycle segment; the maximum segment budget bounds continuation independently of the internal cycle count. The reference does not train its halt value against graded solution quality ([HRM-RL formulation](../hrm-rl/formulation.md#scientific-comparison-boundary)).

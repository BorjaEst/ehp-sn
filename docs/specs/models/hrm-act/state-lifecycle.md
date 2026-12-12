# State and lifecycle

**Specification ID:** `models.hrm-act.state-lifecycle`  
**Depth:** D2 logical and scientific definition.

This document defines HRM-ACT's state categories, episode boundaries, segment continuity, termination modes and gradient history. The laws remain owned by the [formulation](formulation.md), [MC-10](../../mechanisms/recurrence/hierarchical-recurrence.md) and [MC-11](../../mechanisms/control/bounded-halting.md).

## Model state

| State                                                           | Category                         | Lifetime                                         |
| --------------------------------------------------------------- | -------------------------------- | ------------------------------------------------ |
| High and low recurrent carries $H,L$                            | Working recurrent state          | Per problem; retained across continuing segments |
| Initialization vectors                                          | Persistent non-trainable buffers | Model lifetime; retained in checkpoints          |
| Segment count $k$ and halt flags                                | Progress and execution control   | Per problem                                      |
| Retained current problem and its input                          | Working state                    | Per problem slot                                 |
| Learned embeddings, recurrent modules, output and control heads | Trainable parameters             | Changed only by authorized updates               |
| Decoded masks and control logits                                | Transient computation            | Per segment                                      |

There is no environmental memory bank. The carry is computation over one problem, not acquired knowledge.

## State initialization

On problem admission the carries are initialized from the persistent buffers, broadcast across all internal positions, and segment accounting is reset. Buffers are drawn once at model construction with target variance 1 and are not redrawn on reset or reinitialized on restoration. Learned parameters are never reset by a new problem. Puzzle embeddings start at zero but are trainable; halt/continue weights start at zero with both biases at $-5$.

## Computational progression

Progress is indexed by cycle within a segment and by segment within a problem. Neither index is an environmental action clock; the model has no environment step. $N$ cycles constitute one segment, and each committed segment decodes an output and a control decision.

## Segment continuation

A continuing problem retains both carries and the same input across segments. Halted batch slots accept new problems independently, so one slot's completion does not reset another slot. The low state is carried, not re-zeroed, between cycles and across segments.

## State retention and reset

Reset applies on a new problem and restores the buffers' initialization rather than redrawing them. A truncation boundary in training detaches gradient history without clearing forward carry. Checkpoint restoration restores retained values, including buffers, rather than reinitializing them. Incompatible prefix or sequence mappings reject restoration.

## Training-time termination

Training applies the exploratory minimum, the strict halt comparison and the forced maximum of MC-11. A tie continues unless the maximum budget forces termination; a forced maximum terminates regardless of the learned comparison. For $M_{\max}=1$ the model terminates after one segment and omits the continue-target loss. A halt decision establishes neither correctness nor task completion.

## Evaluation-mode termination

The released evaluation disables learned early stopping and exploration, preserves parameters, runs every problem to $M_{\max}$ and reports token and full-label exact accuracy on completed valid-label examples. Parameters and optimizer moments do not update during evaluation. Evaluating a shorter adaptive policy is a separately declared extension; a halt or budget boundary establishes neither route validity nor optimality.

## Gradient history

Only the final low and high updates of a segment are differentiable; all earlier updates run without gradient recording. Carried states are detached between segments, so no gradient flows through prior segments and no full backpropagation through time occurs. Suppressing gradients does not skip forward recurrence: compute still executes. The retained gradient history after each committed segment update is the optimizer's own state, governed by [learning execution](../../learning/execution.md).

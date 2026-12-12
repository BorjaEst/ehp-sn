# Associative learning

**Specification ID:** `learning.associative`  
**Depth:** D2 logical and scientific definition.

Associative learning acquires and modifies environmental memory without necessarily using an optimizer. Its update laws belong to the memory mechanisms; this document owns the coordination between associative acquisition, parameter learning and consolidation.

## Scientific definition

Associative acquisition is a memory write, not a parameter update. A model may acquire environmental knowledge while its learned parameters are frozen, and a parameter update may occur without any associative write. The two effects are distinct even when one execution step coordinates them, and neither implies the other.

A model may hardcode neither a paradigm nor an update mechanism when the learning method is constitutive of its reference formulation; where it is, the relationship remains explicit and a replacement is an identified scientific variant.

## Information inputs and learning signals

Associative acquisition consumes permitted inferred and retrieved codes, the previous memory and effective coefficients supplied by the model. It does not consume optimizer moments, gradients or learning rates. Parameter learning consumes losses and gradient signals under the procedure's declared scope. Admission of an experiential pair consumes the actual corrected position and actual category under the memory mechanism's predicate. None of these signals may be supplied from evaluator truth unless the phase authorizes it.

## Associative acquisition

Acquisition follows the oriented update law of [MC-04](../mechanisms/memory/associative/oriented-update.md) with the model's declared coefficient policy, connectivity and clipping profile, or the admission predicate of [MC-07](../mechanisms/memory/experience-bank/bank-admission.md) for a paired bank. The mechanism owns the law; the model owns the coefficient selection, the consolidation timing and the purpose of the memory.

A preservation phase prohibits acquisition, forgetting and any content-changing consolidation. Zeroing the remembering coefficient alone is insufficient, because retention-times-memory writes remain; even unit retention with zero remembering does not authorize a content-changing boundary clipping ([memory preservation](../mechanisms/memory/foundations.md#memory-preservation)).

## Associative update coordination

The three effects of a retained memory are distinguished:

| Effect              | Meaning                                                              |
| ------------------- | -------------------------------------------------------------------- |
| Memory admission    | New permitted experience enters retained memory.                     |
| Memory modification | Existing associations are updated, decayed, clipped or consolidated. |
| Memory retention    | Existing content is preserved unchanged.                             |

Coordination declares which effect occurs in each phase. Gradient-based parameter updates, optimizer updates and recurrent evolution are separate effects; a coordination step may order them but does not merge them. A read-only memory remains a differentiable input where the objective permits: freezing stored values does not require disabling through-read gradients.

## Parameter and memory update coordination

A parameter update and an associative write have different commit boundaries. An optimizer step commits only the declared parameter set; an associative write commits retained memory. Where an update changes a parameter that interprets retained memory, the compatibility rule applies before reuse ([RCMM retained state](../models/rcmm/retained-state.md#memoryparameter-compatibility)). Entry growth is admission-driven, not a periodic write requirement.

## Associative consolidation

Consolidation incorporates accumulated associative contributions into carried memory under the model-declared window and clipping profile. Without intermediate clipping, repeated recurrence over a window of length $B$ satisfies

$$
M_B=\left(\prod_{j=1}^{B}\lambda_j\right)M_0+\sum_{i=1}^{B}\left(\prod_{j=i+1}^{B}\lambda_j\right)D_i,
$$

with the empty product equal to one. Clipping placement is scientific: stepwise clipping and window-boundary clipping give different results, and factorization alone does not establish equivalence under a changed clipping or gradient schedule ([consolidation profiles](../mechanisms/memory/associative/oriented-update.md#memory-consolidation-profiles)). Consolidation is not biological hippocampal–cortical consolidation.

Consolidation is a candidate permitted learning phase that may transform experiential knowledge into other retained representations; the transformation, updated parameters and memories, supervision source and preservation claims must be explicit, and it is not a query-time exception to a task's retention rule.

## State and lifecycle

New environments clear environmental memory and histories while learned parameters persist. Same-environment continuation carries memory; a truncation boundary detaches gradient history without erasing retained values. Restoration requires compatible interpreting parameters and context. Duplication, selective perturbation and consolidation are conditional capabilities where the mechanism and investigation support them.

## Configuration responsibilities

Coefficient policy (constant or ramp), ramp lengths and counter identity, consolidation window, clipping profile and bounds, admission threshold and stabilization and the declared preservation phases are model-owned settings with no universal defaults. The mechanism validates domains; the model declares when accumulated contributions enter carried memory, including any partial-window boundary. A missing required selection or an unsupported policy fails before memory changes.

## Verification

Checks shall distinguish an authorized associative write, an unauthorized write in a restricted phase, a parameter update, a read-only retained value and a checkpoint restoration. They shall verify that truncation detaches without erasing, that preservation blocks acquisition and forgetting together, and that clipping placement matches the declared profile. Executable probes remain a detailed-design obligation.

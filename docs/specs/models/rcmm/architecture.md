# Computational architecture

**Specification ID:** `models.rcmm.architecture`  
**Depth:** D2 logical and scientific definition.

This document defines how RCMM composes acquisition, retained knowledge, reasoning and control. The scientific identity remains with the [formulation](formulation.md); the equations of reasoning, acquisition and state permissions remain with their owners.

## Information inputs and outputs

Inputs during acquisition are the actual ordered experience of one environment and a fixed compatible parameter context. Inputs during reasoning are the retained compatible knowledge $\mathcal K_T$, a permitted query initialization and the transient reasoning state. Outputs are the revised candidate $\hat\tau_k$, the control decision and, on submission, a complete candidate for task assessment. No physical-position identifier, semantic graph, external goal vector or evaluator feedback is supplied to the model.

## Computational composition

The model composes compatible representation and experiential-memory mechanisms from the selected TEM-t operational member, GRU-based recurrent reasoning and a control mechanism under MCFG-04 resolution.

| Adaptation boundary                                                | Scientific contract to preserve or complete                                                                                      |
| ------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------- |
| Actual experience → structural/positional computation              | Preserve the selected acquisition formulation and permitted sensory and action interpretation                                    |
| Structural/positional representation → experiential bank           | Preserve compatible keys, values, admission of actual experience and interpreting context                                        |
| Memory retrieval → working computation                             | Define retrieved-information meaning, feature construction and GRU invocation per segment                                        |
| Working computation → controller                                   | Define permitted observation construction, availability and timing and state/learning effects independently of the input adapter |
| Working computation → value or reward-prediction head, if selected | Define prediction meaning, authorized signals and update scope; no head is selected here                                         |
| Working computation → candidate decoder                            | Define complete revisable-route representation and decoding, limit and failure semantics                                         |
| Controller → internal computation                                  | Map decisions to permitted segment/submission effects without environmental movement or memory admission                         |

For example, a linear map, an MLP or a context-dependent gate could adapt retrieved information for the same recurrence; a gate of the form $g_\phi(r_k,h_k)\odot P_\theta(r_k)$ additionally requires an authorized working-state input and a valid invocation point. RCMM owns these scientific features, ordering and effects; none of the alternatives, extra inputs or learning effects is selected by the illustration.

## Computational adaptation

Adaptation responsibility is allocated by the knowledge expressed. The binding owns task/native correspondences; RCMM owns the model-internal composition; learning execution owns authorized optimizer effects; mechanisms own their laws. An adapter that changes the information dependencies or computational responsibility changes the model formulation and requires an identified alternative, not a configuration flag.

A compatible mechanism substitution requires preserved guarantees, permissions, lifecycle and interpretation, not merely equal width or a familiar name ([compatibility dimensions](../../mechanisms/contract.md#computational-composition)).

## Acquisition and reasoning correspondence

Acquisition and reasoning share the compatible representation and memory mechanisms but not their state effects. Acquisition admits actual experience and evolves corrected position and bank; reasoning reads the retained bank and evolves only transient hypothetical state. The correspondence from acquisition to reasoning is the retained compatible knowledge set $\mathcal K_T$; no predicted observation, route or trajectory is admitted into it.

No inherited four-output movement-head parameter count or movement-index feature dimension establishes integrated-model dimensions. Feature construction, the GRU invocation and candidate decoding remain to be defined before executable integrated-model readiness.

## Retained knowledge and reasoning correspondence

Retained knowledge comprises the bank, the corrected endpoint, the endpoint sensory encoding and the parameter context needed to interpret them ([retained state](retained-state.md)). Query initialization restores that compatible set and resets transient reasoning, candidate and controller state. A change to any interpreting parameter requires reacquisition, restoration of compatible context or an explicit compatibility guarantee before the retained knowledge may be reused.

## Reasoning and controller correspondence

The controller observes only permitted model-derived representation constructed from the transient computation; it never observes task truth, semantic graphs or evaluator feedback. Its decision affects whether another segment executes and whether the current candidate is submitted; it may not move in the environment, admit memory or read evaluation. The controller's architecture and observation mapping await MCFG-04 resolution; RCMM may define the dependent composition beforehand, but reliance on a controller requires computation-control qualification ([cognitive control](control.md)).

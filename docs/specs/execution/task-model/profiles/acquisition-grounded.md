# Acquisition-grounded routing

**Specification ID:** `execution.task-model.profiles.acquisition-grounded`  
**Depth:** D2 logical and scientific definition.

The Prospect–RCMM profile binds an acquisition phase that grounds the model in one environment to independent queries that reason from that retained knowledge and submit a complete candidate. Prospect owns the problem, the semantic conditions and the assessment; RCMM owns computation and state permissions.

## Scientific definition

Acquisition supplies the compatible bank, corrected endpoint, actual endpoint sensory evidence and interpreting context. Each independent query restores that context, initializes transient reasoning, candidate and controller state and submits a complete candidate under the model's own termination. Task assessment is independent and occurs after submission ([RCMM architecture](../../../models/rcmm/architecture.md)).

## Applicability and compatibility

The profile applies to the selected RCMM formulation and a compatible Prospect variant. Acquired history, endpoint and resources must match the query's declared conditions; mismatched history or endpoint, changed relevant realizations or unsupported acquisition conditions block applicability. Equal observation labels prove no correspondence. Integrated native decoding and timing correspondence remain open until the complete revisable-candidate contract is resolved.

## Information projection

| View                             | Permitted information                                                                                 | Withheld information                                                                                                  |
| -------------------------------- | ----------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------- |
| Permitted acquisition experience | The actual ordered observations and actions of the identified history and their boundaries            | Evaluator truth beyond the task's authorized acquisition feedback                                                     |
| Permitted query information      | The restored compatible knowledge, the permitted query initialization and the model's transient state | Physical start identifier, true semantic graph, optimal route, reward, completion signal and any evaluator capability |

Query-phase access exposes neither privileged live task objects nor simulator capabilities. Physical colocation is permitted, but every reachable path retains the same logical restriction.

## Scientific correspondence

Observation-category mapping preserves the sensory vocabulary; movement-action mapping preserves directional meanings; semantic-goal mapping preserves the task's semantic categories without supplying an internal semantic-progress state. Acquisition-endpoint correspondence associates each query with its authorized history and endpoint condition. The relation declares which history and conditions license each query; several queries may share a history while retaining independent working-state identities.

## Input adaptation

Adaptation prepares the compatible endpoint and bank for the model's query initialization. It may not supply an externally computed goal vector, a semantic graph, a progress state or an oracle hint. Model-internal retrieval and feature construction belong to RCMM, not to the binding.

## Prediction correspondence

A query's native output is a complete candidate route interpreted by the task from the actual acquisition endpoint. Executed reasoning segments are not replay steps, environment steps or candidate movements, and the submitted candidate is not a trace of internal decisions. The binding passes $B$, executed-segment $K$, candidate movement count $N$, controller and decoder identities, declared limits, policies, randomness and the actual termination reason to records.

## Output interpretation

The submitted complete candidate is preserved exactly as produced, including any model-driven revisions. No oracle completion callback, prefix selection or repair is available. Empty-route semantics belong to the task's initially-satisfied goal interpretation. A forbidden write or feedback path invalidates the affected assessment rather than becoming an ordinary wrong answer.

## Lifecycle correspondence

- **Acquisition initialization.** A declared acquisition initial state under frozen parameters and an empty compatible bank.
- **Acquisition completion.** Consumption of the identified complete ordered history; interruption before the endpoint cannot masquerade as completed acquisition.
- **Retained-context compatibility.** Bank, endpoint and interpreting parameters are restored together; incompatible restoration is rejected.
- **Independent-query initialization.** Restore compatible immutable knowledge, reset transient reasoning, candidate, controller state and $K$, and remove previous-query feedback.
- **Reasoning continuation.** CONTINUE executes another reasoning segment with permitted retrieval and candidate revision; no memory write, environmental execution or evaluator feedback.
- **Candidate submission.** HALT or budget exhaustion submits the current complete candidate for independent assessment.

## Configuration contract

The profile requires the selected RCMM formulation, the authorized acquisition history and endpoint, compatible resources and the derived or supplied sensory, directional-action and semantic-category correspondences. Timelines, access permissions, no-repair and mandatory lifecycle effects are fixed. Trainable-parameter selection belongs to learning execution, and the binding enforces the model's information and state permissions.

## Verification

Verification shall distinguish acquisition from complete-route prediction and internal reasoning from interaction; audit every query access and persistence path for knowledge and working-state separation; and confirm that no retrieval callback, batch field, reward or diagnostic leaks privileged information. Previous-query state, caches and auxiliary losses are reviewed explicitly. Extended integrations and unqualified controllers remain outside this profile's acceptance.

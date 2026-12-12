# Prospective reasoning

**Specification ID:** `models.rcmm.reasoning`  
**Depth:** D2 logical and scientific definition.

RCMM reasoning constructs and revises a complete hypothetical route from retained knowledge, without environmental movement or evaluator feedback. The selected recurrent mechanism is [MC-12](../../mechanisms/recurrence/gru-recurrence.md); retrieval uses the compatible mechanisms of the selected TEM-t operational member.

## Memory-grounded reasoning formulation

With fixed retained knowledge $\mathcal K_T$ and transient state $h_k$, a reasoning segment computes

$$
h_{k+1}=F_\theta(h_k,\mathcal K_T),\qquad \hat\tau_k=D_\psi(h_k,\mathcal K_T).
$$

The segment may retrieve, reconsider, generate an alternative, or refine or replace the candidate; the candidate is not an append-only history of committed movements. The exact mapping $F_\theta$, the feature construction and the decoder $D_\psi$ remain open scientific decisions; the historical local movement head does not define $D_\psi$.

## Memory retrieval and feature composition

Retrieval reads the retained bank at a permitted hypothetical position and returns sensory evidence; the reading law and bank semantics are the compatible TEM-t member's ([MC-08](../../mechanisms/memory/experience-bank/position-key-attention.md)). Feature composition determines what the recurrent mechanism receives. A linear map, an MLP or a context-dependent gate are admissible adaptations only when declared; the retrieved-information meaning, the feature construction and the invocation point must be defined before execution. No retrieval may write to memory during a rollout.

## Recurrent working-state computation

The selected cell is MC-12: with feature $v$ and carry $w$, $z$ and $d$ are sigmoid gates, $\tilde w=\tanh(W_vv+U_v(d\odot w)+b_v)$ and $w'=(1-z)\odot w+z\odot\tilde w$, with reset before the recurrent matrix. The working coordinates carry no prescribed semantic-state interpretation or simplex constraint, and no advancement rule is inserted into the recurrence. Feature dimensions and the carry initialization belong to the model formulation; the historical $w_0=0$ is not a universal rule.

## Learned semantic reasoning

The selected initial formulation requires the model to learn to represent and utilize semantic relationships through its computational mechanisms. It does not prescribe an explicit semantic adjacency matrix, a categorical semantic-progress state or a task-specific advancement rule as an internal mechanism ([formulation](formulation.md#selected-scientific-scope)). Task graphs, transition matrices, search and product states may construct datasets, references and evaluation evidence, but they are scientific instruments, not model inputs and not mandatory neural mechanisms. Learned recurrence, retrieval and readouts must discover useful context; no externally computed semantic-progress state enters the features.

## Candidate route representation

A candidate is a complete variable-length hypothetical route interpreted by the task from the acquired endpoint. Its representation, initialization and capacity are open. A candidate may be revised, replaced or shortened; it is not acquired experience and it is never committed to environmental memory.

## Candidate construction and revision

A CONTINUE executes one complete segment and permits decoding and revision of the candidate. Revision is model-driven: the model may shorten a route, replace a prefix or propose an alternative. Repair, insertion or replacement driven by evaluator truth is forbidden. The submitted candidate is the current candidate at submission, not a trace of internal decisions, and candidate length is independent of the number of executed segments.

## Complete-candidate decoding

Decoding must produce a complete candidate whose validity, completion and optimality are assessed by the task after submission ([Prospect](../../tasks/prospect.md)). The mechanism that decodes must declare initialization, completion criteria, representational capacity and finite decoding and work limits independently of the segment budget $B$. Movement and completion readouts inherited from the historical baseline are candidate scope only and do not define the integrated decoder.

## Decoding limits and failure semantics

Finite decoding and work limits, and the disposition of decoding failure, are required before execution; their values and semantics remain open. A failure to decode a complete candidate is not silently repaired or converted into a valid empty route. Empty-route semantics belong to the task's initially-satisfied goal interpretation, not to the decoder.

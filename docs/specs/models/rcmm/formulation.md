# Scientific formulation

**Specification ID:** `models.rcmm.formulation`  
**Depth:** D2 logical and scientific definition.

The Relational Cognitive Model with Memory (RCMM) is a computational cognitive model investigating how acquired relational knowledge is represented, retained and used to construct goal-directed solutions. This document owns its scientific identity, hypotheses and selected scope; composition is defined in [computational architecture](architecture.md), the reasoning laws in [memory-grounded reasoning](reasoning.md), state permissions in [retained state](retained-state.md) and learning in [learning](learning.md).

## Scientific definition

RCMM investigates the acquisition, representation, retention and utilization of relational knowledge through the coordinated interaction of representation, experiential memory, reasoning and cognitive control mechanisms.

Its central scientific hypothesis is that previously acquired knowledge can be retrieved, transformed and compositionally integrated through internal cognitive computation to construct goal-directed solutions beyond directly experienced situations. Memory is a defining scientific characteristic, not an auxiliary mechanism. The identity and hypothesis are independent of any particular task, neural architecture, memory representation or learning procedure.

RCMM draws inspiration from complementary computational functions associated with entorhinal cortex, hippocampus, prefrontal cortex and basal ganglia, without requiring literal neurobiological correspondence. These names designate hypothesized computational functions, not anatomical modules, a software decomposition or a validated neuroscience theory.

[Prospect](../../tasks/prospect.md) independently owns the scientific problem, information-access conditions, expected solutions and evaluation; RCMM owns the computation investigated through Prospect and potentially other compatible tasks. The initial composition is the Prospect–RCMM binding ([binding profile](../../execution/task-model/profiles/acquisition-grounded.md)) within the `prospective-reasoning` investigation.

**Scope and maturity.** RCMM is an independent scientific model. The pre-controller TEM-t/GRU baseline is retained as historical comparison only, not as the initial scientific contract. The revised intended MCFG-05 integration of a qualified BG-inspired control mechanism is a selected scientific direction whose operational contracts are pending. Neither direction nor baseline establishes complete EC–HPC–PFC–BG integration or empirical validity.

**MCFG-05 decision dispositions.** The corrected integrated formulation records the following dispositions; unresolved items remain at this owner.

| Decision                                    | Recorded disposition                                                                                                                                                                                                                                                                                                                       |
| ------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| a/b/f — Metareasoning and segment semantics | RCMM is a memory-grounded bounded metareasoning process; CONTINUE executes another internal reasoning segment and HALT submits the current candidate; neither executes a route. The one-movement-per-CONTINUE proposal and its movement-cost objective are rejected.                                                                       |
| c — Integrated configuration and adaptation | Acquisition uses the compatible TEM-t mechanisms, MC-12 remains the selected recurrent machinery, and the adaptation boundaries from experience to representation, bank, retrieval, working computation, controller and candidate decoder are declared. Feature construction, candidate decoding and controller state mapping remain open. |
| d/g — Parameter and state permissions       | Environmental acquisition freezes learned parameters and uses actual experience only; independent inference preserves the compatible knowledge context and evolves only transient reasoning, candidate and controller state; a controller-only learning arm is preserved.                                                                  |
| e/h — Reward, progression and qualification | A proposed quality-minus-effort objective with explicit nonnegative cost and independent quality, effort and candidate-length accounting; computation-control qualification gates reliance on the controller.                                                                                                                              |

Open at this owner: complete candidate representation and decoding, initialization and halting timing, controller observation mapping, reward mapping, credit assignment and update profiles.

**Corrected investigation hypothesis.** Acquired relational knowledge can support iterative prospective reasoning through recurrent interactions between memory retrieval and working-state computation, while reinforcement-based cognitive control learns to allocate reasoning effort according to expected improvements in solution quality and computational cost. Acquisition and representation, knowledge-grounded reasoning and adaptive cognitive control are independently investigable capabilities; no complete HRM architecture is required.

**Computational foundations.** RCMM composes compatible representation and experiential-memory mechanisms from the selected EHP TEM-t operational member, GRU-based recurrent reasoning ([MC-12](../../mechanisms/recurrence/gru-recurrence.md)), and the reinforcement-based computation-control direction investigated through HRM-RL (candidate [MC-14](../../mechanisms/control/reinforcement-control.md)). HRM-ACT is the reference computation-control baseline for HRM-RL, not an RCMM component. RCMM neither specializes nor depends on the complete TEM-t, HRM-ACT or HRM-RL models. Controller integration remains subject to MCFG-04 scientific resolution, compatibility and empirical qualification.

## Scientific foundations

The references below are incorporated from the author-supplied scientific rationale; their full texts, quantitative findings and source implementations have not been independently audited in this revision. They motivate functional hypotheses rather than validate RCMM equations or a literal binary biological controller.

| Foundation                                                                          | Relevance and limit                                                                                                                                                                                                                                                            |
| ----------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Johnson and Redish (2007); Pfeiffer and Foster (2013)                               | Prospective trajectory representations motivate considering alternatives without executing them; not evidence for a particular decoder.                                                                                                                                        |
| Shin, Tang and Jadhav (2019); Schmidt et al. (2019); 2021 multiple-time-scale study | Motivate recurrent memory–working-state interaction; no unique anatomical or computational implementation follows.                                                                                                                                                             |
| Mattar and Daw (2018)                                                               | Normative theory of useful memory access, not direct proof of RCMM control.                                                                                                                                                                                                    |
| Schultz, Dayan and Montague (1997); O'Reilly and Frank (2006)                       | Reward-prediction-error and reinforcement-based working-memory gating foundations; gating is not identical to binary stopping.                                                                                                                                                 |
| Shenhav, Botvinick and Cohen (2013); Lieder et al. (2018); Westbrook et al. (2020)  | Theoretical and human experimental motivation for benefit–cost control of computation; theory is distinguished from empirical causal scope.                                                                                                                                    |
| Jensen, Hennequin and Mattar (2024)                                                 | Primary computational foundation alongside TEM, TEM-t, HRM and PBWM: recurrent planning with adaptive effort. Its planning-and-acting setting differs from RCMM's isolated prospective inference; it does not automatically replace the selected GRU or determine the decoder. |

Replay also supports nonprospective functions. Gillespie et al. (2021) is cited as task-dependent counterevidence to a universal immediate-choice interpretation; exact bibliographic provenance and full-text appraisal remain outstanding. Agreement among these references is not established scientific consensus and does not prove that replay necessarily predicts the next choice.

**Extended integration hypothesis — outside initial acceptance.** An integrated model may draw on complementary principles: EC-inspired representation of structural, spatial and sensory relationships; HPC-inspired acquisition, retention and retrieval of experiential associations; PFC-inspired iterative goal-directed working computation; and BG-inspired evaluation, selection or gating of permitted operations. The selected subsystem performs the operation itself. Retrieval and reasoning may interact repeatedly; this is not a mandatory execution pipeline. A selected operation may continue reasoning, retrieve, update working state, simulate a transformation, revise a strategy or halt. Simulation cannot acquire new environmental facts or commit query-derived knowledge to environmental memory in a restricted Prospect query ([extended integration](extended-integration.md)). The complete extended candidate is not required for Prospect, and RouteBind is no prerequisite.

## Selected scientific scope

**Author-directed correction (MCFG-05a/b/f):** RCMM is a memory-grounded bounded metareasoning process. Prospective solution refinement, cognitive control and environmental execution are distinct. CONTINUE executes another internal reasoning segment; HALT submits the current candidate; neither executes a route in the environment. This supersedes the one-movement-per-CONTINUE proposal and its movement-cost objective as a scientific correction, not an implementation clarification.

**Retained knowledge and transient computation.** Acquisition retains $\mathcal K_T=(\mathcal B_T,e_T,x_T,\theta)$ with its compatible interpreting context. During independent inference $\mathcal K_k=\mathcal K_T$. Let $h_k$ be transient reasoning state (permitted hypothetical positional, retrieval and GRU working representations), $\hat\tau_k$ the current hypothetical route and $s_k$ the permitted controller observation. With the query implicit in initialization and the context fixed,

$$
h_{k+1}=F_\theta(h_k,\mathcal K_T),\qquad
\hat\tau_k=D_\psi(h_k,\mathcal K_T),\qquad
b_k\sim\pi_\phi^{\mathrm{BG}}(\cdot\mid s_k),\quad b_k\in\{\mathrm{CONTINUE},\mathrm{HALT}\}.
$$

Here $\theta$ denotes the compatible computation parameter context, including any separately declared reasoning parameter groups; the retained set includes all context needed to interpret memory. All parameters are fixed during independent inference. $s_k$ contains only permitted model-derived representations, never task truth, semantic graphs or evaluator feedback. Exact state mapping and compatibility with MCFG-04 remain open.

A segment may retrieve another association, reconsider a decision, generate an alternative, or refine or replace the candidate. Candidate length may decrease, remain equal or increase. The submitted candidate is not a history of committed movements. TEM-t acquisition and the selected GRU recurrence remain mechanism foundations, but the historical movement-conditioned recurrence and four-output local movement head do not define a complete revisable solution decoder.

### Segment-budget boundary

**Segment-budget boundary (timing selection pending).** Require explicit positive integer $B$, counting executed reasoning segments, with no numerical default. Initialize $K=0$, a declared transient $h_0$ and an empty candidate interpreted by the task from the acquired endpoint. Before each further segment the controller may HALT, submitting $\hat\tau_K$ without incrementing $K$. CONTINUE, permitted only while $K<B$, executes a complete segment, increments $K$ once and decodes the revised candidate. At $K=B$ the candidate is submitted as budget exhausted without a further control decision or synthetic HALT. Thus immediate HALT uses zero segments; at $B=1$ one CONTINUE uses one segment regardless of candidate length. Control decisions and decoder-token operations, if measured, have separate counters.

Record $K$, $B$, candidate movement count $N=|\hat\tau_K|$, learned halt versus forced budget exit and interruption or error separately. There is no structural identity between $K$ and $N$, and no bound on $N$ implied by $B$. HALT is not proof of goal attainment; exhaustion does not itself invalidate a candidate. Evaluator truth never repairs or selects an answer. Internal model-driven candidate revision is permitted; evaluator-driven repair is not. Independent evaluation occurs only after submission.

**Realization boundary.** Before executable integrated-model readiness, the model shall define how one segment constructs or revises a complete variable-length candidate; declare initialization, decoding completion, representational capacity and finite decoding and work limits independently of $B$, plus controller inputs and learning credit. Selecting a decoder architecture, replacing the GRU or importing full HRM to fill this scientific gap is not authorized by this formulation.

### Selected recurrent mechanism

**Selected recurrent mechanism.** [MC-12](../../mechanisms/recurrence/gru-recurrence.md) supplies the selected gated recurrent cell with reset before the recurrent matrix multiplication and candidate interpolation $w'=(1-z)\odot w+z\odot\tilde w$, motivated by Cho et al. (2014) and not an HRM or PBWM fidelity claim. Its use within a reasoning segment and its composition with the integrated decoder remain open.

**Learned semantic reasoning (Selected).** Prospect owns explicit semantic admissibility and dependencies, optional advancement and progression, movement and traversability, goal satisfaction, completion, solution validity and optimality, diagnostic examples and dataset-generation policies. Graphs, transition matrices, search and product-state representations may construct datasets, references and evaluation evidence; they are scientific instruments, not mandatory neural mechanisms.

In the selected initial RCMM formulation investigated on Prospect, the model shall learn to represent and utilize semantic relationships through its selected computational mechanisms. It shall not prescribe explicit semantic adjacency matrices, categorical semantic-progress states or task-specific advancement rules as internal reasoning mechanisms. The previously proposed admissibility matrix and the former semantic transition matrix, categorical context and advancement gate are not initial model obligations. Structured semantic mechanisms may be separately investigated as disclosed alternatives; their task-level use does not justify their neural adoption.

**Historical baseline boundary.** The pre-controller TEM-t/GRU prefix/STOP completion remains a historical comparison only ([historical completion](prefix-stop.md)). Its append-only restrictions, decision counts, STOP loss and associated scoped closure do not govern corrected MCFG-05.

## Scientific hypotheses and limitations

RCMM's claims are bounded as follows:

- The central hypothesis and the corrected investigation hypothesis are scientific questions under investigation; no empirical result establishes them.
- EC–HPC–PFC–BG integration is a candidate extended hypothesis outside initial acceptance; selecting a reference policy for its motivating sources does not establish an integrated reference model.
- Controller integration depends on MCFG-04 scientific resolution, compatibility and empirical qualification ([computation control](control.md)); failure or absence of qualification blocks that integration, not independent memory and reasoning work.
- Lost or insufficient acquired knowledge, invalid information access, representation incompatibility and reasoning failure are distinct explanations, and attribution requires the controls of [memory-dependence evaluation](../../experiments/evaluation/memory-dependence.md).
- Exact controller observation mapping, candidate decoding semantics, initialization and halting schedule, and learning algorithm remain open scientific decisions. Absence of a decision is not authorization to fill it by implementation convenience.

Scope exclusions — arbitrary prospective starts, historical positional restoration, variable external goals, hidden-obstacle acquisition, uncertain action frames, novel semantic composition in Prospect, whole-core cognitive reinforcement learning, frontopolar integration, consolidation and complete EC–HPC–PFC–BG integration — remain outside the initial baseline and require separate functional definitions before dependent development.

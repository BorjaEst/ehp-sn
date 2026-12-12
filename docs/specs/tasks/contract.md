# Task

**Specification ID:** `tasks.contract`  
**Depth:** D2 logical and scientific definition.

## Scientific definition

A **task** owns input applicability, instance construction, information access, outputs, solution validity and evaluation. It defines the computational scientific problem and its governing constraints; it does not own substrate generation, model computation or investigation selection. Tasks define grouping and independence constraints, experiments select partitions, and the dataset and interactive pathways enforce them ([partition integrity](../execution/data/partition-integrity.md)).

A task's information has scientific meaning independently of the model that later consumes it. Evaluation truth remains task-owned and is exposed to a model only through an explicitly permitted pathway ([information access](../foundations/science-arch.md#information-access)).

## Task formulation and configuration

| Level                    | Scientific responsibility                                                      | Example                                                       |
| ------------------------ | ------------------------------------------------------------------------------ | ------------------------------------------------------------- |
| Task formulation         | Defines the computational scientific problem and its governing constraints.    | Prospect investigates memory-based prospective reasoning.     |
| Task configuration       | Selects conditions within the task's declared permissible scientific scope.    | Selecting experiential or hybrid knowledge acquisition.       |
| Experiment configuration | Determines how a hypothesis is investigated within applicable task conditions. | Selecting a model, training procedure, or exploration budget. |

These are scientific-effect categories, not software types; one setting may serve task and experiment purposes.

**Requirement — Task formulation boundary:** Changes within a task's declared scientific scope shall be treated as configurations. Changes to defining scientific assumptions, information restrictions, or solution-validity semantics outside that permissible scope shall require an explicitly distinguished task formulation. This distinction shall not, by itself, require a new software class, implementation, or task name.

For example, Prospect permits several knowledge-acquisition regimes, but direct topology access during prospective reasoning requires a distinguished formulation ([Prospect](prospect.md)).

## Resource applicability

**Requirement — Task interpretation of scientific resources:** Tasks shall establish resource applicability, correspondence, interpretation and composition according to their scientific formulation. They may derive additional position and transition restrictions, movement costs, state-dependent conditions, objectives, supervision and evaluation rules from supplied resources. Such derivations shall preserve the original resources' guarantees and declared interpretation and shall not silently introduce incompatible behavior. In particular, task-specific movement may restrict baseline connectivity but shall not silently add connections. Derived costs shall preserve declared baseline cost meaning, distinguishing task additions from baseline costs. Resource composition shall check compatible domains or explicit correspondence, not merely matching shapes or labels ([cross-resource correspondence](../contracts/core/correspondence.md)).

Informative resource reuse: the same topology and field may support ground navigation excluding furniture and another task admitting it, unchanged. Construction and reference access need not be model-visible; sequential acquisition may still be required, without different substrate representations ([information access](../foundations/science-arch.md#information-access)).

**Illustrative derivation — restrictive navigation, not a mandatory API:** Let $G_B=(V,E_B)$ denote supplied baseline topology and $o:V\to\mathcal O$ a compatible total single-valued field. A task may define position admissibility $P_T(v,o(v),x)\in\{0,1\}$ and transition admissibility $R_T(u,v,o,x)\in\{0,1\}$, where $x$ is relevant task state. Then

$$
E_T(x)=\{(u,v)\in E_B : P_T(u,o(u),x)=1,\ P_T(v,o(v),x)=1,\ R_T(u,v,o,x)=1\},
\qquad E_T(x)\subseteq E_B.
$$

For example, one task can set $P_T(v,o(v),x)=0$ for table-labelled positions while another permits them. A supported key and door formulation can change $R_T$ when a key is acquired while leaving baseline topology and field assignments unchanged. This possibility neither adds interactive state to initial RouteBind or Prospect nor changes their selected progression rules. The illustration assumes total single-valued coverage; other field profiles require their own interpretation. It mandates no graph construction, state abstraction, universal environment class, obstacle abstraction, task hierarchy or transition-system framework.

**Requirement — Composable task resources:** Each task shall define the scientific information required by its formulation, applying the [scientific resource composition](../foundations/science-arch.md#scientific-resource-composition) requirement. That owner governs producer independence and the permission to compose supplied instances with external resources; task-specific applicability remains with the task.

| Component                   | Role      | Required independently supplied scientific information | External support / result                                          |
| --------------------------- | --------- | ------------------------------------------------------ | ------------------------------------------------------------------ |
| Dungeon                     | Substrate | None required                                          | dungeonGen / spatial topology                                      |
| ObsField                    | Substrate | Position domain                                        | Optional libraries / observation field                             |
| MazeHard                    | Task      | None required from substrates                          | Sapient dataset / benchmark dataset                                |
| Arena                       | Task      | Topology + observation field                           | Optional generation tools / experience dataset                     |
| ShortestPath (illustrative) | Task      | Spatial topology                                       | Optional pathfinding tools / problem dataset                       |
| RouteBind                   | Task      | Topology + observation field + semantic graph          | Optional support / problem dataset                                 |
| Prospect                    | Task      | Topology + observation field + semantic graph          | Optional support / acquisition experience and prospective problems |

The illustrative ShortestPath task is not a mandatory initial component. It could select start/goal pairs from supplied topologies, control solvability and difficulty, and retain externally computed optimal references $D_T=\{(q_i,y_i^*)\}_{i=1}^N$, where $q_i=(G_i,s_i,g_i)$ and $y_i^*\in\mathcal S^*(q_i)$. The task would remain responsible for reference validity. Compatibility with HRM must be established when dimensions, representations or output semantics change ([task–model binding](../execution/task-model/foundations.md)).

## Problem construction

Task construction establishes identified problems from applicable resources, resolves initial conditions, objectives, constraints, permitted views and reference roles, and produces the task's dataset and evaluation specification. A problem references the exact task formulation and the resource realizations it uses. Construction may derive evaluator-only views from retained resources without duplicating scientific identity or granting model access. Model-independent task assessment does not require the selected model implementation.

## Information inputs and outputs

**Prepared-task output and evaluation composition.** Every initial dataset-first task produces a prepared scientific task instance: a scientifically typed dataset, dataset and problem identities, scientific meaning and conditions, resource correspondence and provenance, access declarations and an evaluation specification. Applicable references and supervision are provided or referenced with distinct roles and visibility. Reward and interaction capabilities are optional. These logical obligations do not require one enclosing object or embedding every resource and evaluator in the dataset.

| Task                      | Applicability / construction                                                                     | Dataset, problem and answer                                                                                    | References / evaluation composition                                                                                             |
| ------------------------- | ------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| [Arena](arena.md)         | Resolve topology and field, movement policy, timing and episode boundaries                       | `EpisodicExperienceDataset`; observation prediction; categorical prediction                                    | Aligned next observation; prediction correctness and declared masks or population; reward not initially required                |
| [RouteBind](routebind.md) | Resolve topology, field and semantic graph, start and objective, corpus evidence                 | `ProblemDataset` routing profile; semantic–spatial routing; ordered route                                      | Applicable optimum and waypoints; endpoint and spatial validity, semantic progression, length and constrained optimality        |
| [Prospect](prospect.md)   | Establish acquisition regime and sufficiency, query endpoint and history                         | Experience and `ProblemDataset` linked by acquisition–query correspondence; prospective routing; ordered route | Applicable optimum and acquisition context; shared route checks with distinct evidence and information permissions              |
| [MazeHard](mazehard.md)   | Authorized acquisition, source and partition correspondence, layout and reference interpretation | `ProblemDataset` routing profile; explicit spatial routing; marked cells interpreted as route                  | Benchmark reference; interpretability then endpoint and spatial validity, length and optimality; exact-label reporting separate |

The problem information contracts govern interpretation of ordered positions or compatible movements as a candidate answer; completeness and validity remain task judgments. Reusable spatial traversal computations can check membership, permitted adjacency, applicable endpoint conditions and semantic progression, count unit movements, and compare with a qualified optimum for the same constrained problem. Prediction correctness first resolves vocabulary and prediction or target timing. Justified generic computations belong in `ehp-sn`; concrete applicability, criterion selection and acceptance composition belong in `ehp-research`. MazeHard owns mask interpretation and source-label evaluation; neither is a generic spatial check.

Assessment identifies problem and answer, evaluation definition, relevant realizations, measurements, acceptance judgments and reasons ([contract conformance](../contracts/core/conformance.md)). Uninterpretable answers, invalid routes, missing references and inapplicable measurements remain distinguishable; no fabricated optimum or numeric success substitutes for unavailable evidence. Valid alternative optima remain acceptable independently of canonical supervision. Scalar quality does not replace scientific measurements; [aggregate evaluation](../experiments/evaluation/aggregation.md) owns aggregation. Bindings consume permitted views and preserve answer correspondence; a reference link does not authorize model access.

| Task      | Construction dependency and publication guarantee                                                                                                                                         | Failure / boundary responsibility                                                                                                                                                                                                         |
| --------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Arena     | Compatible topology and field + trajectory policy → ordered actual experience, final target and declared boundaries, resource and randomness context                                      | Task rejects unsupported movement, field or starting conditions; records completed transitions on interruption or no movement without fabricating a full requested trajectory.                                                            |
| RouteBind | Explicit spatial problem + hidden fixed semantic graph + authorized training evidence → identified routing problem, reference and evaluation, and initial evidence-sufficiency assessment | Task owns actual-world validity, waypoint meanings and common-optimum witness; model projection excludes hidden graph and oracle capabilities. Tied optima do not invalidate evidence merely because the oracle selected a different one. |
| Prospect  | Actual acquisition history + endpoint context + legitimate prior family + hidden scientific environment → prospective problem with sufficiency and exposure judgments                     | Task and evaluator assess epistemic conditions; binding and model receive only permitted endpoint knowledge. Insufficient or unknown evidence is not model failure. Query prediction is not environmental experience.                     |
| MazeHard  | Authorized identified dataset and source records → source-preserving problem, reference and partition interpretation → explicit-maze input and separate source and EHP evaluation         | Task detects corrupt source correspondence or uninterpretable masks; alternate optima, detours and benchmark exact-label discrepancy retain distinct meanings. No substrate files or permissions are invented.                            |

For bounded RouteBind, an evidence-sufficiency record identifies the declared finite candidate graph family, permitted training evidence including optimality and waypoint meanings, the consistent family, actual-graph inclusion, candidate-answer correspondence and common-optimum conclusion with witness or reason for failure. The task's evidence checker may inspect privileged truth solely to verify consistency and actual inclusion; its proof must establish what permitted evidence entails, not let hidden truth eliminate otherwise admissible hypotheses. In the selected finite edge-witness regime the already defined positive and negative contexts justify edge decisions; this is not a new inference requirement on the model.

For bounded Prospect, the corresponding record identifies the finite grid and support family and transformations, actual replay and legitimate prior constraints, semantic-evidence condition, grounded endpoint correspondence, relevant allowed and absent movements, nonempty admissible interpretations and common optimum. Novelty is a separate query-eligibility judgment using the complete relevant exposure scope and all-optima criterion ([generalization and exposure](../experiments/evaluation/generalization-exposure.md)). A success in the actual environment alone proves neither sufficiency nor novelty. An undetermined witness or eligibility result prevents the dependent claim; it is not silently discarded from a declared population or recoded as model failure.

## Scientific identity and provenance

Tasks preserve unchanged input identities and establish the identities and context of constructed datasets, problems, experiences and reference information under the identity rules of [scientific identity](../contracts/core/identity.md). Logical containment and scoped references suffice: a problem or episode identifier can be local to an identified dataset, without a UUID or separate file for every record. Scientific truth retained for interpretation or evaluation is not thereby a model input.

| Task      | Required identity / context relationships                                                                                                                                                                                                                 | Preservation and change consequences                                                                                                                                                                                                                                                                                                                                                                               |
| --------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Arena     | Experience dataset → topology, observation-field realizations and domain/vocabulary correspondence; episodes → ordered steps, boundaries, effective generation settings and randomness                                                                    | Additional generated experience creates a new dataset while preserving unchanged resources. Reuse by another model or experiment preserves dataset identity. Environment conditions distinguish (topology, field): changing observations is not changing topology. Final observation remains the final movement's target; retained position truth stays privileged.                                                |
| RouteBind | Problem → spatial topology, field, hidden semantic graph, start and goal and applicable correspondence; reference routes and waypoint supervision → owning problem                                                                                        | New start or goal changes the problem; another optimal reference can preserve the problem but changes reference information. The selected initial regime keeps the semantic graph fixed across partitions while varying appropriate spatial realizations and queries. New UUIDs alone do not establish new scientific conditions or absence of overlap.                                                            |
| Prospect  | Scientific environment resources → acquisition experience and history and endpoint → prospective problem; retained state, when referenced, → acquisition, compatible model and parameter context and intervention; prediction → query, run and assessment | Same experience can produce different retained representations in different model conditions. Extended experience or memory removal changes the retained condition; read-only rollout preserves acquired context and evolves transient state without new persistent resource identity at every step. Physical endpoint and environment truth is evaluator-side, not supplied by an experiment record to the model. |
| MazeHard  | Identified external dataset and revision → source-record correspondence, problem, reference answer and partition definition; prepared view → those meanings                                                                                               | Lossless conversion or tokenization preserves problem identity. Walls, start or goal changes create a new problem; another optimal answer changes reference information, not necessarily the routing problem. Filtering creates an identified derived dataset or selection; changed membership creates a new partition definition. No separately materialized topology or domain artifact per maze is required.    |

Problem identity, supervision identity, dataset membership and partition identity are distinct scopes. Experiment runs reference these conditions and their transformations rather than replacing resource identities with run identifiers ([experimental record](../contracts/experiment-record.md)).

## Information availability

Tasks distinguish construction inputs, acquisition experience, model-visible inputs, supervision, reference solutions and evaluation-only truth. Availability is not permission: construction-time availability does not authorize model exposure. All model-facing pathways shall enforce the task's phase-specific restrictions ([REQ-0002](../foundations/science-arch.md#information-access)). Exact phase protocols and prediction-time input alignment belong to the task and its concrete binding, not to a universal interface.

## Solution semantics

A task defines what counts as a solution, when it is complete, and which alternatives it accepts. The initial routing tasks use the shared route semantics of [routing formulations](routing.md): joint spatial and semantic validity, categorical ordered progression, first-goal completion, complete-route answers, alternate-solution acceptance, normalized quality and evaluation-domain distinctions.

Validity, quality and efficiency are distinct assessments. Multiple answers may be valid, and several may be equally optimal. A valid but longer route remains valid with lower quality. The task owns validity and quality; the learning procedure owns how authorized feedback is used.

## Problem solvability

_Objective (structural) solvability_ means that a valid solution exists in the actual environment. _Epistemic solvability with certainty_ means that permitted information is sufficient in principle to identify one solution valid under every admissible interpretation of that information. Neither guarantees model success. A route problem can be structurally solvable yet epistemically underdetermined. The formal certainty criterion and its common-optimum extension are defined in [common-optimum evidence](routing.md#common-optimum-evidence).

## Solution-space properties

Solution-space properties characterize the multiplicity and separation of valid and optimal answers within a declared candidate space. Route-specific quantities, including valid-solution multiplicity, optimal-solution multiplicity and the optimality gap, are defined in [routing solution-space properties](routing.md#routing-solution-space-properties). Valid walks may be infinite in number because of cycles; any count or gap claim must identify route equivalence, length bounds or other restrictions defining its candidate space.

## Solution assessment

Assessment compares a submitted answer with the task's validity and quality semantics, using references where required. It distinguishes:

| Failure category              | Scientific distinction / evidence needed                                                                                            |
| ----------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| Structural impossibility      | No accepted solution in the actual environment; distinguish from an evaluator defect.                                               |
| Epistemic underdetermination  | Admissible interpretations share no accepted answer, even if each has solutions; lack of a common optimum is a separate limitation. |
| Acquisition failure           | Sufficient evidence was made available but not successfully learned.                                                                |
| Retention failure             | Relevant acquired knowledge was subsequently lost or altered.                                                                       |
| Inference failure             | Retained relevant knowledge was not correctly utilized.                                                                             |
| Solution construction failure | The model did not express an accepted solution in the task's output meaning.                                                        |

These are diagnostic distinctions, not automatically identifiable, mutually exclusive result codes. Controlled interventions may be necessary to separate them from one another and from implementation or access failures. Evaluation validity and scientific conclusions belong to [scientific evaluation](../experiments/evaluation/methodology.md) and [experimental records](../contracts/experiment-record.md).

## Task assessment exchange

A task assessment identifies its subject, the governing task definition and evaluation clauses, the intended use where relevant, the checked scope, result, reasons and evidence or missing dependencies. It keeps interpretability, validity, optimality and evaluability as separate judgments. An assessment may be reused only while the problem, answer correspondence, evaluation definition and relevant resource realizations remain unchanged. Concrete diagnostic interfaces and check implementations remain detailed-design work.

## Task outcome and failure attribution

Failure categories are diagnostic distinctions, not automatically identifiable, mutually exclusive result codes. Controlled interventions may be necessary to separate them from one another and from implementation or access failures.

| Failure category              | Scientific distinction and evidence needed                                                                                         |
| ----------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Structural impossibility      | No accepted solution in the actual environment; distinguished from an evaluator defect.                                            |
| Epistemic underdetermination  | Admissible interpretations share no accepted answer even if each has solutions; lack of a common optimum is a separate limitation. |
| Acquisition failure           | Sufficient evidence was made available but not successfully learned.                                                               |
| Retention failure             | Relevant acquired knowledge was subsequently lost or altered.                                                                      |
| Inference failure             | Retained relevant knowledge was not correctly utilized.                                                                            |
| Solution construction failure | The model did not express an accepted solution in the task's output meaning.                                                       |

Evidence availability, model competence and evaluation validity remain independently assessed; a model failure under sufficient evidence is an empirical outcome, and invalid controls or defects are not negative evidence about the hypothesis.

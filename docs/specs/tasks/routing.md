# Routing formulations

**Specification ID:** `tasks.routing`  
**Depth:** D2 logical and scientific definition.

This document owns the shared scientific semantics of spatial and semantic–spatial routing used by [RouteBind](routebind.md), [Prospect](prospect.md) and, for its spatial part, [MazeHard](mazehard.md). It defines validity, progression, output meaning, quality and evidence sufficiency. Concrete tasks select and configure these semantics; they do not duplicate them.

## Spatial routing

A spatial routing problem is posed over an effective task-permitted connectivity and a categorical assignment. Let $G_B=(V,E_B)$ denote supplied baseline topology, $o:V\to\mathcal O$ a compatible total single-valued field, and $x$ relevant task state. A task may define position admissibility $P_T$ and transition admissibility $R_T$, giving

$$
E_T(x)=\{(u,v)\in E_B : P_T(u,o(u),x)=1,\ P_T(v,o(v),x)=1,\ R_T(u,v,o,x)=1\},
\qquad E_T(x)\subseteq E_B.
$$

Task-specific movement may restrict baseline connectivity but shall not silently add connections. A finite candidate trajectory $\tau=(p_0,\ldots,p_n)$, $n\in\mathbb N_0$, is spatially valid when positions lie in $V$, the prescribed start and endpoint conditions hold, and $(p_i,p_{i+1})\in E_T$ for every $0\le i<n$. Geometric adjacency alone is insufficient. State-dependent formulations assess permissions at the corresponding trajectory state rather than assuming a static graph.

## Spatial-semantic routing

A _semantic–spatial route_ realizes admissible semantic progression over a spatial trajectory. A _semantic goal_ is a task-defined condition, potentially realized at multiple locations or progressions; a treasure without its required key is insufficient.

| Concept              | Meaning                                                                                               |
| -------------------- | ----------------------------------------------------------------------------------------------------- |
| Spatial trajectory   | Sequence of spatial positions or movements                                                            |
| Semantic progression | Sequence of semantic states and transitions                                                           |
| Semantic waypoint    | Relevant spatial location associated with realization of an intermediate semantic state or transition |
| Learning supervision | Evidence or targets supporting acquisition of route-computation capabilities                          |

Waypoint roles (solution, supervision, diagnostic, prediction target) are distinct from decisions to predict, assess or expose them in learning. Task semantics may permit derivation from trajectories instead of explicit output. Waypoint accuracy proves no route validity; valid trajectories need not expose semantic representations.

**Definition — Joint route validity:** Let $G_S=(V_S,E_S)$ describe the effective task-permitted spatial connectivity, $G_M=(V_M,E_M)$ the directed semantic transitions, and $\tau=(p_0,\ldots,p_n)$ a finite candidate trajectory. Let $q$ declare the start, initial semantic condition and semantic goal. Then

$$
\operatorname{Valid}(\tau;q)=
\operatorname{Valid}_S(\tau;q)\land\operatorname{Valid}_M(\tau;q).
$$

Spatial validity requires positions in $V_S$, the prescribed start, $(p_i,p_{i+1})\in E_S$ for every $0\le i<n$, and applicable endpoint and boundary conditions. Semantic validity requires a finite trace $\sigma=(z_0,\ldots,z_m)$, $m\in\mathbb N_0$, satisfying the initial condition, ending in the requested semantic goal and obeying $(z_j,z_{j+1})\in E_M$ for every $0\le j<m$, such that the task's declared transition-realization conditions relate $\tau$ to $\sigma$. Incidental observations do not automatically advance $\sigma$. A zero-movement or zero-transition trace is accepted only when the initial, goal and realization conditions permit it; the vacuous edge checks alone do not suffice.

For example, when the only semantic edges are $A\to B$, $B\to D$, $A\to C$ and $C\to D$, both $A\to B\to D$ and $A\to C\to D$ are admissible traces, but $A\to D$ is not. Each still needs a corresponding feasible spatial trajectory and satisfied realization conditions. Passing an observation of $C$ does not itself force an unrequested transition.

## Categorical semantic progression

**Definition — Categorical ordered progression (Selected):** Initial RouteBind and Prospect use a total categorical field $o:V_S\to\mathcal O$. Semantic states participating in these formulations correspond directly to observation categories, $V_M\subseteq\mathcal O$. A spatial trajectory realizes an admissible semantic trace when there exist indices

$$
0\le i_0<i_1<\cdots<i_m\le n,
\qquad o(p_{i_j})=z_j\quad(0\le j\le m),
\qquad (z_j,z_{j+1})\in E_M\quad(0\le j<m).
$$

The trace must satisfy the query's declared initial semantic condition and goal. The selected positions are an ordered subsequence; intervening observations need not advance semantic state. Several positions carrying the same category may realize a required state. A required intermediate state cannot be skipped by reaching its successor physically. Repeated semantic occurrences require distinct increasing trajectory indices; revisiting the same physical position can supply a later occurrence when movement and graph conditions permit it. The initial formulation simulates neither object collection nor door unlocking. Action-dependent progression, accumulated conditions and dynamic environmental changes require explicitly distinguished formulations.

**Definition — Initial reference query family (Selected):** The declared physical start $s\in V_S$ must carry an admissible semantic observation $o(s)\in V_M$. The route starts there, initializes semantic progression there and ends at the accepted semantic goal:

$$
p_0=s,\qquad z_0=o(p_0),\qquad i_0=0,\qquad i_m=n.
$$

Completion is the first prefix satisfying the query's full semantic goal under these initialization and progression conditions. No further movement is appended after successful goal realization. Encountering a goal-labelled observation before its required progression is satisfied does not complete the route. An initially satisfied goal admits the one-position route $(s)$ with $n=m=0$, which is valid and optimal. These rules select the simplest initial family for RouteBind and Prospect, not a universal constraint on environmental acquisition or future query families. A family admitting arbitrary nonsemantic starting positions must separately define initialization; no such rule is inferred by an evaluator.

**Requirement — Initial route-problem scope:** Initial RouteBind and Prospect formulations shall investigate objectively solvable problems under information conditions intended to support solution identification in principle. Task construction and applicable learning or acquisition protocols shall make sufficient evidence available in principle, without assuming that a model successfully learns or memorizes it. Recognizing objective impossibility, assessing insufficient knowledge, and reasoning under fundamental uncertainty shall be explicitly distinguished as subsequent scientific problems rather than silently included in these initial formulations.

**Stable clauses:** `Initial route-problem scope.a` — objectively solvable initial problems. `Initial route-problem scope.b` — evidence available in principle. `Initial route-problem scope.c` — distinguished subsequent uncertainty and impossibility scope.

## Complete-route solution

**Requirement — Complete-route prediction:** RouteBind and Prospect shall predict a complete spatial route realizing the requested semantic goal. Position identities, movement actions or another compatible representation may express the answer only when it can be unambiguously interpreted as that route. Semantic waypoints may provide auxiliary supervision or output; they do not replace the required route or its validity assessment. The binding shall preserve the prediction and shall not use privileged structures to repair or complete an invalid or ambiguous model output.

**Stable clauses:** `Complete-route prediction.a` — complete-route answer contract. `Complete-route prediction.b` — waypoint and output distinction. `Complete-route prediction.c` — prediction preservation without privileged repair.

**Requirement — Multiple-solution acceptance:** Every candidate satisfying the task's spatial and semantic validity conditions shall be recognized as valid, independently of whether it matches a particular oracle reference. Malformed, incomplete or uninterpretable outputs shall not count as complete valid answers. Invalidity, suboptimality and unevaluable output shall remain distinguishable. Concrete output encodings and decoding mechanisms belong to later design; answer equivalence and completion criteria remain task-owned scientific conditions.

**Stable clauses:** `Multiple-solution acceptance.a` — all valid alternatives accepted. `Multiple-solution acceptance.b` — distinct output and outcome classifications.

An acceptance analysis includes two admissible semantic branches, alternate positions with the same category, an irrelevant intervening observation, a missing prerequisite, an invalid movement, and an already-satisfied goal. It must accept alternative valid complete routes, reject a splice that violates either graph and detect privileged decoder repair.

## Route quality and optimality

Spatial validity, semantic validity, optimality and reasoning efficiency are distinct assessments. Multiple routes may be valid, and several may be equally optimal. Route quality compares valid answers under the task's declared objective; reasoning efficiency measures the computation used to produce them. A detour may remain valid while receiving a lower quality score. The joint-validity conjunction is an acceptance principle, not a selected product-graph construction or search algorithm.

**Requirement — Routing quality:** Initial RouteBind and Prospect shall support task-defined graded solution quality with shortest valid route length as the initial optimization objective. For an unweighted trajectory $\tau=(p_0,\ldots,p_n)$, length is $L(\tau)=n$ movements. Every valid minimum-length solution shall count as optimal; a longer valid solution shall remain distinguishable from an invalid one. MazeHard's scientific shortest-path evaluation follows its own task definition. Weighted movement, semantic preferences or additional constraints require declared objective semantics and comparison scope; length minimization is not imposed on every future EHP task.

Experiments select applicable task-defined objectives and learning strategies without redefining validity to match a preferred training target. Scientific quality, supervised loss and reinforcement-learning reward are distinct functions with distinct ownership ([learning objectives](../learning/procedure.md)).

**Definition — Normalized route quality (Selected):** For a structurally solvable query, let $L^*(q)=\min_{\tau\in\mathcal S(q)}L(\tau)$. On complete interpretable submitted routes,

$$
J(\tau;q)=\begin{cases}
1 & \operatorname{Valid}(\tau;q),\ L(\tau)=L^*(q)=0,\\
L^*(q)/L(\tau) & \operatorname{Valid}(\tau;q),\ L(\tau)>0,\\
0 & \neg\operatorname{Valid}(\tau;q).
\end{cases}
$$

Thus $0\le J\le1$ and every optimum receives 1. For optimum length 10, valid lengths 10, 11, 15 and 30 receive $1$, $10/11$, $2/3$ and $1/3$; an invalid shortcut receives 0. Validity is recorded separately: in a formulation admitting a positive-length valid answer when $L^*=0$, the ratio is also 0. The initial first-goal completion rule excludes unnecessary continuation after an initially satisfied goal.

**Requirement — Route evaluation domain:** Malformed, incomplete, missing or otherwise uninterpretable outputs shall remain unevaluable as complete routes and shall not automatically receive $J=0$. An interpretable route submitted as complete but failing the declared goal is an invalid complete answer. An experiment may assign unevaluable outcomes learning penalties only through an explicitly declared protocol. A complete candidate available at budget exhaustion may be evaluated; interruption or exhaustion alone determines no route score. Aggregate denominators and conditional quality follow [aggregate evaluation](../experiments/evaluation/aggregation.md). Undetermined evaluation, route outcome and execution status remain distinct. The score defines scientific quality, not a selected loss, reinforcement-learning reward, credit-assignment rule or combined efficiency objective.

**Stable clauses:** `Route evaluation domain.a` — unevaluable versus invalid classification. `Route evaluation domain.b` — only declared learning penalties. `Route evaluation domain.c` — budget status independent of route evaluation.

## Routing solution-space properties

For a declared finite or appropriately constrained candidate space, $N_{\mathrm{valid}}=|\mathcal S(q)|$ and $N_{\mathrm{optimal}}=|\mathcal S^*(q)|$ characterize multiplicity. For positive best length $L_1$ and second-best distinct-route length $L_2$, a relative gap is

$$
g=\frac{L_2-L_1}{L_1}.
$$

Tied optima give $g=0$; no alternative leaves this gap undefined unless an explicit infinity convention is adopted. A gap to the best strictly suboptimal route is a separate quantity. Already-satisfied zero-length goals require another declared measure.

These quantities are available curriculum descriptors, not mandatory exhaustive counts or standalone measures of computational difficulty. Valid walks may be infinite in number because of cycles. Any count, sampling distribution or gap claim must identify route equivalence, length bounds or other restrictions defining its candidate space. Curriculum and learning obligations belong to [learning](../learning/supervised.md); exposure and novelty controls belong to [generalization and exposure](../experiments/evaluation/generalization-exposure.md).

## Common-optimum evidence

**Definition — Epistemic solvability:** Let $E$ contain all permitted evidence for the declared query and phase, including permitted prior knowledge. Let $\mathcal W(E)\ne\varnothing$ be the admissible environmental interpretations consistent with $E$ and explicit assumptions. Let $\mathcal U(q)$ be a common interpretable space of candidate answers, with correspondence across interpretations established rather than assumed, and let $\mathcal S(w,q)\subseteq\mathcal U(q)$ be accepted solutions in interpretation $w$. Certainty requires

$$
\operatorname{EpiSolvable}(E,q)
\quad\Longleftrightarrow\quad
\bigcap_{w\in\mathcal W(E)}\mathcal S(w,q)\ne\varnothing.
$$

This is $\exists y\in\mathcal U(q)\ \forall w\in\mathcal W(E):y\in\mathcal S(w,q)$, not merely $\forall w\ \exists y$. An empty interpretation family indicates inconsistent evidence or assumptions, not automatic solvability; an unknown family leaves the assessment undetermined. The actual environment must fall within the declared admissible scope for the certainty claim to apply to it. This criterion assumes selection of a solution without further environmental acquisition; probabilistic success, contingent information-gathering policies and computational tractability are different claims. A nonempty intersection need not provide an efficient procedure for finding its member.

Two interpretations with solution sets $\{u,v\}$ and $\{v,w\}$ permit the common answer $v$. Sets $\{u\}$ and $\{w\}$, $u\ne w$, are individually solvable but have no certain common answer. With one interpretation the criterion reduces to structural solvability. Thus recovering the entire hidden environment is unnecessary when an accepted answer survives every remaining interpretation. A privileged oracle witness establishes actual-world solution existence, not this intersection condition.

For the task-defined quality ordering $J_w$ on valid answers in interpretation $w$, let

$$
\mathcal S^*(w,q)=\underset{\tau\in\mathcal S(w,q)}{\operatorname{arg\,max}}\ J_w(\tau;q).
$$

When $\mathcal W(E)\ne\varnothing$, answer correspondence is established and each optimization problem admits an optimum, certain optimality requires

$$
\bigcap_{w\in\mathcal W(E)}\mathcal S^*(w,q)\ne\varnothing.
$$

For the selected length objective this is the common set of minimum-length valid answers. A common valid answer need not be a common optimum. Multiple common optima are solution multiplicity, not a failure of certain solvability; empty or undefined world families cannot establish either certainty claim. Different quality scales across interpretations do not establish a robust expected-value or worst-case objective unless one is separately defined.

For example, two interpretations may accept routes $a,b,c$ but rank their qualities as $(1,0.6,0.8)$ and $(0.6,1,0.8)$. All three are certainly valid and $c$ has equal quality in both, but there is no common optimum. This illustrates why evidence for validity cannot justify certainty of optimality; it selects no robust-optimization policy.

**Requirement — Optimization evidence sufficiency:** A routing investigation shall distinguish evidence sufficient for a valid answer from evidence sufficient for its optimization claim. It shall declare permitted evidence, admissible interpretations, answer correspondence and a justified sufficiency witness for the claimed query family. Privileged actual-world oracle access shall not substitute for permitted model evidence. Failure to learn from adequate evidence remains distinct from inadequate evidence. Inspection compares a shared optimum, tied shared optima, shared validity without a shared optimum, and disjoint valid-answer sets.

**Stable clauses:** `Optimization evidence sufficiency.a` — declared evidence, family, correspondence and witness. `Optimization evidence sufficiency.b` — no privileged substitute for permitted evidence.

**Requirement — Initial common-optimum evidence (Selected):** Initial RouteBind and Prospect investigations shall provide permitted evidence supporting at least one common optimal answer across the declared nonempty admissible interpretation family, which shall include the actual environment and establish a common candidate-answer space. A common valid but suboptimal answer alone shall not satisfy this initial condition. RouteBind's selected evidence meaning belongs to its bounded profile; Prospect's joint spatial, sensory, semantic and grounded-start interpretation belongs to its bounded regime. The condition concerns evidence made available, not successful model encoding, efficient inference or achieved performance. Later uncertainty or incomplete-knowledge investigations require distinguished conditions rather than silently relaxing this scope.

**Constructive sufficiency analysis — bounded cases, not certified data:** A singleton admissible family is sufficient but not necessary: a common optimum may exist without complete graph identifiability. Arbitrarily restricting candidates to manufacture agreement is not a witness. For Prospect, permitted evidence identifying all relevant positions, observations and allowed or absent movements up to answer-preserving correspondence, with sufficient semantic knowledge and grounded start, fixes the relevant solution sets. Mere visitation is insufficient when aliased observations or unobserved shortcuts admit incompatible answers. The task owners define selected conditions and scoped constructions; actual corpora and acquisition traces still require justified witnesses, not a declaration of model competence.

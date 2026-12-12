# DagFlow

**Specification ID:** `substrates.dagflow`  
**Depth:** D2 logical and scientific definition.

## Scientific definition

DagFlow is an identified generator of semantic-state graphs. It supplies semantic information for compatible tasks; it is not a mandatory source for every semantic problem.

**Requirement — DagFlow family:** Outputs shall be nonempty finite directed acyclic graphs with exactly one vertex having no outgoing edges (the terminal), reachable from every vertex. Reachability includes the terminal's zero-edge path to itself. Outputs shall also satisfy the applicable [DirectedSemanticGraph](../contracts/resources/semantic-graph.md) clauses.

The single reachable terminal provides a common endpoint for semantic progression while permitting branching, merging and multiple sources. These are producer-specific guarantees under the shared contract; tasks interpret generated states for their problems.

**Definition — Initial DagFlow regimes (Selected):** Initial outputs are simple DAGs with declared vertex count $n\in\mathbb N$, $n\ge1$, and edge count $m\in\mathbb N_0$. Their admissible range is

$$
n-1\le m\le\frac{n(n-1)}2;\qquad n=1\Longrightarrow m=0.
$$

Universal terminal reachability requires at least one outgoing edge from every nonterminal; a topological ordering permits at most one edge for each ordered pair of distinct ranks. A chain to the terminal attains the lower bound; adding any subset of the remaining forward edges realizes every integer edge count through the upper bound without adding a terminal or a cycle. These bounds apply to simple graphs, not arbitrary multigraphs.

| Initial regime                    | Scientific purpose and conditions                                                                                                                                                        |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Controlled structured DAGs        | Linear, branching, merging and multiple-source structures for verification, curricula and evidence-sufficiency investigations, supplied as explicit $G=(V,E)$; derive and declare $n,m$. |
| Conditional uniform labelled DAGs | Variation over supplied $V$ and required $m$, with optional terminal conditioning, under the selected law below.                                                                         |

A forward-edge construction with an outgoing connection for each nonterminal supplies a constructive feasibility argument, not a selected generation algorithm. Explicit edge declarations realize structured generation; separate parameterized linear, branching or merging generators are not required. Concrete algorithms, random-number handling and state-identity representations remain detailed-design work. The five-vertex bound applies only to the initial controlled investigation, not the general DagFlow contract; a conforming sampler remains a detailed-design obligation.

**Requirement — DagFlow production conditions:** Each selected generation regime shall define its admissible inputs and parameters and scientifically consequential distributional properties. Inspection shall reject an empty graph, cycle, additional terminal or failed reachability; a single terminal vertex is valid. The selected algorithm and random implementation remain detailed-design work; unspecified sampling properties cannot be claimed.

**Stable clauses:** `DagFlow production conditions.a` — declared admissible regime and distribution. `DagFlow production conditions.b` — family-boundary assessment and bounded distribution claims.

## Information inputs and outputs

DagFlow consumes a finite nonempty set $V$ of distinct declared categorical vertex identities with their interpretation, a selected regime, and either explicit edges or a required edge count with optional terminal conditioning. It outputs a `DirectedSemanticGraph` realization in which the supplied identities are preserved and the relationships are new ([identity and provenance](contract.md#identity-and-provenance)). Counts and identities are dimensionless. Supplied identities preserve their declared meaning and relationship to an applicable [ObservationVocabulary](../contracts/resources/obs-vocab.md); DagFlow creates relationships, not new category meanings.

## Structured generation

Controlled structured DAGs are supplied as an explicit finite $G=(V,E)$ and may combine the following patterns:

| Structure                 | Meaning                                          |
| ------------------------- | ------------------------------------------------ |
| Linear structure          | A chain of states ending at the terminal.        |
| Branching structure       | A state with more than one admissible successor. |
| Merging structure         | A state reachable by more than one predecessor.  |
| Multiple-source structure | More than one vertex with no incoming edge.      |

The family invariants are checked on the supplied structure; a structured declaration does not acquire the producer's guarantees by being labeled DagFlow. Reusable presets do not establish additional generation regimes.

## Conditional-uniform generation

**Definition — Conditional uniform labelled DAG law (Selected):** Let $V$ be a declared set of $n$ categorical vertex identities and

$$
\mathcal D_{n,m}=\{(V,E):|E|=m,\ E\subseteq\{(u,v):u\ne v\},\ (V,E)\text{ acyclic with exactly one sink}\}.
$$

For admissible $n,m$, define $\Pr(G\mid n,m)=1/|\mathcal D_{n,m}|$ for $G\in\mathcal D_{n,m}$ and zero otherwise. In a finite DAG every vertex reaches a sink; uniqueness therefore implies reachability of the terminal from every vertex. The family is nonempty for exactly the bounds above, by the chain-plus-forward-edges construction. The singleton has probability one. If a scientific condition fixes terminal identity $t$, condition on that subset explicitly; do not silently fix it by label order. Labels are meaningful observation identities; uniformity over labelled graphs is not uniformity over isomorphism classes.

The selected bounded investigation uses $1\le n\le5$ and fixed declared $m$ in each stratum. It imposes no unspecified mixture over $n,m$: report stratum results separately, or declare mixture weights before pooling. This small scope permits exact population checks without a claim that arbitrary large conditional populations can be sampled efficiently. It is an EHP conditional ensemble using established finite random-graph conditioning, not an assertion that a particular published generator enforces EHP's constraints. Karrer and Newman (2009) provide ordered and degree-constrained DAG precedents, not a proof of uniformity for this ensemble.

Terminal conditioning defines $\mathcal D_{n,m,t}=\{G\in\mathcal D_{n,m}:t\text{ is the terminal}\}$ and assigns probability $1/|\mathcal D_{n,m,t}|$ to each member, zero otherwise. Without $t$, all terminals participate; label order shall not choose one. For example, $n=3,m=2$ admits nine labelled graphs, three per terminal: probabilities are $1/9$ unconditioned and $1/3$ within a fixed-terminal population.

| Alternative                                                                            | Distribution and scientific consequence                                                                                                                                                                                                                            |
| -------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Conditional uniform labelled law                                                       | Equal mass per admissible labelled graph at fixed $n,m$; recommended to avoid an undeclared order or backbone bias. Its combinatorial population still has its own structural frequencies.                                                                         |
| Fixed topological order, uniformly selected $m$ forward edges, conditioned on one sink | Uniform only within the fixed-order population. If an order is randomized first, forgetting it weights labelled DAGs in proportion to their numbers of compatible orders, rather than uniformly over DAGs. Category labels and order must not leak semantic ranks. |
| Forward-edge Bernoulli law with edge probability $p$                                   | Edge count varies. Conditioning on fixed $m$ makes it uniform among fixed-order $m$-edge subsets; single-sink conditioning is additional. $p$ alone does not impose terminal reachability.                                                                         |
| Random chain backbone plus extra forward edges                                         | Guarantees a spanning directed path, excluding many valid branching and merging DAGs. Different numbers of supporting backbones also bias final graph probabilities. Useful as an explicitly named curriculum, not as the uniform initial law.                     |
| Prescribed-degree ordered models                                                       | Control branching and merging directly but require an admissible degree specification and may allow parallel edges unless explicitly restricted. Appropriate for targeted structural comparisons, with more scientific choices than the initial $n,m$ law.         |

Increasing $m$ within one fixed graph by adding edges can create shortcuts and additional semantic paths; it cannot increase that graph's shortest semantic distance. This does not prove monotonic difficulty of independently sampled $m$ strata or of joint spatial tasks. Depth, number of sources, in- and out-degree profiles, path multiplicity and semantic–spatial realization jointly influence behavior. Record these descriptors rather than calling density a universal difficulty score. At $m=n-1$ each nonterminal has one outgoing edge: merging is possible, branching is absent. At the maximum, a total-order DAG contains every forward edge and its many direct shortcuts. Controlled structured DAGs remain an independent regime for holding these factors fixed.

## Output guarantees

| Guarantee                       | Meaning                                                                |
| ------------------------------- | ---------------------------------------------------------------------- |
| Directed acyclic structure      | No directed cycle and no self-loop.                                    |
| Unique terminal                 | Exactly one vertex with no outgoing edge.                              |
| Universal terminal reachability | Every vertex reaches the terminal.                                     |
| Admissible edge count           | $n-1\le m\le n(n-1)/2$, with $m=0$ when $n=1$.                         |
| Simple initial profile          | No parallel edges or self-loops.                                       |
| Distinct semantic identities    | Declared vertex identities are distinct and interpretation-preserving. |

Directionality, finiteness, nonemptiness, acyclicity, absence of self-loops and parallel edges in initial profiles, exactly one terminal, universal terminal reachability and distinct declared semantic identities are intrinsic to the selected DagFlow definition. They shall not be exposed as switches such as `directed`, `allow_cycles` or `terminal_count`.

## Configuration contract

**Requirement — DagFlow logical configuration:** DagFlow shall generate one graph realization under explicitly selected conditions. The following inventory completes its initial logical configuration; it does not prescribe TOML keys, schemas or APIs.

| Input or setting               | Domain / meaning                                                                             | Controlled structured                                    | Conditional uniform labelled                      |
| ------------------------------ | -------------------------------------------------------------------------------------------- | -------------------------------------------------------- | ------------------------------------------------- |
| Generation regime              | The two selected regimes                                                                     | Required explicit selection; no default                  | Required explicit selection; no default           |
| Semantic vertex identities $V$ | Finite nonempty set of distinct declared identities with supplied categorical interpretation | Required                                                 | Required                                          |
| Vertex count $n$               | Positive integer, $n=\lvert V\rvert$                                                         | Derived, not independently configurable                  | Derived, not independently configurable           |
| Explicit structure $E$         | Set of directed edges between members of $V$                                                 | Required, including explicit empty set for the singleton | Inactive; reject if supplied                      |
| Edge count $m$                 | Integer with $n-1\le m\le n(n-1)/2$                                                          | Derived as $\lvert E\rvert$                              | Required; no default                              |
| Fixed terminal $t$             | Member of $V$                                                                                | Derived as the unique zero-out-degree vertex             | Optional; omission means no terminal conditioning |
| Sampling distribution          | Conditional uniform labelled law                                                             | Inapplicable                                             | Fixed, not configurable                           |
| Randomness source              | Applicable source supplied under experiment/producer randomness coordination                 | No stochastic choice required by this regime             | Required; no implicit scientific selection        |

Effective generation conditions shall record $V$ and its interpretation references, regime, $n,m$ and applicable terminal conditioning, even when quantities are derived. Structured output additionally retains its declared edges. There are no implicit scientific defaults; optional terminal omission is an explicitly defined unconditioned case, not an implicit choice of a terminal. The general scientific domain remains $n\ge1$, with no additional scientific upper bound on explicit structured graphs. The initial conditional-uniform implementation shall support the selected $1\le n\le5$ investigation; larger stochastic configurations may be rejected as unsupported until implementation support and qualification are established. Mathematical admissibility is not a claim of efficient arbitrary-size sampling.

**Ownership boundary:** Realization counts, distributions over $n$ or $m$, strata and mixture weights belong to experiments, not to this one-realization contract. Seed and stream coordination belongs to experiment and applicable producer responsibilities, not an additional scientific graph parameter. Generation algorithms remain DagFlow detailed design; persistence belongs to shared resource architecture, spatial environments to substrates and semantic–spatial evidence sufficiency to consuming tasks. Density is derived from $n,m$, not an additional control.

| Configuration or input                                                    | Required disposition                                                            |
| ------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| Empty $V$; duplicate identity declaration                                 | Reject; duplicates are malformed, not silently deduplicated.                    |
| Singleton $V$ with explicit $E=\varnothing$, or conditional-uniform $m=0$ | Accept, subject to supplied interpretation and applicable source conditions.    |
| $n=5,m=3$ or $m=11$                                                       | Reject: outside $4\le m\le10$.                                                  |
| Edge referencing an unknown vertex; self-loop; parallel edge              | Reject.                                                                         |
| Directed cycle; multiple terminals; failed terminal reachability          | Reject.                                                                         |
| Conditional terminal not in $V$                                           | Reject.                                                                         |
| Missing stochastic $m$; explicit stochastic edges                         | Reject missing required input or inactive input respectively.                   |
| Missing structured $E$                                                    | Reject; omission is not an empty edge declaration.                              |
| Unsupported regime or unqualified stochastic size                         | Reject as unsupported, not scientifically impossible.                           |
| Interrupted generation or exhausted generation budget                     | No conforming realization produced; do not silently condition the sampling law. |

## Verification

Verification enumerates small labelled populations independently, checks probability normalization and zero mass outside constraints, singleton, lower and upper bounds, terminal-label permutation invariance, and observed graph-frequency agreement under declared statistical error. Compare fixed-order and uniform-labelled populations to expose order bias. Exact enumeration or another correct sampler is a detailed-design realization choice; sequential random edge insertion has no uniformity guarantee without proof.

A bounded mathematical count is evidence about the law, not a tested EHP generator. Reported supplementary enumerations over directed edge subsets and over topological orders with deduplication agree for $n\le4$: $|\mathcal D_{1,0}|=1$, $|\mathcal D_{2,1}|=2$, $|\mathcal D_{3,2}|=9$, $|\mathcal D_{3,3}|=6$, and for $n=4$, counts $(64,132,96,24)$ at $m=(3,4,5,6)$. At $n=4,m=3$, compatible-order multiplicities range from 1 to 6, directly witnessing the order-sampling bias. These reported finite counts corroborate the analytical population arguments; they are not generator-frequency measurements or a prerequisite for those arguments.

Structural acceptance alone does not establish sampler conformity. Distributional implementation verification remains detailed-design work, separately from this logical contract.

# SpatialTopology

**Specification ID:** `contracts.resources.topology`  
**Depth:** D2 logical and scientific definition.

SpatialTopology describes the baseline spatial structure available to scientific tasks under a declared environmental interpretation. Position membership and reference-space meaning remain owned by [PositionDomain](position-domain.md); observation categories by [ObservationVocabulary](obs-vocab.md); and task admissibility by the task through [routing](../../tasks/routing.md).

## Scientific definition

**Definition — Baseline spatial topology:** SpatialTopology shall describe the baseline spatial structure under its declared environmental interpretation: identified positions, structural connectivity, directionality and directional meaning, structural movement restrictions, applicable movement costs and boundary properties. It need not describe a regular lattice, rectangle or connected graph. [FlatWorld](../../substrates/flatworld.md) and [Dungeon](../../substrates/dungeon.md) supply different environmental structures through this common contract.

Baseline connectivity is authoritative within that interpretation: a consuming task shall not silently introduce movement absent from it. A supplied connection does not guarantee admissibility under every task formulation ([spatial routing](../../tasks/routing.md#spatial-routing)). Connectivity need not mean a connected graph. Directionality must be interpretable without requiring every consumer to support both directed and undirected movement. Cycles are permitted unless an applicable definition restricts them.

## Logical information model

| Logical content                                                                                         | Relationship check                                                       |
| ------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------ |
| Realization identity, domain reference, adjacency and movement meaning, directionality and restrictions | Edge endpoints belong to the domain; movement interpretation is explicit |

| Concept                   | Meaning                                                                                                   |
| ------------------------- | --------------------------------------------------------------------------------------------------------- |
| Position-domain reference | The identified domain whose members are this topology's positions; an endpoint outside it is invalid.     |
| Connectivity              | Structural adjacency permitted by the baseline topology, not geometric contact.                           |
| Directionality            | Whether movement is symmetric or directed, and the declared meaning of each direction.                    |
| Movement restrictions     | Structural conditions on movement, including permanent obstacles included in the baseline interpretation. |
| Movement costs            | Declared baseline cost meaning; task additions remain distinguishable from baseline costs.                |
| Boundary properties       | Declared boundary conditions such as a finite, non-periodic extent.                                       |

Topology admissibility is a relation over ordered position pairs with a declared movement interpretation. An undirected topology guarantees reciprocal permitted adjacency; a directed topology need not. Relation domains, multiplicities and direction are declarations, not inferred from array shape.

## Scientific guarantees

A topology claiming this contract shall identify positions and connectivity meaning and declare directionality and applicable movement restrictions or conditions. A consumer shall be able to assess the applicable clauses without private producer conventions.

Structural and task restrictions are distinguished by scientific responsibility, not feature name:

| Condition                                                                         | Authoritative owner                                                       |
| --------------------------------------------------------------------------------- | ------------------------------------------------------------------------- |
| Position outside the declared domain                                              | [PositionDomain](position-domain.md)                                      |
| No structural connection; orthogonal rather than diagonal movement                | SpatialTopology                                                           |
| Permanent obstacle included in the baseline environmental interpretation          | SpatialTopology                                                           |
| Furniture or other categorical feature with task-dependent occupancy consequences | Observation field and task interpretation                                 |
| Door requiring a key                                                              | Observation information and task state, where the formulation supports it |
| Dangerous but traversable terrain                                                 | Observation field and task cost interpretation                            |
| Investigation-specific forbidden region or destination                            | Task conditions                                                           |

A permanent obstacle may instead be represented categorically with task-owned consequences. Neither representation is universally mandatory; declarations shall make the chosen baseline interpretation explicit. This does not change Dungeon's selected layout-to-topology interpretation or FlatWorld's selected obstacle-free profiles ([Dungeon](../../substrates/dungeon.md), [FlatWorld](../../substrates/flatworld.md)).

## Representation and interchange

[NetworkX graph types](https://networkx.org/documentation/stable/reference/classes/index.html) provide directed and undirected connectivity and attributes; nodes and edges are paired with domain and movement declarations. A graph type does not supply directional action meaning, traversability, costs or conditional restrictions, and mixed direction or conditions may need a bounded profile or another representation. NetworkX GraphML excludes mixed graphs, hyperedges, nested graphs and ports, and not every native graph attribute round-trips automatically ([artifact interchange](../core/artifacts.md#artifact-interchange)). Concrete coordinate encodings and attribute profiles remain detailed-design work.

## Conformance assessment

Assessment checks declared meaning and guarantees against boundary counterexamples: an out-of-domain edge endpoint, a reversed directed edge, an undefined movement interpretation, a restriction whose owner is ambiguous, a disconnected component, geometric contact that is not movement, and a valid cycle. A topology may satisfy this contract while failing DagFlow guarantees or a particular task's applicability ([DirectedSemanticGraph](semantic-graph.md)).

Scientific relationships are resolved at this depth; concrete graph types, attribute schemas and executable validators remain detailed-design work (Q1).

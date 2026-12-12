# DirectedSemanticGraph

**Specification ID:** `contracts.resources.semantic-graph`  
**Depth:** D2 logical and scientific definition.

A DirectedSemanticGraph describes semantic states and directed admissible progression through a structured problem. It carries meaning independently of its physical realization; spatial structure remains with [SpatialTopology](topology.md), categorical assignments with [CategoricalObservationField](obs-field.md), and task progression rules with [routing](../../tasks/routing.md).

## Scientific definition

A DirectedSemanticGraph identifies semantic states and directed admissible relationships, including the interpretation of transitions and applicable restrictions. Semantic information describes meaningful relationships independently of their physical realization. In EHP's semantic–spatial investigations the following distinctions apply:

| Concept                          | Scientific meaning                                                              |
| -------------------------------- | ------------------------------------------------------------------------------- |
| Semantic state                   | Abstract state of progression through a structured problem                      |
| Semantic transition              | Admissible progression between semantic states                                  |
| Observation identity             | Identifiable category of sensory or symbolic information                        |
| Spatial position                 | Identifiable location within a spatial domain                                   |
| Semantic–observation association | Scientifically defined relationship between an observation and semantic meaning |
| Observation field                | Assignment of observations to positions within a declared domain                |

Semantic states and observation categories are related but not universally equivalent. An observation may identify an object, indicate a concept, provide evidence of a condition, or enable a transition. Observing a key does not necessarily mean acquiring it. The task determines what an observation establishes and which conditions realize a semantic transition. RouteBind's graph over observation identities is a task-specific choice, not a universal vertex-identity rule ([RouteBind](../../tasks/routebind.md)).

The topology, observation-field and semantic-graph families can be produced and retained separately. Tasks compose them and determine what observations establish; the same key–door–treasure progression, for example, can have different spatial realizations.

```mermaid
flowchart LR
    T["Spatial topology: connectivity"] ---|"identified positions"| O["Observation field: categories at positions"]
    O ---|"task-defined association"| S["Semantic-state graph: admissible progression"]
    T -.-> C["Task interpretation and joint solution validity"]
    O -.-> C
    S -.-> C
```

_Semantic-state graph_ names the information; `DirectedSemanticGraph` names the shared contract with a selected initial categorical profile. Cycles and multiple terminal states are not conceptually excluded.

## Logical information model

| Logical content                                                                                   | Relationship check                                                                                                                                                                   |
| ------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Realization identity, semantic-state identities and interpretation, directed admissible relations | State and transition references resolve; categorical interpretation follows [categorical semantic progression](../../tasks/routing.md#categorical-semantic-progression) when claimed |

| Concept                 | Meaning                                                                                  |
| ----------------------- | ---------------------------------------------------------------------------------------- |
| Semantic state          | An identified abstract state of progression within the declared semantic interpretation. |
| Semantic transition     | A directed admissible progression between two identified semantic states.                |
| Transition restrictions | Declared conditions under which a transition is admissible.                              |

Common semantic progression is a relation over identified semantic states. Relation domains, multiplicities and direction are declarations, not inferred from array shape. A semantic graph may satisfy this common contract while failing DagFlow guarantees or a particular task's applicability ([DagFlow](../../substrates/dagflow.md)).

## Categorical semantic profile

The initial categorical DirectedSemanticGraph functional profile is Selected; generalized transition mechanisms beyond that profile are outside initial acceptance. In this profile, semantic states correspond to observation categories and progression follows the categorical ordered-progression rule owned by [routing](../../tasks/routing.md#categorical-semantic-progression). The **semantic–observation association** for initial categorical composition is explicit; it does not universally identify every semantic state with an observation. The task determines the association and what conditions realize a transition.

A label such as “graph” is insufficient to identify the contract definition governing an artifact ([identity semantics](../core/identity.md#identity-semantics)).

## Scientific guarantees

A resource claiming this contract shall identify semantic states and directed admissible relationships, including the interpretation of transitions and applicable restrictions. A consumer shall be able to assess the applicable clauses without private producer conventions.

**Requirement — Common-contract scope:** Shared guarantees shall be determined by the applicable contract's defined clauses, independently of its maturity classification. DagFlow's DAG, terminal and reachability invariants belong to its own definition and shall not be imposed as universal semantic-state graph guarantees. Naming a family or selecting a representation does not establish undefined semantics.

Graph traversal order and category code ordering do not create scientific meaning. The selected categorical task interpretation is owned by the task and does not become a universal graph rule.

## Representation and interchange

NetworkX directed graphs, [DAG recognition](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.dag.is_directed_acyclic_graph.html), degree inspection and [ancestors](https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.dag.ancestors.html) support structural checks. Vertex and transition meaning and restrictions remain EHP definitions, and general semantic graphs need not satisfy DagFlow's special invariants. GraphML excludes mixed graphs, hyperedges, nested graphs and ports ([artifact interchange](../core/artifacts.md#artifact-interchange)). Concrete types and serializers remain detailed-design work.

## Conformance assessment

Inspection covers singleton, empty, cyclic, two-terminal and reachability cases, while semantic declarations remain separate from structural checks. A reversed directed edge changes admissible progression; a state reference outside the declared identity is invalid; a valid cycle is accepted by this contract unless an applicable definition restricts it.

Clause relationships belong to this depth; a concrete validator belongs to detailed design (Q1).

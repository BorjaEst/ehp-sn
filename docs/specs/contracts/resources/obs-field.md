# CategoricalObservationField

**Specification ID:** `contracts.resources.obs-field`  
**Depth:** D2 logical and scientific definition.

A CategoricalObservationField describes categorical assignments over an identified position domain and observation vocabulary. It carries sensory or symbolic information independently of the task that later interprets it; [SpatialTopology](topology.md) owns connectivity, and the consuming task owns movement, reward, objective and evaluation rules.

## Scientific definition

**Definition — Independent categorical semantics:** CategoricalObservationField shall describe categorical assignments over an identified position domain and vocabulary, with declared coverage and cardinality. Categories may identify sensory identities, objects, landmarks, media, hazards, resources or obstacles. Their declared meanings shall not implicitly modify spatial connectivity or establish task-specific transition, reward, objective or evaluation rules. Water need not be inaccessible, food need not confer reward, and a door category alone does not establish passage permission. Those consequences belong to the consuming task.

The shared field contract shall remain independent of assignment procedure. A producer's selected assignment regime therefore does not constrain other conforming producers, and a producer's sampling law is not a guarantee of this contract ([ObsField](../../substrates/obsfield.md)).

## Logical information model

| Logical content                                                                                                | Relationship check                                              |
| -------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| Realization identity, domain and vocabulary references, assignment relation, declared coverage and cardinality | Assignment membership and claimed coverage and cardinality hold |

| Concept                          | Meaning                                                              |
| -------------------------------- | -------------------------------------------------------------------- |
| Position-domain reference        | The identified domain whose members may receive assignments.         |
| Observation-vocabulary reference | The identified vocabulary whose members may be assigned.             |
| Categorical assignment           | A relation pairing a domain position with a vocabulary category.     |
| Coverage                         | The declared set of domain positions the assignment relation covers. |
| Assignment cardinality           | The declared number of categories assigned to a covered position.    |

A field assignment relation is a relation over domain × vocabulary. A **total single-valued** field requires exactly one assignment for each domain member. **Sparse or multivalued** shared profiles remain possible only when declared and supported by the consumer. The initial [ObsField](../../substrates/obsfield.md) producer selects the total single-valued profile; that selection is a producer choice, not a contract guarantee. Coverage and cardinality are declarations, not inferred from array shape.

## Scientific guarantees

A field claiming this contract shall identify the position domain and vocabulary, declare coverage and assignment cardinality, and ensure assignments reference valid members of both. A consumer shall be able to assess the applicable clauses without private producer conventions.

A consumer rejects unsupported properties for its operation without declaring an otherwise conforming artifact invalid. A producer's guarantees about category frequencies, independence or coverage beyond the declared profile are producer-specific and shall not be read into the shared contract.

## Representation and interchange

[Arrow tables and schemas](https://arrow.apache.org/docs/python/data.html) can pair position references and categories with metadata. Explicit domain and vocabulary references, assignment uniqueness, total or partial coverage and null meaning require scientific checks; tabular structure alone proves none ([artifact interchange](../core/artifacts.md#artifact-interchange)). Concrete field schemas remain detailed-design work (Q1).

## Conformance assessment

Boundary counterexamples include a missing assignment under declared total coverage, duplicate assignments under single-valued cardinality, an out-of-domain position, an out-of-vocabulary category, a coverage or cardinality violation, and a one-category vocabulary. Equal cardinality or matching labels across domains and vocabularies are insufficient evidence of compatibility ([cross-resource correspondence](../core/correspondence.md)).

Assessment checks declared meaning and guarantees; producer validity, conformance and task applicability remain separate judgments (Q1).

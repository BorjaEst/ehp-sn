# PositionDomain

**Specification ID:** `contracts.resources.position-domain`  
**Depth:** D2 logical and scientific definition.

A PositionDomain identifies a scientifically defined reference space and the membership of its valid positions. It is the foundation on which topology, observation fields and position references rest, and it implies no connectivity, observation or task meaning. Its identity semantics are owned by [scientific identity](../core/identity.md), correspondence by [cross-resource correspondence](../core/correspondence.md) and conformance by [contract conformance](../core/conformance.md).

## Scientific definition

A PositionDomain identifies the reference space and defines the membership and interpretation of its valid positions. It need not describe a regular lattice, rectangle or connected graph, and it implies no adjacency or observation assignment. Different substrates supply different environmental structures through this common contract.

A shared domain identity establishes a common scientific reference space, not equivalence of the realizations associated with it ([identity semantics](../core/identity.md#identity-semantics)). The same resources can be applicable to one task and insufficient for another without being invalid.

## Logical information model

| Logical content                                                                 | Relationship check                             |
| ------------------------------------------------------------------------------- | ---------------------------------------------- |
| Declaration identity, reference-space interpretation, valid-position membership | Position references resolve within this domain |

**Position** is a domain-qualified entity: a domain identity together with a domain-local position, not a bare label, array offset or filename. **Reference space** is the declared interpretation that gives positions scientific meaning, including units or dimensions where applicable. **Domain membership** is the predicate deciding which positions the domain contains. Membership is a declaration and is not inferred from array shape, filename or producer conventions.

The common logical relation is a domain membership predicate over identified positions. Relation domains, multiplicities and direction are declarations, not inferred from array shape.

## Scientific guarantees

**Requirement — Position domain guarantee:** A resource claiming this contract shall identify the reference space and define membership and interpretation of its valid positions. A consumer shall be able to assess the applicable clauses without private producer conventions.

- A position reference resolves only in its declared domain; the same local label under a different domain identity is a different position.
- Domain identity does not establish that two realizations are equivalent, nor that their connectivity or observations match.
- Membership interpretation, units and dimensions where applicable, domain identity and correspondence are scientific obligations; array shape does not establish them.
- A consumer that does not support a declared domain property rejects that operation without declaring the domain invalid.

## Representation and interchange

Python collections or [NumPy arrays](https://numpy.org/doc/stable/reference/arrays.html) can enumerate finite positions or coordinates, paired with an explicit reference-space declaration. Concrete encodings remain detailed-design work, and interchange must preserve the declaration identity, reference-space interpretation and membership across serialization and loading ([artifact interchange](../core/artifacts.md#artifact-interchange), [identity preservation](../core/identity.md#identity-assignment-and-preservation)). Logical declarations may be embedded or supplied together; separate files are not required.

## Conformance assessment

Assessment is by inspection of declared meaning and guarantees, not by an executed test:

| Case                                                        | Expected disposition                                               |
| ----------------------------------------------------------- | ------------------------------------------------------------------ |
| Position outside the declared domain                        | Reject the reference for this domain.                              |
| Equal local labels under unrelated domain identities        | Do not treat as the same position; no shared identity follows.     |
| Membership declaration inconsistent with supplied positions | Reject the claimed membership within the checked scope.            |
| Empty domain where the common contract admits it            | Accept; totality of dependent assignments is vacuous, not invalid. |

Producer validity and task applicability remain separate judgments. Detailed reference relationships belong to this depth; concrete encodings and executable checks belong to detailed design (Q1).

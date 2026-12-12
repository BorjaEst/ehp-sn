# Scientific artifacts

**Specification ID:** `contracts.core.artifacts`  
**Depth:** D2 logical and scientific definition.

A **scientific artifact** is identifiable information with sufficient declared interpretation context for scientific consumption. This document owns the artifact-level concepts, the independent-consumption obligation, interchange requirements and acquisition and persistence obligations. Domain identity, correspondence and conformance are owned by [scientific identity](identity.md), [cross-resource correspondence](correspondence.md) and [contract conformance](conformance.md); concrete resource meanings are owned by the [resource contracts](../resources/position-domain.md).

## Scientific artifact definition

| Concept | Meaning |
| --- | --- |
| Domain | A scientifically defined reference space. |
| Realization | A particular body or instance of produced or acquired scientific information. |
| Resource | A representation or access unit through which information is provided. |
| Scientific identity | Identifies a scientific entity, domain, vocabulary, or realization. |
| Correspondence | A scientifically meaningful relationship between entities. |
| Compatibility | Suitability of information for an intended scientific operation. |

A dataset organizes scientific examples or experience: it groups concrete instances of scientific contracts rather than defining their meanings ([scientific architecture](../../foundations/science-arch.md)). A realization identifier identifies a body of information; it is distinct from the content and from its location. Different resources may describe one domain or vocabulary, and a realization may have several representations or access locations. These concepts do not impose a common software container.

**Requirement — Independent consumption (REQ-0004):** Retained scientific information shall be interpretable and reusable without invoking or importing its original producer, provided the consumer has its required representations, declarations, and interpretation context.

## Independent consumption

REQ-0004 is the artifact-level expression of producer-independent consumption; the responsibility split between shared contracts, producers, consumers and tasks is owned by [scientific architecture](../../foundations/science-arch.md#scientific-independence-and-interoperability). A consumer that lacks a required representation, declaration or interpretation context cannot establish the artifact's scientific meaning, and any claim depending on it is prevented until the reference is resolved ([reference resolution](identity.md#reference-resolution)). Identity recognition, format recognition or successful parsing establishes neither conformance nor suitability for an operation ([contract conformance](conformance.md)).

## Artifact interchange

Native representation and interchange choices are constrained by independent consumption (REQ-0004). A format choice is separate from the scientific contract it represents. [Technology selection](../../foundations/tech.md) allocates native foundations; concrete schemas and serializers remain detailed-design decisions.

A feasible interchange path must preserve the scientific distinctions of artifact concepts, identity, resource contracts and correspondence across serialization and loading. Candidate formats are compared against reference resolution, categorical identity, graph meaning, preservation of required metadata, and the ability to consume without producer code. No one format is assumed to carry every guarantee. A portable inventory may reference several resources if justified, but no mandatory artifact wrapper is introduced. Lossless scientific round trips and missing-reference behavior are investigation targets (Q1), not reported format properties.

## Artifact acquisition and persistence

### Retention and explicit reuse

Acquisition, generation, conversion, retention, caching and consumption are distinct operations. Acquisition obtains information from an external source, generation produces new information, conversion changes its representation, retention preserves it, caching retains information for later reuse, and consumption reads it. Conflating them would let a read implicitly regenerate data or let retained incompatible information be treated as reusable. Experiments coordinate required preparation; source-specific integration, scientific interpretation and conversion belong to the preparation owner ([software architecture](../../foundations/software-arch.md)), using established acquisition and persistence libraries. Provenance records origin and processing conditions but does not prove reproducibility.

**Requirement — Acquisition and external resources:** Read-versus-preparation behavior follows retention and explicit reuse below. External source revisions and applicable terms shall be established before adoption or retention. Before retaining or distributing third-party source material, applicable license, attribution, access, retention, and redistribution conditions must be checked; public availability alone does not grant redistribution permission.

**Stable clauses:** `Acquisition and external resources.a` — identified revisions and terms before adoption or retention. `Acquisition and external resources.b` — applicable retention and distribution conditions checked.

**Requirement — Retention and explicit reuse:** Acquired and generated information shall support retention and subsequent reuse where scientifically and technically applicable. Independently reusable scientific artifacts shall preserve the identities, interpretation context and contract guarantees required for consumption. Reading an existing artifact shall not implicitly trigger acquisition or regeneration. Missing or incompatible resources shall require an explicit preparation decision; incompatible cached information shall not be silently treated as reusable. Reuse whose compatibility cannot be established remains undetermined until resolved.

**Stable clauses:** `REUSE.a` — scientifically applicable retention and reuse. `REUSE.b` — preserved identity, interpretation context and scientific guarantees. `REUSE.c` — no implicit acquisition or regeneration on reads. `REUSE.d` — explicit preparation on missing or incompatible resources; unsupported compatibility stays Undetermined.

External resources may support any applicable stage of production or preparation. Source layouts, oracle results and intermediate conversions can be reused without repeating their original computations when the consuming component establishes their suitability ([scientific resource composition](../../foundations/science-arch.md)). Cache mechanisms and serialization remain design choices; an ordinary cache becomes subject to scientific-contract obligations when exposed for independent scientific reuse.

The distinction between acquisition and use is also a scientific constraint. Retention, training use and redistribution of a third-party benchmark remain blocked until applicable authorization is established, and synthetic source-independent fixtures that permit evaluator checks shall never be reported as results of the blocked benchmark ([MazeHard](../../tasks/mazehard.md)).

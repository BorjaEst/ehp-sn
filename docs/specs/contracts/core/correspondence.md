# Cross-resource correspondence

**Specification ID:** `contracts.core.correspondence`  
**Depth:** D2 logical and scientific definition.

Independent resources compose only when the relationships between their entities are scientifically established. This document owns correspondence semantics, the correspondence information model and composition rules. Identity assignment and resolution are owned by [scientific identity](identity.md); conformance and operation compatibility are owned by [contract conformance](conformance.md).

## Correspondence semantics

**Requirement — Resource correspondence:** A scientific operation that depends on positional correspondence shall establish it through shared position identities within an identified domain or scientifically meaningful explicit mappings. Shared domain identity alone shall not establish compatibility of realizations, scientific properties, or experimental conditions.

**Stable clauses:** `Resource correspondence.a` — established positional correspondence where needed. `Resource correspondence.b` — separate realization and operation compatibility.

Resources sharing positions may differ in connectivity or observations. Conversely, distinct domains can support structural or statistical comparisons without individual position correspondence. These examples apply the requirement; mapping protocols and compatibility algorithms remain deferred.

Relevant precedents distinguish meaning from representation: Hassell et al. (2017) describe a CF data model independent of netCDF encoding; Bowers and Ludäscher (2005) distinguish structural and semantic types in scientific workflows ([doi:10.1007/11568322_24](https://doi.org/10.1007/11568322_24)). These precedents motivate the separation, not EHP-specific guarantees.

## Correspondence information model

An operational correspondence declares source and target domains or vocabularies, related members, direction, coverage, multiplicity and preserved meaning. **Position correspondence** relates identified positions, typically through a shared domain identity or a scientifically justified mapping. **Category correspondence** preserves interpretation, not integer codes. **Correspondence coverage** states which entities the relation actually covers, and **correspondence multiplicity** states whether an entity may correspond to none, one or several counterparts. Coverage and multiplicity follow the consuming operation; bijectivity is not universal.

Required references and correspondences are established before the dependent operation. Shared position identity establishes point correspondence, not equal adjacency, observations or experimental conditions. Distinct domains require scientifically justified mappings over the required scope; absent or ambiguous mappings cannot establish applicability, and task-specific mappings need not be universal. Original and transformed realization identities and mapping provenance are retained so that predictions can be interpreted in the task domain.

The correspondence must cover every entity actually used. Partial coverage can support a scoped comparison, not a full-domain assignment. Relation domains, multiplicities and direction are declarations, not inferred from array shape or matching local labels.

## Correspondence composition

Mappings are composed only where supported scopes intersect and intermediate identities and meanings agree. A route crossing an unmapped member has **Undetermined** interpretation; the step is never dropped to produce a covered sub-route. No universal bijection or graph-isomorphism guarantee follows. Mapping or input-realization changes invalidate affected judgment reuse ([assessment exchange](conformance.md#assessment-exchange)).

Interpretation, conformance, producer validity, operation compatibility and task applicability remain separate judgments ([contract conformance](conformance.md)). Missing meaning prevents interpretation; violated common or producer clauses identify nonconformance. Unsupported multiplicity or direction may be consumer incompatibility without artifact invalidity.

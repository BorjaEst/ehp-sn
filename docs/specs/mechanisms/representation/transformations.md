# Representation operations

**Specification ID:** `mechanisms.representation.transformations`  
**Depth:** D2 logical and scientific definition.

Representation operations construct interpreted representations from permitted inputs. They own no acquired-memory write, and they introduce no semantic correspondence of their own: a category correspondence belongs to a cross-resource contract, which a representation operation may encode but does not own.

## Categorical encoding

The initial categorical encoder family is bounded: a fixed injective two-hot code with a declared stable correspondence, or a learned compression with declared width. One-hot passthrough, arbitrary embeddings, random projections, convolutional and transformer encoders are not initial profiles. Capacity conditions, zero-norm handling and codebook stability are owned with the concrete encoding law by [MC-02](tem-sensory-filtering.md#sensory-encoding).

A finite categorical correspondence need not have trainable parameters, and no encoding implies that two vocabularies with equal cardinality are compatible. Equal widths or equal cardinality do not establish that category identities correspond.

## Representational transformations

A representational transformation maps an interpreted input to a compatible representation and declares which identities or distinctions survive. It may resolve a structural mismatch for a receiving operation, but resolution does not make the source and receiving computations scientifically equivalent. Two equal-width vectors may encode different positional information; a successful transformation does not authorize exchanging their banks or asserting equivalence.

EHP-specific projections and feature integration may extend representation-computation scope, but the existing mechanism responsibilities do not admit additional mechanisms or prescribe a pipeline. A memory-query transformation or a model-specific controller observation belongs with its memory or model contract. Applied mathematics of the transformation — for instance a normalized projection with declared normalization and zero-variance convention — is part of the operation's stated formulation, not an implementation detail.

## Temporal filtering

Temporal filtering retains a per-stream sensory history with a declared retained-history coefficient, fixed centering, ReLU and L2 normalization, and a learned per-stream scale. The retained-history coefficient's complement is the smoothing coefficient; confusing them reverses the intended time scale. Filtering is independent of encoder selection, and its update policy (every observation or movement-only) is configuration requiring an explicit movement-occurrence input when movement-only is selected ([MC-02](tem-sensory-filtering.md#multiscale-temporal-filtering)).

## Feature integration

Feature integration combines multiple interpreted inputs into one representation. It requires the sources to be aligned and the permission and availability of each input to be validated separately. An adapter that needs an additional input — working-state context for a gate, a movement-occurrence signal for filtering, a goal representation for retrieval — needs that input's availability and authorization established independently; the existence of a compatible width is not a substitute.

Integration does not establish that the sources share semantics or that the result may be interpreted as either source. A conjunctive representation is integration with a declared product structure, not an average of the inputs.

## Conjunctive representation

Conjunction aligns a declared structural selection with the sensory vector through derived repeat and tile maps and combines them elementwise. The conjunctive dimension is derived from the phase dimension and the compressed sensory width; the aligned maps are not independently configurable matrices, and the activation is fixed. The conjunction has no acquired-memory write: it produces the code that retrieval and acquisition consume.

The mechanism must not silently convert structural phase coordinates into externally supplied physical positions, and a change to the selection law, the alignment or the activation is a formulation change rather than a configuration alternative.

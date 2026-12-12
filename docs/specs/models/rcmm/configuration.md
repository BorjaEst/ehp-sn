# Configuration

**Specification ID:** `models.rcmm.configuration`  
**Depth:** D2 logical and scientific definition.

RCMM configuration composes the selected TEM-t member's settings, GRU dimensions, the reasoning budget and the open controller contract. Settings that depend on unresolved formulation are not selected here.

## Acquisition parameters

The acquisition phase uses the selected TEM-t operational member's required settings: positional dimension with the model-level restriction $d_e\ge2$, key dimension, admission threshold in $(0,1]$, cosine stabilization, the shared normalization epsilon, identified action and observation domains, and the objective coefficients $\lambda_e,\lambda_s,\lambda_W$. No implicit numerical defaults apply. Physical-position identifiers, semantic graphs and external goal vectors are not acquisition settings because they are not model inputs.

## Memory and representation parameters

Bank dimensions, sensory vocabulary, identity sensory values, shared positional query and key transformation and the sensory decoder follow the TEM-t mechanism contracts and their derived dimensions ([TEM-t configuration](../tem-t/configuration.md)). The bank, endpoint and parameter context must remain mutually compatible; a changed encoding, projection, normalization or decoder is a new acquisition condition.

## Prospective reasoning parameters

The working-state dimension $d_w$ is a required positive integer. For the historical baseline the input dimension is derived as $d_v=d_e+d_r+d_x+4$ from compatible positional, retrieved-value and endpoint-encoding dimensions. For the corrected integrated formulation the segment's feature construction and GRU invocation remain open; no inherited movement-index feature dimension defines them.

## Candidate-decoding parameters

Candidate representation, initialization, capacity, decoding completion, finite decoding and work limits and failure disposition are required before execution and remain open. No inherited four-output movement-head parameter count establishes integrated-model dimensions.

## Cognitive control parameters

The reasoning budget $B$ is a required positive integer counting executed segments, with no default. Controller observation mapping, architecture, output parameterization, initialization, tie treatment and randomness are open MCFG-05 decisions; none has an admissible domain yet.

## Learning parameters

Learning parameters are not closed. Controller learning waits for MCFG-04 selection; integrated reasoning/decoder learning requires its own credit and update contract. Only the historical baseline's ordinary-Adam reasoning learning with its declared frozen set is specified, and it is not the integrated profile ([learning](learning.md)).

## Computational composition settings

The retained knowledge set is a configuration input in the sense that the compatible bank, endpoint, vocabulary, action interpretation and parameter context must be supplied together. Precision and execution conditions are explicitly resolved and recorded. Effective settings and their composition provenance are recorded, keeping admission stabilization distinct from retrieval normalization even when numerically equal.

## Configuration compatibility

Reject before dependent execution, identifying the violated condition: missing or invalid acquisition settings; incompatible representation, vocabulary or normalization; a positional dimension below the model restriction; incompatible retained knowledge; missing candidate-decoding semantics; missing or nonpositive budget; and any guessed controller or learning configuration. Exact keys, schemas and numerical realization remain detailed-design obligations, while missing scientific decoding semantics remain a formulation obligation.

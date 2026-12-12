# Verification

**Specification ID:** `models.rcmm.verification`  
**Depth:** D2 verification obligations.

These obligations verify RCMM against its formulation, state permissions and investigation controls. They report no executed result. Engineering verification is governed by [engineering verification](../../foundations/verification.md); evaluation controls by [evaluation methodology](../../experiments/evaluation/methodology.md).

## Computational composition verification

Inspection shall verify the adaptation boundaries of the [architecture](architecture.md#computational-composition): compatible acquisition representation, bank interpretation, retrieved-information meaning and feature construction, controller observation independence, candidate decoding and controller effects. No inherited movement-head dimension, movement-index feature or shared tensor may establish an integrated dimension without justification. Unresolved decoding semantics remain a formulation gap, not a configuration failure.

## Acquisition and memory verification

The acquisition checks shall distinguish prediction-before-assimilation from corrected reconstruction, test zero, one and several admitted memories, and verify that duplicate visits preserve existing entries while aliased but distinct conjunctions append. They shall verify causal reads, reset versus truncation, independent-environment isolation and the absence of any admission from predicted observations or query-derived state. Snapshot the bank and parameters before and after queries to reject memory writes, forgetting and feedback updates.

## Retained-knowledge preservation

Restoration checks shall establish that the bank, endpoint and interpreting parameter context are restored together and that a shape-compatible but semantically incompatible set is rejected. They shall verify that retained knowledge is immutable during rollout and that a post-learning reuse condition either reacquires, restores compatible context or provides the declared compatibility guarantee. Snapshot parameters and acquired encodings before and after queries.

## Reasoning and decoding verification

Inspection shall separate task-owned graph, search and product-state use from model-visible views; reject true semantic state, hidden graphs, physical-position identifiers, target substitution and evaluator callbacks in a rollout; and verify feature dimensions without requiring learned coordinates to match task states. Decoding checks shall cover initialization, complete-variable-length output, declared finite limits, failure disposition, empty-route semantics and the absence of evaluator-driven repair. A valid complete plan may end by learned termination or budget exit; a valid nonoptimal plan retains its separate quality assessment.

## Computation-control qualification

Integration of a controller is gated by MCFG-04 resolution and computation-control qualification. Qualification shall distinguish scientific quality, effort, learned versus forced termination and held-out generalization using prespecified criteria, with reasoning effort and candidate length reported separately. Before the controller contract is resolved, this obligation cannot be instantiated; before qualification, no integrated controller claim is permitted.

## Learning verification

The declared trainable and frozen sets, shared-tensor permissions, credit paths, commit boundaries and reductions shall be verified against the selected learning profile. Tests shall verify that no optimizer, memory admission or decay occurs during acquisition or independent evaluation; that no residual gradient or cached state leaks into a new query; that reference supervision is not truncated by the inference budget; and that missing mandatory targets or an empty authorized population cannot create an update. Absence of test feedback from selection and stopping shall be inspected directly.

## Component attribution

Incorrect prediction, retrieval failure, retention loss, semantic error, route length and excessive computation shall be measured separately where the attribution hypothesis requires it. Matched comparison conditions and intervention scope shall be declared; freezing a mechanism does not prove its adequacy, and changing it while reacquiring knowledge changes both representation and experience conditions and shall be reported as such. A gain in one measurement does not establish the cause of an overall improvement.

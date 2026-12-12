# Verification

**Specification ID:** `models.tem-t.verification`  
**Depth:** D2 logical and scientific definition.

This document establishes TEM-t's verification intentions and evidence classes. It specifies checks, not results: no TEM-t computation has been executed for this assessment and no numerical, gradient or reproduction claim is asserted. Documentation inspection, analysis (including degeneracy arguments) and execution are distinct evidence classes. The general verification strategy belongs to [engineering verification](../../foundations/verification.md); the computation being verified is defined in [TEM-t scientific formulation](formulation.md) and [TEM-t learning](learning.md).

## Scientific formulation fidelity

Fidelity claims must name the formulation: the published attention-based retrieval and action-conditioned positional learning, or the selected EHP operational member. The two are not interchangeable. The operational member's completions — the cosine admission predicate, the additive normalization epsilon, the bootstrap sequence and the empty-bank read convention — are disclosed as EHP decisions and must not be reported as published behavior.

Claim categories remain separate: formulation fidelity (implements the identified laws and assumptions, checked by scoped mathematical or numerical comparison), reference computational correspondence (agreement with an identified implementation for stated inputs and tolerances) and reproduction of findings. No author TEM-t implementation was located, and the publication's exact thresholds, bootstrap behavior and run provenance are unavailable, so exact author-code correspondence and published-result reproduction are outside initial acceptance and bound any stronger claim. A later recovered implementation can be compared without silently changing retained results.

## Computational correspondence

Required checks, as specified obligations rather than executed results:

- Distinguish the prediction-before-assimilation path from the corrected reconstruction; the corrected path must not feed the next-observation prediction.
- Test zero, one and several admitted memories, including the empty-bank zero read and the sole-entry read.
- Distinguish duplicate conjunctions from aliased-but-distinct conjunctions: different categories at similar positions and the same category at distinguishable positions are not duplicates.
- Confirm causal reads: only already admitted sensory values enter the value matrix; future observations and the withheld target are absent.
- Confirm the memory-count logarithmic scale, including uniform attention at one memory, and reject substitution by a fixed temperature.
- Confirm paired key/value preservation and entry identity and order on both sides.
- Confirm the identity sensory-value encoding, the shared positional query/key projection, the identity return projection and the elementwise sigmoid correction gate.
- Confirm parameter shapes and counts against the declared inventory.

The model-level $d_e\ge2$ restriction and the zero-prior degeneracy are analytical results to be checked as boundaries: at $d_e=1$ all normalized positional features are zero and reads are uniform; an exactly zero prior with an empty bank keeps positions at zero and has vanishing first-order positional signal. These are not claims about useful representations at $d_e\ge2$.

## Temporal correspondence

Checks establish that $e_t$ and $A_t$ predict arrival $t+1$ before $O_{t+1}$ is exposed, and that the joint-cue landmark read and correction happen only after $O_{t+1}$ arrives. One retrieval iteration is used for both paths; a change in iteration count is a different member, not a tolerance.

Three progressions are distinguished: the environmental arrival index, internal retrieval iterations at fixed environmental time, and the optimizer update index. A truncation boundary preserves positional and bank forward values and detaches history; it is not an environmental reset. A new independent environment resets the positional state and the bank together and retains parameters.

## Bank lifecycle verification

Inspection or analysis must confirm admission-driven growth, preservation of an existing entry on a duplicate, append-only behavior with no replacement, capacity, eviction or decay, and rejection of a supplied capacity or eviction policy. The similarity boundary is checked explicitly: zero positional vectors have similarity zero, threshold equality satisfies the similarity condition, and the angular interpretation applies only to nonzero vectors when denominator stabilization is inactive.

Checks must also distinguish a bank carried within an environment from a bank cleared at a new environment, and a truncation boundary from an erasure. A restored bank must be assessed against its interpreting parameters and normalization, not shapes alone. In a read-only reasoning regime, query-time admission, decay and correction from predicted observations are rejected as unauthorized effects.

## Learning verification

Checks cover the two categorical terms and the positional consistency, positional state and parameter terms with their declared coefficients; term disabling by zero coefficient; the parameter regularizer applied once per nonempty batch objective; and the batch mean over the actual $b$ rather than the configured maximum. Temporal sums are checked not to be divided by window length, and a shorter final window is checked to contribute fewer temporal terms.

Execution checks cover one backward pass and optimizer commit per actual window batch, exact-once processing of authorized transitions, per-stream independent carry and bank, reset of environmental state at independent environments, and detachment that preserves forward values and acquired knowledge. The discrete admission decision remains a fixed gate for the backward pass. Ordinary Adam is the selected EHP optimizer, not a recovered original setting; its defaults and any clipping belong to the learning procedure.

## Operational formulation qualification

Qualification rejects invalid settings before dependent execution: missing or invalid thresholds and epsilons, unknown or inactive settings, independent count or scale overrides, and incompatible action, category, normalization or key mappings. Restoration is reviewed against provenance and interpreting parameters. Once accepted, $d_e=1$ is rejected at the model boundary while the generic mechanisms keep their defined degenerate cases.

The illustrative numeric preset (four actions, $d_e=128$, $d_k=64$, $d_x=32$; or the non-selected configuration example) is not a qualification standard and establishes no default. Numerical and gradient conformance, exact source initialization, and empirical retrieval or generalization remain unestablished detailed-design and later experimental work. No passing result is claimed.

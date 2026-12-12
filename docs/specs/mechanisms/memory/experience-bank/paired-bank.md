# Paired experiential bank

**Specification ID:** `mechanisms.memory.experience-bank.paired-bank`  
**Depth:** D2 logical and scientific definition.

MC-07 retains experiential knowledge as a bank of paired positional and sensory entries and exposes it to compatible reads. This document owns the bank's representation, lifecycle and compatibility; the admission decision itself is owned by [bank admission](bank-admission.md).

## Bank representation

A bank is an ordered set of admitted pairs $\mathcal B=\{(e_i,x_i)\}$: a positional representation and a sensory categorical representation observed together. Both sides of an entry retain the same entry identity and order. The bank supplies the positional rows and sensory categories required by positional-key retrieval ([MC-08](position-key-attention.md)) and joint-cue retrieval ([MC-09](joint-cue-landmark-retrieval.md)).

Entries are acquired knowledge, not learned parameters and not transient state. The representation includes the positional interpretation, the sensory vocabulary, the interpreting projections and normalization, and the environment association; a bank is meaningful only together with that context.

## Bank lifecycle

| Event                                       | Bank effect                                                                                           |
| ------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| New independent environment                 | Clear the bank and initialize from the shared learned positional prior.                               |
| Actual experience admitted                  | Append the paired conjunction; existing entries are preserved.                                        |
| Duplicate actual experience                 | Preserve the existing entry; no replacement is introduced.                                            |
| Truncation boundary in the same environment | Preserve forward entries and detach declared history.                                                 |
| Parameter or interpretation change          | Reassess compatibility before reuse ([memory compatibility](../foundations.md#memory-compatibility)). |
| Query-time prediction                       | No admission; predicted observations are not acquired experience.                                     |

Entry growth is admission-driven, not a periodic write requirement. No capacity limit, eviction or decay policy is supported by the initial member; introducing one would change the mechanism unless separately justified. Independent environments have independent empty banks. The bank is forward computational state: through-memory differentiation does not make its entries optimizer-managed parameters.

## Interpreting parameter compatibility

The bank's meaning is fixed by the parameters that produced and interpret it: the learned positional prior, the movement matrices used during acquisition, the shared positional key projection, the applicable normalization epsilon, the admission threshold and cosine stabilization, the sensory encoding and decoder, and the category vocabulary. Equal dimensions or unchanged raw arrays do not establish compatibility.

A change to the admission threshold establishes a new acquisition condition and does not retroactively alter admitted entries. A change to normalization, key mapping or interpreting projections changes the meaning of retained entries and requires reassessment before reuse. A restored bank must carry its source conditions and target environment; a shape-compatible but semantically incompatible bank is rejected as a valid exchange.

## Shared retrieval compatibility

MC-08 and MC-09 read the same bank under this member and shall receive the same effective normalization epsilon and compatible positional normalization, key mapping and interpreting projection parameters. MC-09 shall not independently choose a different normalization epsilon.

The model records effective settings and their composition provenance, keeping the admission cosine stabilization distinct from the retrieval normalization epsilon even if an investigation happens to assign equal numbers ([TEM-t configuration](../../../models/tem-t/configuration.md)). Code reuse between the two reads shares no runtime bank, parameter instance or random stream.

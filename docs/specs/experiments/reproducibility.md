# Scientific reproducibility

**Specification ID:** `experiments.reproducibility`  
**Depth:** D2 logical and scientific definition.

Reproducibility concerns the conditions under which an investigation can be examined and, where claimed, reproduced or continued. Traceability enables examination and reproduction attempts; it does not establish equivalence, which requires investigation-specific criteria and independent verification.

## Scientific definition

Records distinguish reproduction of an EHP investigation from reproduction of external results. Reproduction is an evidence claim with a declared objective and comparability argument, not a property that follows from stored files. Byte-identical replay, numerically comparable continuation and a new run initialized from weights are distinct claims.

## Scientific traceability

**REQ-0005 — Scientific traceability:** Experiments shall retain or reference the scientific inputs and identities, effective configurations, applicable randomness conditions, relevant software and source revisions, evaluation conditions, and outputs needed to examine or attempt reproduction of the reported investigation.

**Stable clauses:** `REQ-0005.a` — retained or referenced scientific inputs and identities; `.b` — effective configurations and applicable randomness; `.c` — relevant software and source revisions and evaluation conditions; `.d` — outputs supporting examination or attempted reproduction.

## Scientific provenance

Provenance covers input identities, source revisions, software revisions, effective configuration and randomness conditions. Under REQ-0005, records retain or reference effective adapter and constituent identities and variants, selected connections and mappings, settings and their provenance, shared or restored parameter contexts, training exposure, state and learning conditions and relevant adaptation costs — enough to distinguish a changed adapter from a changed model, binding or retained-state condition.

Names, paths and external tracking identifiers alone are insufficient to identify a condition; a condition reference identifies its defining scientific content. Independently reused artifacts remain consumable without a tracking service.

## Reproduction conditions

Where applicable, records include reference formulations, adaptations or modifications, acquisition conditions, phase-specific update permissions and comparability criteria. Run-specific sample sizes, precision targets, practical-effect margins and tuning budgets are justified and fixed using development information before final evaluation; a claim of matching a published numerical value requires a recorded source value and a justified comparability argument.

## Scientific equivalence criteria

Scientific equivalence follows the investigation's reproduction objective and need not be byte identity. No numerical determinism guarantee follows. A reproduction claim states its objective, the methodology establishing relevant comparability and the evaluation criteria; equivalence of phenomena or conclusions across adapted tasks requires evidence, and findings support their task conditions unless broader comparability is demonstrated.

## State and checkpoint compatibility

A checkpoint is usable only with compatible parameters, retained knowledge, optimizer state, progress and interpreting context. A changed scientific composition has a distinct condition identity. Stored knowledge and interpreting parameters are assessed jointly before restoration or exchange, and incompatible mappings are rejected rather than partially restored.

## Continuation and replay

A continuation snapshot identifies a consistent computational cut: parameters, optimizer state and counters, relevant recurrent and acquired memory, initialization buffers, random-generator state where needed, dataset, episode and query position and partition, phase permissions, effective configuration and required software or environment conditions. Its scope is determined by the declared continuation claim, not by the storage tool. Associated assessment progress identifies what has already been committed, so resumption does not unknowingly repeat an optimizer update, admission or evaluation.

A snapshot taken across an incompletely applied update cannot claim a consistent continuation merely because its files exist. The procedure either establishes that the operation completed and captures the resulting state, restarts from a known prior consistent cut with the repeated work identified, or marks faithful continuation unavailable. Unknown operation completion is not treated as safe automatic replay. Model-only weights may support an explicitly new condition, not full continuation.

## Interruption and recovery conditions

Interruption preserves the last coherent committed condition and separately identifies uncommitted work. Committed updates are never replayed or skipped, and work whose completion is unknown is not silently repeated. External references or rights unavailable at restore time prevent claims that need them without invalidating unrelated retained information.

## Artifact availability and independence

Experiments preserve source, lineage and context sufficient to interpret the chosen claim independently of any tracking service or repository checkout. Results, checkpoints, figures and reports are not interchangeable with the scientific information they reference. Artifact reuse follows the information contracts; a missing reference resolution never regenerates a resource silently.

## Reproducibility verification

Verification shall confirm that recorded conditions reconstruct the reported populations and denominators, that continuation claims correspond to consistent cuts, that duplicate delivery does not inflate counts, and that the declared equivalence objective is supported by independent evidence. Verification of a specific numerical reproduction requires executed work and is never asserted from the record alone.

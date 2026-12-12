# ObsField

**Specification ID:** `substrates.obsfield`  
**Depth:** D2 logical and scientific definition.

## Scientific definition

**Definition — Initial ObsField (Selected):** Given an identified finite domain $V$ and a finite nonempty vocabulary $\mathcal O$, ObsField produces a total single-valued assignment $o:V\to\mathcal O$. In its initial independent uniform-assignment regime, the variables $O_p$, $p\in V$, are mutually independent with $\Pr(O_p=a)=1/|\mathcal O|$ for each $a\in\mathcal O$. This is a project-selected distribution, not an empirical finding or a guarantee about one realization's frequencies.

**Requirement — ObsField output:** Every domain position shall have exactly one assigned category belonging to the declared vocabulary, with the interpretation context required by the shared contract. The independent uniform regime shall preserve its stated sampling law. It does not guarantee that every category appears, that a semantic route exists or that task evidence is sufficient. Task construction may select or request appropriate properties without making task validity part of this producer's universal guarantees.

## Information inputs and outputs

ObsField consumes an identified finite [PositionDomain](../contracts/resources/position-domain.md) and an explicitly prepared [ObservationVocabulary](../contracts/resources/obs-vocab.md), either generated from a positive size or supplied as an existing declaration. It outputs a [CategoricalObservationField](../contracts/resources/obs-field.md) realization referencing both, with a new realization identity for each independently generated field ([identity and provenance](contract.md#identity-and-provenance)). ObsField consumes only domain membership and identity: dimensions, connectivity, movement directions and boundaries are not its configuration parameters.

## Vocabulary preparation

Vocabulary preparation and field assignment are distinct responsibilities.

| Vocabulary source    | Meaning                                                                                                                         |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------- | ---------- | ---------- |
| Generated vocabulary | Establishes a new `ObservationVocabulary` of $K$ distinct categorical identities from an explicitly supplied positive size $K$. |
| Supplied vocabulary  | Preserves the supplied declaration and derives $K=                                                                              | \mathcal O | $ from it. |

Both feed the same assignment mechanism. Category encoding does not define identity. A generated declaration can subsequently be shared with DagFlow for RouteBind or Prospect; independently generated equal labels do not substitute for a shared declaration or explicit correspondence.

## Independent-uniform assignment

Assignment is categorical uniform with mutual independence across positions. Randomness is used during generation, not retrieval: a position's observation is fixed within a realization. Repeated and unrepresented categories and unequal realized frequencies are permitted; the assignment law introduces no spatial correlation. These are not configurable switches. Weighted categorical, balanced, injective, spatially correlated and conditioned assignment regimes are deferred and unsupported in this initial profile. No hidden retry or rejection condition may enforce category coverage, balanced frequencies, route existence or evidence sufficiency under the independent uniform law. Task-owned selection or conditioning remains explicitly declared at the task owner ([task contract](../tasks/contract.md)) and does not change ObsField's universal guarantees.

## Output guarantees

| Guarantee                   | Meaning                                                                         |
| --------------------------- | ------------------------------------------------------------------------------- |
| Total coverage              | Every position in the supplied domain has an assignment.                        |
| Single-valued assignment    | Exactly one category per position.                                              |
| Vocabulary membership       | Every assigned category belongs to the declared vocabulary.                     |
| Fixed realized observations | A position's observation does not change during retrieval within a realization. |
| Declared sampling law       | Independent uniform assignment under the initial regime.                        |

For $N=|V|$ and $K=|\mathcal O|\ge1$, there are $K^N$ complete assignments and each has probability $K^{-N}$. Thus $K=1$ and $K>N$ are valid; for an admitted empty domain ($N=0$), the unique empty assignment has probability one and totality is vacuous. The randomness requirement applies to stochastic generation, not random retrieval or a mathematical requirement to draw for a deterministic case.

## Configuration contract

**Requirement — ObsField logical configuration:** Initial ObsField shall apply the following inventory under the configuration architecture. Names are logical concepts, not concrete TOML keys or Python signatures. Sizes are dimensionless counts.

| Parameter or resource  | Domain and meaning                                                | Presence / activation                                            | Default        |
| ---------------------- | ----------------------------------------------------------------- | ---------------------------------------------------------------- | -------------- |
| Position domain        | Valid finite `PositionDomain` identifying the positions to assign | Required explicit resource                                       | None           |
| Vocabulary source      | Generated or supplied                                             | Required explicit selection; alternatives mutually exclusive     | None           |
| Vocabulary size $K$    | Positive integer; cardinality of a newly established vocabulary   | Required only for generated source; inactive for supplied source | None           |
| Observation vocabulary | Valid finite nonempty `ObservationVocabulary`                     | Required only for supplied source; inactive for generated source | None           |
| Assignment regime      | Independent uniform assignment                                    | Fixed initial profile, not a choice among additional regimes     | Not applicable |
| Random source          | Applicable experiment-coordinated randomness                      | Required for stochastic generation; no implicit source           | None           |

The common declarations and their validation remain authoritative in the resource contracts; ObsField adds no topology-specific domain restrictions. In particular, an empty domain admitted by the common contract is supported, not replaced by a missing-domain default. Experiments coordinate random seeds and retain applicable conditions; a seed is not an intrinsic scientific property of a field.

**Compatibility and failure disposition:** ObsField validates its source selection and active settings before dependent generation; common resource conformance is assessed by reference. Missing required inputs, unknown or inactive parameters, invalid values and unsupported regimes prevent dependent execution. Output conformance requires the supplied domain and prepared vocabulary references and the assignment invariants. Cross-resource compatibility belongs to composition: incompatible domain or vocabulary identities block the affected composition, without making independently conforming resources universally invalid. Equal cardinality or labels are insufficient evidence of compatibility.

| Logical assessment case                                                                          | Expected disposition                                                                                |
| ------------------------------------------------------------------------------------------------ | --------------------------------------------------------------------------------------------------- |
| Valid finite domain, explicit source and applicable active inputs or randomness                  | Accept configuration.                                                                               |
| $K=1$ or $K>N$                                                                                   | Accept; no coverage or balance constraint.                                                          |
| Empty domain conforming to the common `PositionDomain` contract                                  | Accept; empty total assignment.                                                                     |
| Missing domain or vocabulary-source selection                                                    | Reject configuration.                                                                               |
| Generated source with missing, noninteger, zero or negative $K$                                  | Reject configuration.                                                                               |
| Supplied source with missing or empty or invalid vocabulary                                      | Reject configuration.                                                                               |
| Supplied source with $K$, generated source with supplied vocabulary, or both source alternatives | Reject inactive or conflicting configuration.                                                       |
| Missing applicable randomness, unknown parameter or unsupported assignment regime                | Reject configuration.                                                                               |
| Missing position assignment, multiple assignments for one position or out-of-domain assignment   | Reject output.                                                                                      |
| Category outside declared vocabulary or incorrect domain or vocabulary reference                 | Reject output.                                                                                      |
| Individually conforming resources with incompatible domain or vocabulary identities              | Reject affected composition.                                                                        |
| Not all categories appear or observed frequencies are unequal                                    | Accept; neither violates the sampling law.                                                          |
| Regenerate over unchanged domain and vocabulary; copy; lossless category recoding                | New field identity for regeneration; preserve scientific identities for copy and verified recoding. |

## Verification

Inspection rejects missing, duplicate or out-of-domain assignments, out-of-vocabulary categories and an empty vocabulary. Distribution assessment uses the declared independent uniform law, including a one-category vocabulary. Balanced counts in a single sample do not prove independence. Random-state, repeatability and schedule-independent generation mechanisms remain detailed-design obligations, with assessment conditions specified before claiming those properties. Any conditioned or constrained generation regime must declare how its law differs from independent uniform assignment.

These are documentation-level assessment obligations, not executed conformance tests. A single realization cannot establish the sampling law or mutual independence. Concrete TOML representation, Python interfaces, NumPy sampling, Arrow schemas, random-generator and stream derivation, position traversal order and deterministic reproduction guarantees remain detailed-design obligations.

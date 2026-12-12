# Dungeon

**Specification ID:** `substrates.dungeon`  
**Depth:** D2 logical and scientific definition.

## Scientific definition

Dungeon is a substrate producing spatial topology from procedural dungeon information. It requires no independently supplied scientific resource instance. Its public output is a `SpatialTopology` realization together with the layout-to-position correspondence needed to interpret it.

**Definition — Initial Dungeon spatial interpretation (Selected):** For layout $D$ of dimensions $W\times H$, let $\Omega_D=\{0,\ldots,W-1\}\times\{0,\ldots,H-1\}$, $V_D=\{p\in\Omega_D:D(p)\text{ is traversable}\}$ and

$$
E_D=\bigl\{\{u,v\}\subseteq V_D:\|u-v\|_1=1\bigr\},\qquad G_D=(V_D,E_D).
$$

One traversable tile is one position; adjacency is four-connected, undirected and unit-cost, with finite non-periodic boundaries. Walls and diagonal movement are prohibited. Entrances are ordinary traversable connections, not semantic doors requiring keys. Semantic conditions belong to applicable resources and task formulations. This is an EHP interpretation consistent with the source, not a universal spatial-substrate constraint.

## Information inputs and outputs

Inputs are a qualified external generation or source layout, the accepted configuration and explicitly coordinated randomness. Outputs are a traversable-position domain, the interpreted topology, and the layout correspondence, with provenance and a scoped producer assessment ([input and output contracts](contract.md#input-and-output-contracts)). The consumed layout does not need to become a retained contract instance; the resulting topology and correspondence do.

## External generation foundation

Dungeon is initially supported by dungeonGen, an Objective-C maze and dungeon generator. Its public README identifies the MIT License, copyright Jeremy Stone (2013), independently checked on 3 December 2026. dungeonGen is Selected as the external generation foundation, subject to revision-specific license confirmation, notice preservation and technical qualification. The adopted source reference is revision `a602b3d0bea5e2448292cf5b7fd050e8d6cd3665`; its README MIT attribution and notice terms were checked at that immutable revision. Technical qualification of the selected odd-sized-square profile remains required before integration use; this source check is not execution evidence.

The author-supplied assessment reports direct inspection of `DungeonLayer.h` and `DungeonLayer.m`: a two-dimensional tile grid uses a wall flag to distinguish walls from open space; rectangular rooms and orthogonally carved corridors connect through room openings; corridor generation uses recursive depth-first traversal. The source exposes room density and dimensions, directional preferences and dead-end removal, with limitations. Universal global connectivity is not established.

**Requirement — Initial Dungeon dimension restriction (Selected):** Initial dungeonGen integration shall use validated odd-sized square layouts until broader dimension support is established. The reported source assessment identifies non-square-map problems and height-as-row-stride indexing, which is not generally correct for rectangular arrays. The restriction is source-specific and does not establish that every odd-sized square layout is valid. An identified revision, preservation of its applicable notices and technical qualification remain prerequisites for actual integration.

## Layout generation

Layout generation follows the selected source's generation mechanism, not a new procedural-generation specification. The source distinguishes six room-density intents, room-size controls, three corridor types and optional dead-end removal.

**Native density semantics:** `noRooms` creates no rooms; `sparseRooms` targets few widely spaced rooms; `someRooms` relatively few rooms; `averageRooms` intermediate density; `lotsOfRooms` many more closely spaced rooms; and `veryRoomy` attempts to place as many small rooms as possible. These are generation intents implemented through candidate placement budget and spacing, not occupied-area percentages or guarantees of successful room count. Realized room count and occupied area are output properties, not additional configuration controls.

**Native room-control semantics:** The reported source uses an initial sampling modulus $b=\max(\lfloor S/10\rfloor,r_{\max})$, then samples candidate widths and heights, modifies aspect ratio and parity, and may reduce dimensions during placement. In particular, $r_{\max}$ is nominal, not a strict upper bound on realized room dimensions. Preserve the native generation-control semantics without promising a strict realized minimum or maximum interval; adding such guarantees would require an explicit change and qualification. When density is `noRooms`, both room-size controls are inactive and shall not be required. The source nevertheless evaluates room-size arithmetic in that regime; safe internal handling belongs to detailed design and shall not introduce researcher-supplied inactive settings or hidden scientific defaults.

**Native corridor semantics:** `randomType` uses pseudorandom candidate-direction ordering without an explicit straight-ahead preference. `bentType` and `straightType` place the remembered direction first in approximately 50% and 90% of direction-order decisions respectively. These branch probabilities are not guaranteed final proportions of straight corridor segments. The implementation's 90% behavior governs source correspondence; the header's 95% description does not. The source `direction` property is internal traversal state, not an independently configurable setting.

## Layout-to-topology conversion

Conversion identifies traversable tiles as positions, maps layout coordinates to scientific position identities, includes orthogonally adjacent traversable tiles as undirected unit-cost edges, excludes walls and diagonal contact, and retains all disconnected traversable regions as identifiable components. No traversable connection may be inferred merely from visual proximity. Global connectivity is measured and declared for the realization, not universally guaranteed.

## Output guarantees

**Requirement — Dungeon topology meaning:** Dungeon shall identify the represented positions and their correspondence with the source layout; define traversability, connectivity, directionality, movement restrictions and boundary interpretation; and declare how disconnected regions are represented and which connectivity guarantees the selected regime supplies. Output shall conform to `SpatialTopology`. Tasks independently assess applicability; Dungeon need not reference a consuming task implementation.

**Stable clauses:** `Dungeon topology meaning.a` — declared layout and topology meaning. `Dungeon topology meaning.b` — applicable shared-contract conformance.

**Requirement — Dungeon production boundary:** Dungeon shall obtain or generate layouts, establish source and scientific position correspondence, validate declared producer guarantees and produce independently consumable `SpatialTopology` instances. It shall support retention and reuse. Disconnected traversable regions shall remain represented and identifiable; Dungeon shall not silently remove or modify them to meet a consuming task's applicability requirements. Global connectivity remains a separately declared property. Trajectory generation, problem selection, task supervision and evaluation belong to tasks.

**Stable clauses:** `Dungeon production boundary.a` — production and output validity. `Dungeon production boundary.b` — retention and reuse. `Dungeon production boundary.c` — no silent removal or modification of disconnected regions.

| Guarantee                        | Selected meaning                                                  |
| -------------------------------- | ----------------------------------------------------------------- |
| Four-neighbor connectivity       | Orthogonal adjacency only; no diagonal movement.                  |
| Non-periodic boundaries          | Finite layout; no wraparound.                                     |
| Disconnected-region preservation | Every traversable component remains represented and identifiable. |
| Position correspondence          | Each scientific position maps to its source layout coordinate.    |
| Static topology                  | The realization does not evolve during consumption.               |

## Configuration contract

**Selected initial profile.** This contract refines the scientific definition using the selected dungeonGen revision's generation mechanism. Concrete Dungeon software belongs to `ehp-research`. No independently supplied scientific resource instance is required; validated configuration and explicitly coordinated randomness are generation conditions.

| Parameter or setting                 | Meaning and admissible domain                                                              | Presence / default                                                     |
| ------------------------------------ | ------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------- |
| Layout size $S$                      | Tiles per side; odd integer, $25\le S\le127$; source width and height both equal $S$       | Required; no default                                                   |
| Room density                         | One of `noRooms`, `sparseRooms`, `someRooms`, `averageRooms`, `lotsOfRooms`, `veryRoomy`   | Required; no default                                                   |
| Minimum room size $r_{\min}$         | Source minimum room-size control in tiles; odd integer, at least 3                         | Required when density is not `noRooms`; otherwise inactive; no default |
| Nominal maximum room size $r_{\max}$ | Source upper room-generation size control in integer tiles; $r_{\min}\le r_{\max}\le S-10$ | Required when density is not `noRooms`; otherwise inactive; no default |
| Corridor type                        | One of `randomType`, `bentType`, `straightType`                                            | Required; no default                                                   |
| Dead-end removal                     | Disabled (`False`) for every initial configuration                                         | Fixed, not a scientific selection                                      |
| Randomness                           | Explicit experiment-coordinated random source supplied to generation                       | Required; no implicit clock seed                                       |

The size interval is an accepted initial support requirement, motivated by the source's randomized size-selection regime and reported problems above 127; it is not evidence that every admitted configuration generates safely or successfully. The $S-10$ room-control limit is an EHP conservative constraint derived from the reported source boundary checks, not a documented upstream guarantee. For rooms enabled, the combined constraints are $3\le r_{\min}\le r_{\max}\le S-10$ and odd $r_{\min}$; $r_{\max}$ need not be odd. Qualification of the accepted domain remains detailed-design work, not permission to silently narrow the logical contract.

**Fixed settings and boundaries:** Preserve the odd square, two-dimensional, one-open-tile-per-position, four-connected, undirected, unit-cost, non-periodic interpretation, with walls non-traversable and all disconnected traversable regions represented and identifiable. Do not expose `periodic`, `directed`, `allow_diagonal` or a universal `ensure_connected` control. Source dead-end removal is reported defective or incomplete and disabled for roomless generation; the initial EHP profile disables it for every density. A later pruning capability requires separate selection and qualification.

There are no implicit scientific parameter defaults. Presets or explicit overrides may supply required selections; record the effective selections and applicable source and randomness provenance as a run condition. Seed and stream coordination belongs to the experiment and producer responsibilities; Dungeon shall not reproduce clock-based seed progression.

**Ownership boundary:** Environment counts and training and evaluation partitions belong to experiments under task constraints; observation categories to ObsField; initial positions, movement policy, episode length, start–goal pairs, route difficulty and required solution existence to tasks and investigations; semantic keys, doors and goals to semantic resources and tasks. None is a Dungeon control. Tasks independently assess applicability without altering Dungeon's topology meaning or depending on the task implementation.

| Configuration or condition                                                                                     | Required disposition                                                                   |
| -------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------- |
| $S=25$ or $127$, with otherwise valid controls                                                                 | Logically admissible endpoints; execution still requires technical qualification.      |
| Even $S$, $S<25$, $S>127$, or unequal source width and height                                                  | Reject outside the initial profile.                                                    |
| Rooms enabled with missing size control, even $r_{\min}$, $r_{\min}<3$, $r_{\max}<r_{\min}$ or $r_{\max}>S-10$ | Reject.                                                                                |
| `noRooms` with room-size controls omitted                                                                      | Accept at the logical level; safe source arithmetic remains an integration obligation. |
| `noRooms` with room-size controls supplied                                                                     | Reject inactive settings; do not silently ignore them.                                 |
| Unknown density or corridor regime; requested dead-end removal                                                 | Reject.                                                                                |
| Missing explicit randomness; attempted implicit clock seeding                                                  | Prevent generation.                                                                    |
| Disconnected traversable output                                                                                | Preserve and identify every region; consuming task separately assesses applicability.  |
| Unqualified realization, unsafe access, interruption or generation failure                                     | No qualified conforming output; report the scoped limitation or failure.               |

## Verification and source qualification

Verification compares open passages, walls, diagonal contact, boundaries and disconnected regions under the selected profile. No traversable connection may be inferred merely from visual proximity.

The initial logical contract is resolved; scoped consistency assessment is recorded under [engineering verification](../foundations/verification.md#d2-assessment-and-readiness). This does not establish implementation safety, successful generation throughout the domain or whole-specification acceptance. Detailed-design obligations are: safe realization of the intended mechanism without reproducing known implementation defects; validation; explicit randomness; revision-specific source correspondence; handling of row-stride, tile-access, boundary and room-placement limitations; and executable qualification across the accepted configuration domain. A qualified Python realization is an implementation option, not a requirement to adopt the Objective-C source unmodified. The selected foundation and applicable source-use obligations are retained ([acquisition and external resources](../contracts/core/artifacts.md#artifact-acquisition-and-persistence)).

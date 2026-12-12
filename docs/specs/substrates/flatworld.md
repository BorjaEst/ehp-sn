# FlatWorld

**Specification ID:** `substrates.flatworld`  
**Depth:** D2 logical and scientific definition.

## Scientific definition

**Definition — Initial FlatWorld (Selected):** FlatWorld is a concrete spatial substrate in `ehp-research`, adopted to provide controlled regular environments for Arena and bounded Prospect acquisition investigations. It produces finite, static, non-periodic `SpatialTopology` instances with deterministic, undirected, unit-cost neighbor movements. Its spatial information is independently interpretable; tasks still establish applicability and acquisition sufficiency.

| Family  | Scientific topology                                                                                                                                                                                                                                   |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `grid4` | Rectangular lattice with positive integer width and height; positions are integer coordinate pairs in those bounds, with orthogonal neighbors at Manhattan distance one.                                                                              |
| `grid6` | Finite declared domain of axial coordinates for hexagonal cells; neighbor differences are $(1,0),(0,1),(-1,1),(-1,0),(0,-1),(1,-1)$, restricted to domain membership. The finite shape and dimensions must be declared by the selected configuration. |

**Requirement — FlatWorld production boundary:** FlatWorld shall identify its position domain, dimensions and shape, coordinate and directional interpretation, boundary properties and permitted connectivity. It shall produce no observations, trajectories or learning targets as part of this substrate responsibility. ObsField owns categorical assignments; Arena owns experience generation. Verification checks boundaries, reciprocal neighbor relations, absence of wraparound and diagonal `grid4` movements, six-neighbor `grid6` interiors where present, and independent interpretation without FlatWorld code. Singleton domains remain valid topology; task applicability may exclude them.

**Stable clauses:** `FlatWorld production boundary.a` — declared topology meaning. `FlatWorld production boundary.b` — no task or observation production within substrate responsibility.

## Information inputs and outputs

FlatWorld consumes an explicitly selected topology family and topology-dependent finite geometry. It outputs native Python `PositionDomain` information carrying position identities, membership and coordinate interpretation, and a NetworkX `SpatialTopology` carrying adjacency, direction interpretation and movement guarantees. Coordinate meaning and neighbor relations are scientific definitions, not selected storage types. A grid6 instance supplies its explicit finite axial-domain membership and shape; no single hexagonal shape is imposed. Concrete coordinate encodings, generation algorithms and source-independent consumption demonstrations remain detailed-design obligations; adoption establishes no measured model capability.

## Grid4 construction

**Grid4 geometry:** Coordinates are zero-based, with the complete rectangular domain

$$
V=\{0,\ldots,W-1\}\times\{0,\ldots,H-1\},\qquad |V|=WH.
$$

Two positions are adjacent precisely when $|x_1-x_2|+|y_1-y_2|=1$. The directional displacements are $(1,0),(0,1),(-1,0),(0,-1)$, restricted to domain membership. No additional geometry parameter or independently selected position count is needed.

## Grid6 construction

**Grid6 geometry:** The effective configuration shall unambiguously determine all domain membership:

$$
V\subset\mathbb Z^2,\qquad 1\le |V|<\infty.
$$

The six directional displacements are those defined above. Two positions are adjacent precisely when their difference is one of those displacements and both belong to $V$. Membership determines the finite shape and its dimensions; these are not additional independently supplied controls. There is no mandatory origin, single hexagonal shape or universal global-connectivity requirement. Disconnected components and isolated positions remain represented, without silently adding connections or removing positions to satisfy a consumer.

This does not introduce an obstacle mask or independently configurable edge removal: every permitted within-domain neighbor edge is present. Axial parallelogram and regular-hexagon construction profiles are not required initial capabilities; a later convenience profile must preserve the declared domain semantics and receive its own configuration definition. Concrete membership encoding remains detailed-design work.

## Output guarantees

| Property                                      | Fixed meaning                                                            |
| --------------------------------------------- | ------------------------------------------------------------------------ |
| Boundaries                                    | Finite and non-periodic; no wraparound                                   |
| Connectivity                                  | Undirected, without self-loops; all within-domain neighbor edges present |
| Movement cost                                 | 1 per edge                                                               |
| Topology evolution                            | Static                                                                   |
| Construction                                  | Deterministic for the selected family and geometry                       |
| Independent edge removal or obstacle controls | Unsupported                                                              |
| Observation or experience generation          | Unsupported; retain ObsField and task ownership                          |
| Randomness                                    | Not applicable; no FlatWorld seed or random-source parameter             |

The illustrative `periodic = false` conveys the fixed boundary property, not a configurable periodic-topology capability or a required concrete key. Attempts to change fixed guarantees are unsupported. Experiment-level randomness for other components does not become a FlatWorld input.

Position membership and count, displacement set, adjacency, position degree and geometry properties shall follow from the selected family and geometry, not independent configuration values.

## Configuration contract

**Requirement — FlatWorld logical configuration:** Initial FlatWorld shall apply the following inventory. Names denote logical concepts, not concrete TOML keys or coordinate encodings. Dimensions are counts of positions; coordinates are dimensionless lattice indices, not physical distances.

| Parameter                   | Domain and meaning                                                      | Presence / activation                      | Default |
| --------------------------- | ----------------------------------------------------------------------- | ------------------------------------------ | ------- |
| Topology family             | `grid4` or `grid6`                                                      | Required                                   | None    |
| Width $W$                   | Positive integer; number of grid4 positions along the first coordinate  | Required for `grid4`; inactive for `grid6` | None    |
| Height $H$                  | Positive integer; number of grid4 positions along the second coordinate | Required for `grid4`; inactive for `grid6` | None    |
| Axial domain membership $V$ | Nonempty finite explicitly defined subset of $\mathbb Z^2$              | Required for `grid6`; inactive for `grid4` | None    |

FlatWorld requires explicit topology selection and topology-dependent finite geometry. No topology or geometry default is supplied. Derived information and output follow from the selected family and geometry, not independent configuration values. Apply the identity rules of the substrate contract: deterministic equality of geometry alone does not establish shared declaration identity. Record the effective family and finite geometry sufficiently to reconstruct their scientific meaning, without introducing a resource wrapper or a geometry-generation framework.

| Configuration or condition                                                                                 | Required disposition                                              |
| ---------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------- |
| `grid4`, $10\times10$                                                                                      | Valid: 100 positions.                                             |
| `grid4`, $1\times10$                                                                                       | Valid: linear topology.                                           |
| `grid4`, $1\times1$                                                                                        | Valid: singleton, no edges.                                       |
| `grid4`, zero, negative or fractional dimension; missing width or height                                   | Reject.                                                           |
| `grid6`, nonempty finite integer axial domain                                                              | Valid, including singleton and disconnected domains.              |
| `grid6`, empty or missing domain or noninteger coordinate                                                  | Reject.                                                           |
| Missing or unsupported topology family                                                                     | Reject.                                                           |
| `grid4` with axial-domain control; `grid6` with width or height controls                                   | Reject inactive settings.                                         |
| Periodic, directed or dynamic topology, non-unit cost, self-loops or independently removed edges requested | Reject unsupported departure from fixed guarantees.               |
| Observation vocabulary, experience-generation or FlatWorld seed parameter                                  | Reject outside FlatWorld configuration.                           |
| Positive-length Arena movement on a singleton                                                              | Task-level incompatibility, not invalid FlatWorld geometry.       |
| Consumer requires connected topology but supplied grid6 domain is disconnected                             | Consumer-level incompatibility; retain the valid declared domain. |

## Verification

Verification checks declared boundaries, reciprocal neighbor relations, absence of wraparound and diagonal `grid4` movements, six-neighbor `grid6` interiors where present, and independent interpretation without FlatWorld code. The initial FlatWorld logical configuration is resolved; the scoped documentation-level assessment is recorded under [engineering verification](../foundations/verification.md#d2-assessment-and-readiness). No remaining scientific configuration choice is delegated to detailed design for this profile. Concrete TOML syntax, coordinate and domain encodings, generation algorithms, validation implementation and executable resource and consumer conformance remain detailed-design obligations. This does not establish implementation conformance or whole-specification acceptance.

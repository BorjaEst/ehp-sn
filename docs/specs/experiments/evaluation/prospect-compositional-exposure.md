# Prospect compositional exposure

**Specification ID:** `experiments.evaluation.prospect-compositional-exposure`  
**Depth:** D2 logical and scientific definition.

This document defines the conservative initial Prospect exposure regime: what counts as an exposed route, which spatial correspondences preserve equivalence, how reverse traversal is excluded and when a query is eligible for a compositional novelty claim.

## Exposure scope

**Local requirement — Prospect exposure scope (Selected):** A compositional novelty claim shall account for all relevant permitted prior learning, environmental acquisition and earlier-query exposure under the declared continuity regime.

A compositional novelty claim accounts for all relevant permitted prior learning $\mathcal X_{\mathrm{prior}}$, environmental acquisition $\mathcal X_{\mathrm{acq}}$ and earlier-query exposure $\mathcal X_{\mathrm{query}}$ under the declared continuity regime. Let $\mathcal X=\mathcal X_{\mathrm{prior}}\cup\mathcal X_{\mathrm{acq}}\cup\mathcal X_{\mathrm{query}}$. Earlier prospective solutions or feedback are included, or prevented from influencing later queries by independent-query restoration.

## Scientific route characterization

Characterize a route scientifically as $\tau=(w,P,A,O,C)$: environmental realization, ordered positions, movement actions, observations and realized semantic progression. This characterization supplies no logical information model or storage schema. It compares possible realizations rather than arbitrary oracle tie-breaking, and it does not establish that unvisited remote cells are relevant.

## Route equivalence

Scientifically irrelevant identifier changes, encodings, coordinate translations and applicable grid symmetries do not create novelty. Equivalence additionally requires equal sets of category-valued semantic traces realized at the corresponding ordered occurrence indices under the declared progression rule, including the same initial and completion meaning. Different whole environmental identities are irrelevant when the route-support correspondence holds. Correspondence is not inferred solely from equal realization or position identifiers, action sequences or graph topology.

## Spatial correspondence

In the bounded grid4 investigation, compare the visited spatial support and its induced permitted-movement graph, not unvisited remote cells. A match requires equal movement count and one translation composed with a square-lattice rotation or reflection mapping every ordered position of one route to the other. The allowed linear maps are the eight signed coordinate-permutation matrices of the square grid. The map preserves position equality and revisits, induced adjacency including nonconsecutive visited positions, unit costs, each movement under the same direction transformation and the categorical assignment at every mapped position without renaming categories. Changes in unvisited regions neither establish nor remove a match. Mere graph isomorphism outside these geometric maps, equal action strings without category or spatial correspondence and category permutations are not admitted transformations.

## Reverse-route exclusion

**Local requirement — Complete reverse-route exclusion (Selected):** For the initial conservative investigation, prior traversal of the same complete spatial route backwards, including within a longer history or under an admissible spatial correspondence, shall exclude the candidate from the novel population even when its reversed semantic trace would not be admissible. This is an additional conservative exposure exclusion, not an assertion that reversal preserves directed semantic validity. A reverse match preserves the corresponding positions, categorical assignments and reversed movement meaning; equal action strings alone are insufficient. This does not change task validity.

## Contiguous exposure matching

Let $\sim$ denote ordinary scientific route equivalence, $\operatorname{RevMatch}(\tau,\rho)$ the separate conservative reverse-spatial match, $\operatorname{Sub}(\mathcal X)$ the complete contiguous routes and subroutes within the histories, and

$$
\operatorname{ExposureMatch}(\tau,\rho)=(\tau\sim\rho)\lor\operatorname{RevMatch}(\tau,\rho).
$$

Separate episodes do not create an experienced contiguous route across an unexecuted boundary. Constituent transitions, overlapping partial routes or separate partial trajectories are permitted provided no contiguous exposure contains a complete equivalent route or its excluded spatial reverse; separate histories may collectively supply every constituent relation.

## Compositional novelty criterion

$$
\operatorname{Novel}(\tau,\mathcal X)\quad\Longleftrightarrow\quad
\nexists\rho\in\operatorname{Sub}(\mathcal X):\operatorname{ExposureMatch}(\tau,\rho).
$$

Spatial composition and novel semantic composition are distinguished: a new spatial route over a familiar complete semantic trace establishes no novel abstract semantic sequence. Novelty is assessed on complete spatial composition, not on each information dimension separately, so familiar observations, assignments, environmental realizations, a scientifically different spatial context with the same action sequence, or a familiar semantic progression over different spatial relationships remain eligible.

## Query eligibility

**Selected — Strong initial query-level criterion:** Every optimal route shall be novel,

$$
\forall\tau\in\mathcal S^*(q):\operatorname{Novel}(\tau,\mathcal X).
$$

Initial common-optimum sufficiency ensures a nonempty relevant solution family; an empty optimal set cannot pass by vacuity. A single novel optimum or multiple all-novel optima qualify; any exposed optimum excludes the query, and unknown relevant exposure makes eligibility undetermined. These judgments apply only to investigation eligibility: an exposed optimum remains a valid optimal Prospect answer. Broader investigations may instead assess novelty of the actual predicted answer and declare the weaker scope.

## Undetermined exposure

Unknown relevant exposure or correspondence leaves novelty unestablished and the query ineligible; it is never classified as eligible. Incomplete route, support or semantic interpretation context likewise leaves the match undetermined. Cumulative regimes are separate conditions, not a relaxation of the determination rule.

## Exposure verification

Actual exposure records, symmetry and correspondence choices and eligibility judgments are verified for each investigation rather than assumed. A finite constructive assessment exists for the bounded regime: with $|V|\le9$ and $|O|=4$, a shortest first-goal solution needs at most $|V||O|-1=35$ movements when a goal is reachable, including zero movement for initial completion. Every candidate optimal answer and its finite semantic realizations can therefore be compared with the relevant contiguous exposure windows of equal length under the fixed finite correspondence family; translation is determined by candidate alignment and needs no unbounded search. Insufficient history or context leaves the result undetermined. Finite realizability does not imply acceptable scaling performance; concrete algorithms, workload limits and independently checked witness fixtures remain detailed-design obligations.

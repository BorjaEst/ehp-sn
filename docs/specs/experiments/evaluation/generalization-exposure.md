# Generalization and exposure

**Specification ID:** `experiments.evaluation.generalization-exposure`  
**Depth:** D2 logical and scientific definition.

Generalization claims require a declared novelty dimension, permitted prior knowledge, held-out information and a comparability argument. Query novelty alone does not establish compositional or spatial generalization.

## Scientific generalization

**Local requirement — Generalization declarations:** Each investigation making a generalization claim shall declare the permitted prior, learning and acquisition knowledge, what is held out, permitted adaptation, the novelty dimensions and the comparison and evaluation conditions. Query novelty alone shall not establish compositional or spatial generalization, and overlapping dimensions shall be identified rather than silently attributed to one capability.

## Novelty dimensions

| Dimension        | Information unseen under the declared learning or acquisition scope                          |
| ---------------- | -------------------------------------------------------------------------------------------- |
| Sensory          | Observation assignments or sensory content                                                   |
| Spatial          | Environmental or spatial realizations                                                        |
| Query            | Particular start–goal problems                                                               |
| Compositional    | Complete compositions of known constituent relations                                         |
| Semantic         | Semantic structures or relationships                                                         |
| Representational | Meaningful alternative model-facing representations of scientifically equivalent information |

Initial task priorities: Arena targets sensory and spatial novelty, with transfer conditions establishing what structural knowledge is shared; RouteBind targets spatial and query novelty with a fixed semantic graph, so compositional novelty needs separate evidence; Prospect targets compositional novelty, where new queries are relevant but insufficient and spatial, sensory or semantic novelty is optional and separately controlled. These are initial scientific priorities, not permanent task restrictions.

## Scientific partition selection

**REQ-0009 — Scientific partition selection:** When an evaluation design uses partitions, experiments shall select and justify them and their novelty conditions according to hypotheses and controls, within the task's grouping and independence constraints. Partition enforcement follows partition integrity; information visibility follows the access rules.

**Stable clauses:** `REQ-0009.a` — selected and justified partitions and novelty for the hypothesis; `.b` — selection within task grouping and independence constraints.

Changing only serialization or a software object representation primarily tests interoperability, not scientific representational generalization. A scientific representational claim requires a meaningful change in the investigated model's input or knowledge representation and declared preserved information. MazeHard reproduction uses held-out problems in the identified benchmark partitions; generated alternative layouts or difficulty distributions are separately scoped.

## Scientific equivalence

An equivalence judgment must preserve the relevant spatial relationships, movement meaning, categorical assignments and semantic interpretation. The same action sequence in a scientifically different spatial context, or the same semantic progression through different spatial relationships, can remain eligible. Correspondence is not inferred solely from equal identifiers, action sequences or graph topology, and category renaming or a changed encoding does not create novelty. Unsupported equivalence judgments leave a novelty claim unestablished.

## Prior knowledge and exposure

A compositional novelty claim accounts for all relevant permitted prior learning, environmental acquisition and earlier-query exposure under the declared continuity regime. Separate episodes do not create an experienced contiguous route across an unexecuted boundary. Earlier prospective solutions or feedback are included in the exposure account or prevented from influencing later queries by independent-query restoration.

## Learning and adaptation conditions

Permitted adaptation is declared: whether parameters are frozen, whether acquisition is repeated, and which knowledge is considered available. Representational and semantic capabilities are separately claimed only with evidence that isolates them.

## Generalization evidence

Evidence identifies the held-out information, the exposure control, the comparison and the uncertainty units. A finding supports its declared conditions; broader comparability requires its own evidence. An identifier change or alternate encoding alone demonstrates no new composition.

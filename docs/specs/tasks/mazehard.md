# MazeHard

**Specification ID:** `tasks.mazehard`  
**Depth:** D2 logical and scientific definition.

## Scientific definition

MazeHard is a fixed externally defined benchmark task investigating shortest-path reasoning over explicitly provided spatial problems (Wang et al., §§3.1–3.2; Sapient dataset `maze-30x30-hard-1k`). It contains the layout, problem conditions and reference answers and requires **zero independently supplied substrate instances**. The task may internally construct `SpatialTopology` instances without creating a substrate dependency. MazeHard owns acquisition, interpretation, preparation, validation, information access and evaluation; HRM owns solver computation.

## Information inputs and outputs

MazeHard consumes an authorized, identified benchmark source and produces a `ProblemDataset` routing profile in which each problem is an explicit maze with start and goal, a separate reference answer, original partition membership and an evaluation specification. The task interprets source characters into spatial positions and reference masks; numeric source tokens are not universal EHP identities.

| Information                 | Model input            | Supervision        | Evaluation |
| --------------------------- | ---------------------- | ------------------ | ---------- |
| Maze layout, start and goal | Yes                    | —                  | Yes        |
| Reference route             | No                     | Yes                | Yes        |
| Oracle pathfinding          | No                     | As authorized      | Yes        |
| Alternative optimal routes  | No                     | Extended protocols | Yes        |
| Difficulty metadata         | Not in reference input | Not required       | Optional   |

This explicitly provided problem differs from Prospect's reasoning over previously acquired knowledge. Information access remains subject to [REQ-0002](../foundations/science-arch.md#information-access).

## Benchmark adoption

The inspected dataset revision is `549754de3d67eebe57b6b22c7d226b9412d55b07`, with CSV columns `source,question,answer,rating`, 1,000 training and 1,000 test records. Each question and answer is a row-major 900-character 30×30 grid. The question identifies walls, open cells, one start and one goal; the answer preserves those features and marks interior reference-path cells `o`. All source fields in this revision are empty; they provide no individual generation lineage. The publication disables Maze augmentation and defines difficulty through shortest-path length.

The official HRM preparation code defines the following representation. Numeric tokens are reference-implementation encodings, not universal EHP identities.

| Character | Meaning                         | Reference token |
| --------- | ------------------------------- | --------------- |
| `#`       | Wall                            | 1               |
| Space     | Traversable position            | 2               |
| `S`       | Start                           | 3               |
| `G`       | Goal                            | 4               |
| `o`       | Interior solution-path position | 5               |
| —         | Padding                         | 0               |

The underlying Searchformer maze formulation supplies orthogonal movement and unit transition cost.

## Source applicability and authorization

The previously inspected dataset metadata supplies no license declaration; applicable permission remains unestablished. The dataset is Selected as the scientific benchmark reference, while project retention, training use and redistribution remain blocked until applicable authorization is established ([acquisition and external resources](../contracts/core/artifacts.md#artifact-acquisition-and-persistence)). HRM code's Apache-2.0 license does not establish dataset permission. A retained or prepared resource must demonstrate source correspondence, not merely have a matching directory name. Unestablished applicable dataset-use authorization blocks the dependent acquisition or use; synthetic source-independent fixtures may support evaluator checks but shall never be reported as MazeHard results.

## Problem formulation

A problem is $q=(G_S,s,g)$, with $G_S=(V_S,E_S)$ and $s,g\in V_S$. For finite route $\tau=(p_0,\ldots,p_n)$, spatial validity requires $p_0=s$, $p_n=g$, every $p_i\in V_S$, and $\{p_i,p_{i+1}\}\in E_S$ for all $0\le i<n$. Thus

$$
L(\tau)=n,\qquad L^*(q)=d_{G_S}(s,g),\qquad
\operatorname{Optimal}(\tau;q)\iff\operatorname{Valid}(\tau;q)\land L(\tau)=L^*(q).
$$

Every valid minimum-length route is scientifically optimal. Source-preserving conversion shall retain original problems, reference answers and partition membership for reproduction investigations.

**Selected — Initial MazeHard generalization boundary:** Preserve the released train/test split unchanged. Initial generalization claims concern held-out exact maze instances under that split, not structural independence under spatial transformations or transfer to new sizes, generation distributions or difficulty conditions. Symmetry-equivalent instances may occur across partitions; their presence would limit interpretation without invalidating released-split performance. Symmetry-aware assessment remains a separately reported extended analysis, not a mandatory new partitioning protocol or equivalence algorithm. Distributional generalization is an extended investigation.

## Dataset preparation

Preparation reads the authorized source, preserves question, answer and partition membership, maps characters to tokens, and constructs the explicit maze input plus separate reference and evaluation information. It discards source and rating metadata from model records in the reference pathway and defaults to no augmentation. Lossless conversion or tokenization preserves problem identity; walls, start or goal changes create a new problem; another optimal answer changes reference information, not necessarily the routing problem. Filtering creates an identified derived dataset or selection; changed membership creates a new partition definition. The prepared dataset retains source-record correspondence and conversion provenance.

**Reported executed source-data analysis — not EHP model conformance:** A prior audit reports that a standard-library CSV parser and independent unit-cost breadth-first search inspected every train and test record at the revision above. The checks assessed dimensions and character meaning, unique endpoints, solvability, preserved nonpath cells, connected induced reference masks with the selected endpoint and interior degrees, optimal movement count and shortest-path multiplicity. It reports no failing records in those checks. Original execution artifacts are unavailable; the table and byte hashes below retain the reported findings and input identities, not an independently inspectable execution record. The audit has not been repeated while dataset authorization remains unresolved. Exact question strings reportedly have zero train/test overlap; this does not establish absence of symmetry-equivalent or other scientific grouping overlap.

| Audit quantity                                       | Train       | Test        |
| ---------------------------------------------------- | ----------- | ----------- |
| Records / unique question strings                    | 1000 / 1000 | 1000 / 1000 |
| Stored rating range                                  | 110–147     | 110–154     |
| Optimal movement-count range                         | 109–146     | 109–153     |
| Records with rating $=L^*+1=\#o+2$                   | 1000        | 1000        |
| Valid induced-path reference masks of optimal length | 1000        | 1000        |
| Problems admitting more than one shortest route      | 1000        | 1000        |

The recorded CSV SHA-256 values are `25f9e39b5aee16967da41ba63b2d1d75cf608c2360d8a1419d827f9859dbafa0` (train) and `5120d52088fb3f8036e62e90103808a79ba58847d8601f9451f40991b0903a62` (test). These identify audited bytes, not EHP scientific realization identifiers or permission to redistribute them.

**Difficulty interpretation:** For this revision, stored rating is the number of vertices in its reference shortest path, including S and G; EHP movement length is one less. This is a complete empirical correspondence for the inspected records, not recovered authors' CSV-generation code. The publication's "exceeds 110" phrase does not literally match the released lower bound 110 under that vertex-count interpretation. Preserve the released data unchanged and disclose this boundary discrepancy; do not remove rating-110 records or redefine movement units to make the prose match.

The inspected upstream Searchformer source generates bounded four-neighbor unit-cost problems and A\* reference plans. Its rollout evaluator counts **plan positions**, including start and goal; its correctness checks endpoint agreement, avoiding walls and Manhattan-distance-one successive positions, then its reporting compares plan-position count with reference-plan-position count. That supports the units distinction. It does not identify the unpublished Sapient filtering and CSV-construction path or the commercial or API evaluator used for CoT baselines. Its evaluator has its own token syntax and does not directly consume HRM masks. Source provenance must not be reconstructed from a similar procedure alone.

## Information availability

The explicit maze layout, start and goal are model-visible. The reference route, oracle pathfinding, alternative optima and difficulty metadata are not model inputs. Construction and evaluation truth remain evaluator-side. Bindings consume permitted views and preserve answer correspondence; a reference link does not authorize model access.

## Solution semantics

**Definition — Initial unambiguous MazeHard path mask (Selected):** Let $P$ contain all positions marked by a submitted mask, including start and goal under the established representation convention. For finite undirected source topology $G_S$, every member must be a traversable position in $V_S$. For distinct $s,g$, the induced graph $G_P=G_S[P]$ shall satisfy

$$
s,g\in P,\qquad G_P\text{ connected},\qquad
\deg_{G_P}(s)=\deg_{G_P}(g)=1,\qquad
\deg_{G_P}(v)=2\quad\forall v\in P\setminus\{s,g\}.
$$

A finite connected graph with these degrees is a single simple path: following the only unused edge from the degree-one start cannot branch, and a separate cycle would contradict connectedness. Orientation from $s$ to $g$ fixes its ordered interpretation, with $L(\tau)=|P|-1$. For a separately admitted $s=g$ problem, only $P=\{s\}$ represents the zero-movement solution. No claim is made that the source benchmark contains this boundary case.

This profile requires the _induced_ graph to be a path. A marked set with a chord or extra adjacency is not rescued by selecting a favorable ordering; an otherwise valid ordered-route representation can have different expressive scope. Every shortest unit-cost simple route is chordless, since a chord would permit a shorter route. This supports shortest-path assessment without declaring every valid longer ordered route expressible by an unambiguous mask.

## Path-mask interpretation

| Submitted mask                                                         | Scientific assessment                                                                                             |
| ---------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Unambiguous shortest path, including an alternate optimum              | Evaluable, valid and optimal; reference-label outcome remains separate.                                           |
| Unambiguous longer path                                                | Evaluable, valid and suboptimal; apply the selected normalized route quality.                                     |
| Branch, cycle or chord preventing a unique represented path            | Unevaluable as an ordered route; no branch removal or privileged path selection.                                  |
| Marked wall, out-of-domain position or disconnected extraneous marking | Invalid mask; do not invent an ordered route or automatic route-quality score.                                    |
| Missing segment or endpoint in a submitted mask                        | Fails the complete-mask conditions; record invalid or incomplete submission as applicable, without completing it. |
| Missing or uninterpretable prediction                                  | Unevaluable.                                                                                                      |

Mask validity, ordered-route evaluability and route validity are separate judgments. An interpretable complete ordered route that fails the task is invalid and has $J=0$ under the shared routing quality; a rejected mask lacking such an interpretation has no automatic route-quality score. Later design may use any equivalent validation and decoding algorithm.

## Evaluation

Inspection of `models/losses.py` and `pretrain.py` establishes token accuracy and exact sequence accuracy in the released pathway. For evaluated non-ignored positions $I$,

$$
C_{\mathrm{ref}}(\hat y,y)=\mathbb 1[\forall j\in I:\hat y_j=y_j].
$$

This measures reference-label agreement, which can reject a different scientifically optimal route. The README directs Maze evaluation to `eval/exact_accuracy`; no alternate-path check occurs in this metric path. The publication's §3.2 statement about corresponding APIs concerns CoT baseline scores, not an identified replacement evaluator for HRM. Its §3.1 validity and optimality description is broader than exact-label agreement on mazes with ties.

**Requirement — MazeHard dual evaluation:** Benchmark-reproduction investigations shall preserve and report the identified reference-compatible evaluation separately from EHP scientific path evaluation. Scientific evaluation shall distinguish spatial validity, shortest-path success, relative quality of valid suboptimal answers and reasoning cost. All valid shortest alternatives shall count as scientifically optimal, even when a reference-label metric distinguishes them. Any disagreement shall be reported rather than silently changing the source metric or treating exact reference equality as universal correctness. Generalization follows declared held-out conditions.

**Stable clauses:** `MazeHard dual evaluation.a` — separate reference-compatible and scientific evaluation. `MazeHard dual evaluation.b` — scientific validity, quality and cost distinctions. `MazeHard dual evaluation.c` — reported metric disagreements.

| Predicted solution         | Reference exact accuracy | Scientific validity | Scientific optimality |
| -------------------------- | ------------------------ | ------------------- | --------------------- |
| Reference shortest route   | 1                        | 1                   | 1                     |
| Alternative shortest route | 0                        | 1                   | 1                     |
| Valid longer route         | 0                        | 1                   | 0                     |
| Invalid route              | 0                        | 0                   | 0                     |

The table assumes faithful reference encoding and a valid shortest reference. Scientific graded quality uses the shared normalized movement-length score and evaluation domain, applied to this task's spatial solution set. An optimum of 20 and valid route of 22 movements gives $J=20/22\approx0.909$. This does not replace reference-label evaluation or select an extended learning objective.

Inspection compares two different equal-length shortest routes, a valid longer route, an invalid shortcut and an encoding mismatch. Record both scientific and reference-compatible outcomes, with the source evaluator's actual behavior established before comparison claims. Quality-aware supervision, curricula, reinforcement learning and additional control are explicit HRM extensions when they change its reference formulation; they cannot be reported as unchanged benchmark reproduction ([reference fidelity](../models/hrm-act/verification.md)).

**Reproduction claims:** Replicating the original implementation is not mandatory. A declared released-behavior comparison must identify dataset bytes, code, formulation and dependencies, no-augmentation preparation, training conditions, checkpoint-selection policy, maximum-segment evaluation and the exact-label metric. A publication-result reproduction must additionally justify equivalence of the intended publication evaluation, training and data version and selection conditions. The accessible paper and released path do not establish an HRM alternate-optimum API or prove that its reported aggregate numbers used such an API; this remains a source-provenance limitation. Report a released-behavior comparison as that scope, and any publication comparison with the discrepancy explicit. EHP scientific path evaluation remains independently defined and never substitutes for the reference metric. No checkpoint was executed or trained during the source-data audit.

## Configuration contract

**Selected — Initial logical configuration:** MazeHard selects an externally defined fixed benchmark, not a configurable maze generator. The following two-input contract applies under the [component configuration contract](../foundations/config.md#component-configuration-contract). The scoped documentation assessment belongs to [engineering verification](../foundations/verification.md#d2-assessment-obligations-and-scoped-owner-findings); this selection does not establish whole-specification closure or authorize dataset use.

| Logical parameter         | Domain and meaning                                                                                                                                                                          | Presence / default                      |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------- |
| Benchmark profile         | Supported MazeHard profiles; initially only `sapient-maze-30x30-hard-1k`, identifying the dataset and revision                                                                              | Required explicit selection; no default |
| Source resource reference | Identified external source or retained dataset compatible with the selected profile, with provenance sufficient to establish source identity, revision and any source-preserving conversion | Required at composition; no default     |

The source reference permits reuse of an already acquired compatible resource; it neither requires a new download per experiment nor authorizes substituting scientifically different data. Concrete reference syntax, keys, paths and validation mechanisms belong to detailed design.

| Fixed scientific setting | Initial profile value / governing definition                                                                                                                 |
| ------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Dataset identity         | `sapientinc/maze-30x30-hard-1k`                                                                                                                              |
| Dataset revision         | `549754de3d67eebe57b6b22c7d226b9412d55b07`                                                                                                                   |
| Grid and movement        | 30 × 30; four-neighbor orthogonal connectivity; unit cost per movement; non-periodic boundaries                                                              |
| Records and membership   | 1,000 training and 1,000 test records; original released partition membership preserved                                                                      |
| Augmentation             | None in the initial profile                                                                                                                                  |
| Objective                | Shortest path under the scientific validity and optimality definitions                                                                                       |
| Solution representation  | Initial unambiguous path mask; numeric source tokens are not universal EHP identities                                                                        |
| Evaluation               | Scientific validity, optimality and relative-quality semantics; separate reference-compatible exact-label accuracy mandatory for reproduction investigations |

These are fixed profile conditions, not independently adjustable parameters. Hexagonal connectivity, new dimensions, generated problems, augmentation or changed partitions require an explicitly introduced scientific extension or profile; they are not overrides of the initial benchmark.

**Resource and contract ownership:** MazeHard interprets source walls, traversability, endpoints, reference solutions and partition metadata, and owns acquisition, conversion, preparation and scientific validation. It may directly construct `PositionDomain`, `SpatialTopology` and compatible observation information under the shared contracts. Start and goal, reference solution, partition membership and difficulty retain their task-specific meaning. No FlatWorld, Dungeon or ObsField instance is required. Prepared datasets retain correspondence to the source; the task–model binding controls permitted inputs and output interpretation, and the task evaluator applies the dual evaluation. Shared contract reuse does not transfer scientific ownership to a substrate or binding.

| Setting or decision                                                                   | Owner / constraint                                                                               |
| ------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------ |
| Dataset identity, original partitions, difficulty interpretation and dataset validity | MazeHard                                                                                         |
| Learning-subset selection and difficulty curriculum                                   | Experiment; select from the existing training partition without redefining the benchmark dataset |
| Sampling order and training epochs                                                    | Learning procedure / experiment                                                                  |
| Batch size                                                                            | Learning execution                                                                               |
| Reasoning iterations                                                                  | Scientific model, within its declared formulation and experiment-selected conditions             |
| Reward and objective use, optimizer settings                                          | Learning procedure, preserving model-owned semantics and disclosed extensions                    |
| Reasoning-cost measurement                                                            | Experiment-declared protocol; not a redefinition of task success                                 |

For example, a curriculum could begin with training records whose optimal movement counts are 109–120 and progressively expose harder training records. The reported ranges are ranges, not a frequency distribution. Such a curriculum is a separately declared training protocol, not unchanged reproduction of HRM's original training conditions. Difficulty metadata does not thereby become an authorized model input.

Evaluation is not a switchable success criterion. All valid shortest alternatives remain scientifically optimal, reference-label disagreement remains separately reported, and ambiguous masks receive no privileged repair. For valid interpretable routes, the shared normalized score applies. Invalid interpretable routes and unevaluable masks retain their distinct dispositions. Choosing how learning uses an evaluation score does not change task validity or optimality.

**Illustrative composition — not a concrete schema:** A reusable task configuration at `config/tasks/mazehard/reference.toml` could contain `profile = "sapient-maze-30x30-hard-1k"`. An experiment could select it with compatible resources, model and learning configurations under `[experiment]`, `[task]`, `[resources]`, `[model]` and `[learning]` tables. The paths, keys and reference syntax are illustrative detailed-design decisions, not newly selected schemas or source-identity evidence. Effective settings and identified resource correspondence remain record obligations.

**Validation and failure disposition:** MazeHard owns profile and dataset validation; composition enforces required references and cross-component compatibility. Missing required settings or references, unknown settings or profiles, attempted fixed-condition overrides, incompatible source identity or revision, invalid source spatial, problem or reference semantics, changed problem meaning or partition membership during conversion, and incompatible binding or resource information prevent dependent execution with the violated condition identified. An unestablished dataset-use authorization blocks the dependent acquisition or use; this is a scientific-legal gate, not an unresolved configuration-design choice.

## Verification

### Dataset audit and reproduction boundary

Reproduce the rating and length relations on the identified bytes; compare two tied shortest masks with different reference outcomes; preserve all source records including minimum-rating examples; detect altered walls, endpoints and split membership; and check that rating or source metadata never becomes an undeclared model feature. New prepared-array serialization still needs conversion equivalence checks even though these source records pass scientific inspection.

**Scoped closure disposition:** Explicit profile selection and an explicit compatible source reference exhaust the initial task settings. No independently supplied substrate, generation or augmentation controls, implicit benchmark default or additional configuration framework is introduced. The scoped documentation assessment covers compatible external and retained supply; missing or unknown settings; revision, conversion and split mismatches; attempted fixed-condition overrides; unauthorized use; experiment-owned curricula without test leakage; alternate optima and ambiguous masks. Author acceptance and that assessment close MazeHard's owner-level logical configuration criterion only. Dataset-use authorization remains a separate unresolved gate. Concrete schemas, conversion and validation algorithms and executable conformance evidence remain detailed design; other owners' configuration obligations and whole-specification acceptance remain open.

# EHP

**Specification ID:** `foundations.ehp`  
**Depth:** D2 logical and scientific definition.

EHP is a scientific research framework and ecosystem for investigating relational memory, cognitive maps, spatial navigation, semantic–spatial relationships, hierarchical reasoning, prospective reasoning, and computational-neuroscience learning models.

<a id="purpose-and-scope"></a>

## Purpose and scientific motivation

EHP studies how a model can learn relationships that generalize, associate them with experience in a particular environment, and use that knowledge to reason about situations it has not encountered in full.

Consider two environments with the same spatial layout. Moving right from the leftmost position has the same structural effect in both, but the observations at the three positions could be X–Z–Y in one environment and Y–X–Z in the other. Knowledge of the layout may transfer; predicting which observation comes next still requires information about the particular environment. The [Tolman–Eichenbaum Machine](https://pubmed.ncbi.nlm.nih.gov/33181068/) motivates this distinction between reusable relationships and environment-specific associations. It does not prescribe a decomposition for all EHP models or establish biological validity.

| Kind of knowledge | Illustrative example |
| --- | --- |
| Generalizable | How a movement changes position in a compatible layout. |
| Environment-specific | Which observation is associated with a position in this environment. |
| Query-derived | A candidate route constructed for the current goal. |

A model may have experienced the constituent relationships of a route without ever having experienced the complete route. Prospective reasoning asks whether the model can use acquired knowledge to construct and evaluate such candidates without acquiring more environmental information. [Prospect](../tasks/prospect.md) and its [controlled evaluation](../experiments/evaluation/methodology.md#prospect-attribution-and-controls) define novelty, permitted information, evidence sufficiency and optimality. The example above illustrates the motivation, not an experiment or a demonstrated transfer result.

## Contributions and success criteria

EHP pursues three complementary contributions:

- **Framework development:** establish generic scientific abstractions, shared contracts, computational mechanisms, and infrastructure for independent scientific development and interoperability.
- **Scientific model and component development:** implement concrete scientific capabilities that exercise and evaluate the framework and support reproduction, comparison, extension, and development of scientific models.
- **Scientific investigation:** conduct reproducible investigations, evaluate hypotheses, compare approaches, and potentially generate new scientific knowledge.

**Requirement — Independent contribution success:** Success shall be assessed independently for framework usefulness (independent contracts, interoperability, reusable computation), implementation fidelity (correct realization of specified formulations), and scientific knowledge (methodologically sound positive, negative, or inconclusive findings). Success in one dimension shall not establish another; scientific usefulness does not require confirming a hypothesis. Evaluation follows [scientific evaluation](../experiments/evaluation/methodology.md).

**Stable clauses:** `Independent contribution success.a` — separate contribution assessments. `Independent contribution success.b` — no inference of one success from another.

![Three branches from EHP connect framework development, model development and investigation to separate usefulness, fidelity and knowledge assessments.](../../assets/ehp-contribution-model.svg)

*EHP's three complementary contributions and their independently assessed outcomes.*

The following examples distinguish evidence for each contribution; they are not new acceptance criteria.

| Dimension | Supporting evidence | Discriminating failure |
| --- | --- | --- |
| Framework usefulness | Independently developed capabilities compose through declared scientific contracts and correspondence. | A consumer needs undocumented producer assumptions, even if predictions are correct. |
| Implementation fidelity | Computation and behavior conform to the specified formulation under applicable conditions. | A consequential modification is presented as faithful reproduction. |
| Scientific knowledge | The finding is justified by the experimental conditions, controls and evidence. | Information leakage, implementation defects or invalid controls are interpreted as evidence about the hypothesis. |

Separate assessment does not imply statistical independence or forbid evidential prerequisites. A claim about a reference model can require evidence of implementation fidelity, but fidelity alone does not establish that the experiment supports the claim. A faithful implementation can yield a valid negative result; a well-controlled comparison with wide uncertainty can yield a valid inconclusive result. High accuracy after an undisclosed modification neither establishes fidelity nor supports a claim of reference reproduction.

Similarly, the [National Academies](https://www.ncbi.nlm.nih.gov/books/NBK547535/) distinguish computational reproducibility under the original conditions, replication using independently obtained data, and generalizability to new contexts. Each claim needs evidence appropriate to it. Within EHP, [scientific evaluation](../experiments/evaluation/methodology.md) governs findings and [engineering verification](verification.md) governs engineering evidence and its limits.

## Scientific objectives and quality goals

EHP seeks to enable researchers to:

- develop independently meaningful scientific contracts and generic capabilities that support compatible implementations beyond the initial research components;
- obtain, produce, preserve, and reuse scientifically interpretable information;
- construct research problems with explicit applicability, information-access, output, and evaluation rules;
- integrate suitable computational models and learning procedures without exposing unauthorized information or binding consumers to specific producers;
- compare investigations under recorded and scientifically meaningful conditions;
- test reusable capabilities independently of the experiments that use them; and
- progress towards more sophisticated scientific problems by consistently expressing, implementing, verifying, and reusing scientifically equivalent or compatible capabilities while preserving distinct mechanisms.

The six quality goals below explain how existing requirements apply; they introduce no additional requirements or metrics.

| Quality goal | Observable interpretation |
| --- | --- |
| Scientific correctness | Preserve scientific meaning, formulation, permissions and timing ([scientific architecture](science-arch.md)). |
| Interoperability | Compose capabilities through compatible meanings and declared [correspondence](../contracts/core/correspondence.md), not merely matching tensor shapes or file formats. |
| Independence | Consume retained information without running its original producer, and verify capabilities independently of unrelated components ([scientific independence and interoperability](science-arch.md#scientific-independence-and-interoperability)). |
| Traceability | Recover effective settings, scientific identities, conditions, outputs and provenance ([experimental record](../contracts/experiment-record.md)). |
| Reproducibility | Reconstruct applicable run conditions and assess results at the declared [reproducibility level](../contracts/experiment-record.md), without presuming bitwise equality. |
| Justified simplicity | Prefer established capabilities and add abstraction only for a scientific or engineering need ([architectural strategy](software-arch.md#architectural-strategy)). |

**Scientific normalization** is maximum justified scientific reuse with minimum necessary abstraction. A computation can be worth isolating even with one consumer if it is independently meaningful. Multiple consumers or similar names, shapes or interfaces do not establish that their computations are equivalent. [Scientific architecture](science-arch.md) and [software architecture](software-arch.md) own allocation and reuse decisions.

## Ecosystem operation

**Substrates provide scientifically interpretable information; tasks define computational problems using that information; experiments compose and evaluate compatible scientific capabilities.** [Scientific architecture](science-arch.md#scientific-roles-and-responsibility-boundaries) defines the seven roles: substrate, task, task–model binding, scientific model, computational mechanism, learning procedure and experiment. These roles describe responsibilities, not packages or distinct executables.

![Researchers and external resources lead into EHP; artifacts and results lead to reviewers and future investigations.](../../assets/ehp-ecosystem-context.svg)

*Scientific resources and stakeholder activities support EHP, whose retained artifacts and investigation results enable review and future investigations.*

The diagram shows conceptual exchanges, not software dependencies or an execution order.

<a id="stakeholders-and-representative-research-scenarios"></a>

| Stakeholder | What the ecosystem enables |
| --- | --- |
| Researcher / experiment author | Compose controlled investigations and interpret evidence under declared conditions. |
| Component developer | Develop and verify independently meaningful capabilities against their contracts. |
| Artifact / dataset provider | Supply scientifically interpretable information with declared identity, provenance and interpretation context. |
| Reviewer / reproducer | Recover the methods, conditions, outputs and limitations behind a claim. |
| External source project | Provide independently owned resources whose adoption and adaptation are documented by EHP. |

In [initial dataset-first execution](software-arch.md#dataset-based-execution-and-evaluation), datasets organize concrete instances of scientific contracts, such as previously generated or acquired experience, problems and applicable references. Consumers interpret these independently of the original producer. This separates acquisition or generation from execution; it does not prescribe one pipeline or rule out interactive execution where separately specified.

A [binding](../execution/task-model/foundations.md) projects only the information authorized by the task for the relevant phase, preserves its correspondence and interprets outputs without repairing predictions. The model performs its specified computation. The task owns the problem and evaluation; a compatible [learning procedure](../learning/procedure.md) uses authorized supervision or feedback to make the specified updates. Information available to preparation, learning or evaluation is not necessarily available to prediction. The experiment retains the conditions and results for scientific interpretation and reuse.

<a id="scope-boundaries"></a>

## Scientific programme and scope boundaries

The model programme covers faithful reproduction of established computational principles, independent investigation of mechanisms, and explicit extensions or compatible integrations for more complex problems. The questions below summarize the [identified investigations](../experiments/composition.md#identified-investigations); they are neither a required execution sequence nor claims that the hypotheses hold.

| Investigation | Research question |
| --- | --- |
| [Associative memory](../experiments/associative-memory.md) | Can learned structural representations support associative sensory prediction and generalization? |
| [Attention memory](../experiments/attention-memory.md) | Can attention-based experiential memory support relational generalization and efficient retrieval? |
| [Hierarchical reasoning](../experiments/hierarchical-reasoning.md) | Can hierarchical recurrent computation support iterative solution refinement? |
| [Adaptive computation](../experiments/adaptive-computation.md) | Can learned internal computation control improve the allocation of reasoning effort relative to solution quality? |
| [Semantic routing](../experiments/semantic-routing.md) | Can learned semantic relationships be composed with spatial information for constrained routing? |
| [Prospective reasoning](../experiments/prospective-reasoning.md) | Can retained environmental knowledge support the construction of novel optimal routes without additional exploration? |

### Initial scientific scope

The initial scope includes:

- **Substrates:** [DagFlow](../substrates/dagflow.md) (structured and conditional uniform), [Dungeon](../substrates/dungeon.md), [ObsField](../substrates/obsfield.md) and [FlatWorld](../substrates/flatworld.md) (grid4/grid6).
- **Tasks:** [Arena](../tasks/arena.md), bounded [RouteBind](../tasks/routebind.md), bounded [Prospect](../tasks/prospect.md) and [MazeHard](../tasks/mazehard.md).
- **Model responsibilities:** paper/TF1 [TEM](../models/tem/formulation.md) for structural and associative representation; the EHP [TEM-t](../models/tem-t/formulation.md) operational member for positional and attention memory; released-code [HRM-ACT](../models/hrm-act/formulation.md) for reference hierarchical reasoning and adaptive computation; [HRM-RL](../models/hrm-rl/formulation.md) as the selected direction for reinforcement learning of computation control; and [RCMM](../models/rcmm/formulation.md) for memory-grounded prospective reasoning with conditional controller integration.
- **Investigations and contracts:** all six investigation objectives, including bounded semantic routing and prospective reasoning, and all required resource, experience, binding, computation, memory, learning, configuration and experimental-record contract families.

Dataset-first execution, independent consumption, [TOML ownership](config.md), the common [PyTorch neural foundation](tech.md) and traceability remain mandatory. Bounded regimes are required capabilities within their applicability conditions; they do not narrow broader contracts. Inclusion in scope does not establish implementation readiness, source-use authorization, model fidelity or empirical success. In particular, RouteBind remains model-independent; its proposed HRM-RL composition is open.

### Scientific progression constraints

HRM-RL's investigation direction is selected, but the operational scientific contracts for its controller remain open. Those contracts and [successful controller qualification](../experiments/adaptive-computation.md#controller-qualification) are prerequisites for empirical integration of the reusable controller into RCMM. Independent RCMM memory and reasoning work can proceed beforehand. This gate neither requires a dependency on the complete HRM-RL implementation nor implies reuse of trained HRM-RL parameters or success in RCMM.

**Initial RCMM scope.** RCMM iteratively constructs, evaluates and revises hypothetical routes using retained environmental knowledge. CONTINUE executes another internal reasoning segment; it neither commits an environmental movement nor requires extending a candidate. Reasoning effort is assessed separately from route length. Environmental execution of the submitted route is outside initial RCMM scope. The [pre-controller prefix/STOP contract (S7-04)](../models/rcmm/prefix-stop.md#execution-contract) is retained for comparison, not as the integrated controller contract.

### Exclusions and ownership

**Extended scope.** Arbitrary prospective starts, historical positional restoration, variable external goals, hidden-obstacle acquisition, uncertain action frames, novel semantic composition in Prospect, whole-core cognitive reinforcement learning, FPC integration, consolidation and complete EC–HPC–PFC–BG integration remain outside the initial scope. The [complete integration](../models/rcmm/extended-integration.md) remains a candidate, not a demonstrated consequence of its source models. TEM-based RCMM alternatives remain additional investigations. Existing bounded memory-intervention and task sufficiency conditions are unchanged. Extended capabilities require separate functional definitions before dependent development.


Scope includes scientific roles and boundaries; shared information and interoperability; research substrates and tasks; models and learning; task–model integration; experiments; engineering verification; and architectural decisions and uncertainties. Detailed allocations are owned by the [scientific architecture](science-arch.md), the [software architecture](software-arch.md), the [information contracts](../contracts/core/artifacts.md), the [tasks](../tasks/contract.md), the [models](../models/contract.md), the [learning procedures](../learning/procedure.md), and the [experiments](../experiments/composition.md).

EHP is **not** a universal scientific object model, a mandatory inheritance framework, or a single prescribed execution pipeline. Contract-first development does not prescribe wrappers, managers, or serialization protocols. EHP does not claim validation of any neuroscience theory. An external library, generator, or dataset does not become part of EHP's normative scientific contract merely because an implementation uses it.

[Specification governance](governance.md) defines authority, maturity and progressive refinement; [engineering verification](verification.md) distinguishes specification completeness, logical-design readiness, architectural feasibility, model realizability, implementation readiness and scientific validity. Scientific definitions establish behavior, mathematical meaning, constraints and acceptance conditions. Model owners reconcile reference computations with inspected source behavior and bound unavailable conventions or publication-run provenance. Missing scientific equations or semantics remain functional gaps, not choices left to detailed design. Logical design resolves contracts, interfaces and information models; detailed design resolves concrete algorithms, representations and numerical verification conditions. Experiments assess hypotheses under valid controls. These responsibilities do not add scientific component roles, and functional acceptance establishes neither implementation conformance nor hypothesis validation.

## Feasibility and representative investigations

### Ecosystem feasibility concerns

The following paths connect research objectives to consequential failures. They are priorities for assessment, not a prescribed research sequence or a measured ranking of failure frequencies.

| Path                       | Objective at risk / consequence                                                             | Main uncertainty and dependency                                                                                                                                                                                                                          | Late discovery cost / priority                                         |
| -------------------------- | ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| Independent artifact reuse | Undeclared producer knowledge defeats independent scientific composition.                   | Shared interpretation, identities, references, and correspondence ([scientific identity](../contracts/core/identity.md), [correspondence](../contracts/core/correspondence.md), [conformance](../contracts/core/conformance.md)).                        | Broad rework of producers, consumers, and retained data.               |
| Arena–TEM and Arena–TEM-t  | Incorrect temporal adaptation changes the prediction problem or model.                      | Task timing, reset semantics, reference computation ([Arena](../tasks/arena.md), [TEM](../models/tem/formulation.md), [TEM-t](../models/tem-t/formulation.md), [binding foundations](../execution/task-model/foundations.md)).                           | Invalid training runs and misleading model comparisons.                |
| MazeHard–HRM               | A functioning solver is reported as a benchmark reproduction without comparable conditions. | Source revision and terms, encoding, partitions, evaluator and HRM fidelity ([MazeHard](../tasks/mazehard.md), [HRM-ACT](../models/hrm-act/formulation.md), [reproduction](../experiments/evaluation/reproduction-comparability.md)).                    | Dataset conversion, model and evaluation rework.                       |
| RouteBind                  | Missing evidence of hidden semantics is mistaken for failure to reason.                     | Corpus evidence sufficiency and spatial generalization under the fixed directed acyclic graph ([RouteBind](../tasks/routebind.md), [routing formulations](../tasks/routing.md), [generalization](../experiments/evaluation/generalization-exposure.md)). | Uninterpretable learning results and corpus regeneration.              |
| Prospect                   | Privileged input or changing retained knowledge invalidates a prospective-reasoning claim.  | Acquisition sufficiency, knowledge/working-state separation, binding restrictions ([Prospect](../tasks/prospect.md), [retained state](../models/rcmm/retained-state.md), [binding foundations](../execution/task-model/foundations.md)).                 | Redesign of acquisition, memory integration and expensive experiments. |

Assess these paths before interpreting dependent, expensive experiments: a late failure can invalidate a scientific conclusion or require broad rework. A specified composition or review scenario is not demonstrated feasibility. [Engineering verification](verification.md) owns the recorded evidence and its limitations.

### Illustrative end-to-end investigation

In this informative [Arena](../tasks/arena.md) example, the task uses a retained topology and an observation field with established correspondence. A transition is $S_{t+1}=T(S_t,A_t)$ and an observation is $O_t=o(S_t)$, where $S_t$ is position, $A_t$ is an admissible action, $T$ is the topology's transition function and $o$ assigns categorical observations. Two right moves along three positions yield the experience $(O_0,A_0,O_1,A_1,O_2)=(X,\mathrm{Right},Z,\mathrm{Right},Y)$. Neither these resources nor this movement sequence are prescribed for Arena.

![Topology and observation field feed Arena, permitted information goes through a binding to a model; decoded outputs and separate reference context reach the evaluator, whose results are recorded.](../../assets/ehp-arena-investigation.svg)

*An illustrative Arena investigation separates task preparation, model-facing inputs, authorized learning and task evaluation; recorded outcomes support review.*

Arena establishes applicability and constructs a permitted episode. An [Arena–TEM](../execution/task-model/profiles/attractor-memory.md) or [Arena–TEM-t](../execution/task-model/profiles/paired-bank.md) binding aligns events with the model's native inputs and outputs. At a next-observation prediction boundary, permitted history through time $t$ and action $A_t$ support prediction of $O_{t+1}$; the target is not visible to that prediction. The selected learning procedure may use the target after prediction if authorized, and the task evaluator uses separately held reference information to assess the submitted output. The experiment records resource identities, model, binding and procedure selections, effective settings, outputs and results.

A correct prediction does not demonstrate independent composition if the consumer relies on undocumented knowledge of the producer. Missing interpretation context, failed applicability or undefined prediction timing blocks the corresponding claim before costly training. The example requires neither source regeneration nor separate executables for the activities shown. The figures are informative; their editable source is the [figure generator](../../assets/generate_ehp_figures.py).

Other informative scenarios include comparing models under the same task semantics and assessing prospective routes from retained environmental knowledge under bounded Prospect conditions.

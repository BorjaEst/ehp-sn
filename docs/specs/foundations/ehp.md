# EHP

**Specification ID:** `foundations.ehp`  
**Depth:** D2 logical and scientific definition.

EHP is a scientific research framework and ecosystem for investigating relational memory, cognitive maps, spatial navigation, semantic–spatial relationships, hierarchical reasoning, prospective reasoning, and computational-neuroscience learning models.

## Purpose and scope

EHP pursues three complementary contributions:

- **Framework development:** establish generic scientific abstractions, shared contracts, computational mechanisms, and infrastructure for independent scientific development and interoperability.
- **Scientific model and component development:** implement concrete scientific capabilities that exercise and evaluate the framework and support reproduction, comparison, extension, and development of scientific models.
- **Scientific investigation:** conduct reproducible investigations, evaluate hypotheses, compare approaches, and potentially generate new scientific knowledge.

**Requirement — Independent contribution success:** Success shall be assessed independently for framework usefulness (independent contracts, interoperability, reusable computation), implementation fidelity (correct realization of specified formulations), and scientific knowledge (methodologically sound positive, negative, or inconclusive findings). Success in one dimension shall not establish another; scientific usefulness does not require confirming a hypothesis. Evaluation follows [scientific evaluation](../experiments/evaluation/methodology.md).

**Stable clauses:** `Independent contribution success.a` — separate contribution assessments. `Independent contribution success.b` — no inference of one success from another.

Framework usefulness requires independent scientific composition through declared contracts, not undocumented producer knowledge ([interoperability](science-arch.md#scientific-independence-and-interoperability)). Scientific implementations challenge the foundations; experiments evaluate usefulness and scientific behavior.

The model programme covers faithful reproduction of established computational principles, independent mechanism investigation, and explicit extensions or compatible integrations for progressively more complex problems. [Arena](../tasks/arena.md) and [MazeHard](../tasks/mazehard.md) exercise initial reference models; [RouteBind](../tasks/routebind.md) and [Prospect](../tasks/prospect.md) motivate additional reasoning and memory integration. These directions impose no universal experiment sequence; the HRM-RL controller qualification gate specifically precedes its RCMM integration ([adaptive computation](../experiments/adaptive-computation.md)). The EC–HPC–PFC–BG integration remains a candidate ([extended cognitive integration](../models/rcmm/extended-integration.md)), not a demonstrated consequence of its source models.

## Scientific objectives and quality goals

EHP seeks to enable researchers to:

- develop independently meaningful scientific contracts and generic capabilities that support compatible implementations beyond the initial research components;
- obtain, produce, preserve, and reuse scientifically interpretable information;
- construct research problems with explicit applicability, information-access, output, and evaluation rules;
- integrate suitable computational models and learning procedures without exposing unauthorized information or binding consumers to specific producers;
- compare investigations under recorded and scientifically meaningful conditions;
- test reusable capabilities independently of the experiments that use them; and
- progress towards more sophisticated scientific problems by consistently expressing, implementing, verifying, and reusing scientifically equivalent or compatible capabilities while preserving distinct mechanisms.

The governing quality goals are **scientific correctness** (fidelity to specified definitions and protocols), **interoperability**, **independence**, **traceability**, **reproducibility**, and **justified simplicity**. Scientific normalization is an explicit logical-design quality objective: maximum justified scientific reuse with minimum necessary abstraction. [Engineering verification](verification.md) defines the design-coverage populations and acceptance results; it reports neither empirical performance thresholds nor executed implementation-conformance claims.

### Stakeholders and representative research scenarios

| Actor                          | Role                                                       |
| ------------------------------ | ---------------------------------------------------------- |
| Researcher / experiment author | Designs investigations and interprets evidence             |
| Component developer            | Implements scientific capabilities within their boundaries |
| Artifact / dataset provider    | Supplies information and interpretation context            |
| Reviewer / reproducer          | Examines assumptions, inputs, and reproducibility          |
| External source project        | Provides independently owned code or data                  |

The following scenarios are informative, not approved protocols: spatial-experience replay with a memory model; common-task model comparison; prospective navigation composed from compatible scientific information.

## Scope boundaries

Scope includes scientific roles and boundaries; shared information and interoperability; research substrates and tasks; models and learning; task–model integration; experiments; engineering verification; and architectural decisions and uncertainties. Detailed allocations are owned by the [scientific architecture](science-arch.md), the [software architecture](software-arch.md), the [information contracts](../contracts/core/artifacts.md), the [tasks](../tasks/contract.md), the [models](../models/contract.md), the [learning procedures](../learning/procedure.md), and the [experiments](../experiments/composition.md).

EHP is **not** a universal scientific object model, a mandatory inheritance framework, or a single prescribed execution pipeline. Contract-first development does not prescribe wrappers, managers, or serialization protocols. EHP does not claim validation of any neuroscience theory. An external library, generator, or dataset does not become part of EHP's normative scientific contract merely because an implementation uses it.

The functional definition establishes required scientific and functional behavior, mathematical principles, constraints and evaluation. The logical definition preserves those responsibilities and software boundaries and defines their decomposition, contracts/interfaces and information models; concrete algorithms, schemas and implementation mechanisms belong to detailed design. Missing scientific meaning is a functional gap, even when its later representation is deferred. Functional completeness, logical-design readiness, architectural feasibility, model realizability, scientific validity and implementation readiness are assessed separately ([engineering verification](verification.md)).

| Refinement responsibility   | Required outcome                                                                                                                                                                                                                                                                                                 |
| --------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Scientific definition       | Establish required behavior, mathematical meaning and scientific acceptance conditions.                                                                                                                                                                                                                          |
| Scientific research         | Define reference computations and reconcile inspected source behavior ([models](../models/contract.md)); bound unavailable source conventions and publication-run provenance explicitly. Missing scientific equations remain functional-definition work, while numerical conformance remains later verification. |
| Logical and detailed design | Resolve logical contracts, information models and interfaces at the logical depth, then algorithms, concrete representations and numerical verification conditions at the detailed depth.                                                                                                                        |
| Experimental investigation  | Determine whether implemented models demonstrate the hypothesized capabilities under valid controls.                                                                                                                                                                                                             |

These refinement and investigation responsibilities add no scientific component roles. Functional acceptance establishes neither implementation nor hypothesis validation.

**Initial acceptance boundary.** The selected scope includes [DagFlow](../substrates/dagflow.md) (structured and conditional uniform), [Dungeon](../substrates/dungeon.md), [ObsField](../substrates/obsfield.md) and [FlatWorld](../substrates/flatworld.md) (grid4/grid6); [Arena](../tasks/arena.md), bounded [RouteBind](../tasks/routebind.md), bounded [Prospect](../tasks/prospect.md) and [MazeHard](../tasks/mazehard.md); paper/TF1 TEM, the EHP TEM-t operational member, released-code HRM and RCMM (with its selected initial formulation defined in [scientific formulation](../models/rcmm/formulation.md)); the six investigation objectives in [identified investigations](../experiments/composition.md#identified-investigations), including bounded `semantic-routing` and `prospective-reasoning`; and every required resource, experience, binding, computation, memory, learning, configuration and experimental-record contract family. Dataset-first execution, independent consumption, TOML ownership, the common PyTorch neural foundation and traceability remain mandatory. Bounded regimes are required capabilities within their applicability conditions and do not constrain broader contracts by implication.

**Revised model-configuration sequence:** MCFG-01 TEM (structural/associative representation); MCFG-02 TEM-t (positional/attention memory); MCFG-03 HRM-ACT (reference hierarchical reasoning and adaptive computation); MCFG-04 HRM-RL (alternative reinforcement learning of computation control); MCFG-05 RCMM (memory-grounded prospective reasoning with gated cognitive-control integration). These are scientific responsibilities, not a required software or model dependency chain. Only qualification of the reusable controller is an explicit progression gate for its RCMM integration; MCFG-04's open scientific choices must be resolved first.

**Corrected initial RCMM boundary:** Iterative memory-grounded construction, evaluation and revision of hypothetical candidate routes are within initial scope. CONTINUE executes another internal reasoning segment; it neither commits an environmental movement nor requires extending a route. Environmental execution of the submitted route is outside initial RCMM scope. Reasoning effort is accounted independently of route length.

**Extended-scope boundary:** Arbitrary prospective starts, historical positional restoration, variable external goals, hidden-obstacle acquisition, uncertain action frames, novel semantic composition in Prospect, whole-core cognitive reinforcement learning, FPC integration, consolidation and complete EC–HPC–PFC–BG integration remain outside the initial baseline. The bounded HRM-RL computation-control investigation and scientifically gated RCMM controller integration are included as author-directed scope revisions ([adaptive computation](../experiments/adaptive-computation.md)); their missing scientific contracts remain open, not detailed-design implementation choices. TEM-based RCMM alternatives remain additional investigations. Existing bounded memory-intervention and task sufficiency conditions are unchanged.

Extended capabilities require separate functional definitions before dependent development. Bounded initial regimes do not narrow the broader required contracts.

### Ecosystem feasibility concerns

The following paths connect required scientific behavior to feasibility concerns. They cover the programme's objectives and expensive-to-discover failures, rather than mandate a research sequence. References identify authoritative requirements; functional and feasibility checks belong to [engineering verification](verification.md).

| Path                       | Objective at risk / consequence                                                             | Main uncertainty and dependency                                                                                                                                                                                                                          | Late discovery cost / priority                                         |
| -------------------------- | ------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| Independent artifact reuse | Undeclared producer knowledge defeats independent scientific composition.                   | Shared interpretation, identities, references, and correspondence ([scientific identity](../contracts/core/identity.md), [correspondence](../contracts/core/correspondence.md), [conformance](../contracts/core/conformance.md)).                        | Broad rework of producers, consumers, and retained data.               |
| Arena–TEM and Arena–TEM-t  | Incorrect temporal adaptation changes the prediction problem or model.                      | Task timing, reset semantics, reference computation ([Arena](../tasks/arena.md), [TEM](../models/tem/formulation.md), [TEM-t](../models/tem-t/formulation.md), [binding foundations](../execution/task-model/foundations.md)).                           | Invalid training runs and misleading model comparisons.                |
| MazeHard–HRM               | A functioning solver is reported as a benchmark reproduction without comparable conditions. | Source revision and terms, encoding, partitions, evaluator and HRM fidelity ([MazeHard](../tasks/mazehard.md), [HRM-ACT](../models/hrm-act/formulation.md), [reproduction](../experiments/evaluation/reproduction-comparability.md)).                    | Dataset conversion, model and evaluation rework.                       |
| RouteBind                  | Missing evidence of hidden semantics is mistaken for failure to reason.                     | Corpus evidence sufficiency and spatial generalization under the fixed directed acyclic graph ([RouteBind](../tasks/routebind.md), [routing formulations](../tasks/routing.md), [generalization](../experiments/evaluation/generalization-exposure.md)). | Uninterpretable learning results and corpus regeneration.              |
| Prospect                   | Privileged input or changing retained knowledge invalidates a prospective-reasoning claim.  | Acquisition sufficiency, knowledge/working-state separation, binding restrictions ([Prospect](../tasks/prospect.md), [retained state](../models/rcmm/retained-state.md), [binding foundations](../execution/task-model/foundations.md)).                 | Redesign of acquisition, memory integration and expensive experiments. |

These paths warrant assessment before interpreting dependent expensive experiments because late failures can invalidate scientific conclusions or require broad rework; this is qualitative engineering judgment, not measured failure frequency. No essential path has yet been demonstrated in EHP.

### Illustrative end-to-end investigation

Informative [Arena](../tasks/arena.md) composition: select retained topology and observation field → establish correspondence → assess Arena applicability → construct permitted episodes → select TEM/TEM-t binding and compatible learning protocol → evaluate predictions. The experiment records inputs and conditions; the task evaluates using privileged reference information. This requires neither separate executables per activity nor source regeneration. Missing interpretation context, failed applicability or undefined prediction timing blocks the corresponding claim before costly training ([software architecture](software-arch.md#runtime-execution), [engineering verification](verification.md)).

How normative content, decision maturity and evidence are interpreted across this specification is defined by [specification governance](governance.md).

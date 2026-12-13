# Engineering verification

**Specification ID:** `foundations.verification`  
**Depth:** D2 verification obligations.

This document owns verification execution and traceability. The scientific and software documents own the rules. The maps and cases below are verification intentions and discriminating criteria; they report no implementation, numerical-conformance or scientific-validation evidence.

## Scientific verification strategy

**REQ-0006 — Independent verification:** Shared contracts, producing substrates, consuming tasks, task–model bindings, model computation, reusable mechanisms, learning execution and integrated experiments shall be verifiable within their applicable responsibility boundaries, without requiring an unrelated component's implementation merely to test their own rules.

Independently inspect each applicable responsibility's own rules — for example a substrate's acyclicity, single-terminal and reachability invariants, a task's validity conditions and a model's scoped reference computation — not only integrated success. Mechanism reuse and scientific claims require scoped mathematical, reference and methodological inspection in addition to any integrated check. Passing one scenario cannot substitute for another obligation.

Assess each applicable clause as demonstrated, violated or undetermined against its own evidence, and record non-applicability with justification. A mixed result is partial conformance, not a parent pass, and an unknown clause cannot be treated as demonstrated because other clauses pass. Overall scientific validity and implementation conformance are separate from this documentation-level map.

## Requirement traceability

The labelled requirement population comprises the nine baseline `REQ` statements and the local requirements at their owners. Titles and owning locations are retained. Each row inherits the exact applicability, permissions and restrictions of its parent.

| Requirement                               | Governing basis                                | Intended verification focus                                 |
| ----------------------------------------- | ---------------------------------------------- | ----------------------------------------------------------- |
| REQ-0001 (scientific roles)               | Purpose constraint on task-owned applicability | Task-owned applicability                                    |
| REQ-0002 (information regimes)            | Constraint on information access               | Access rules across all model-facing pathways               |
| REQ-0003 (package independence)           | Constraint on permitted dependencies           | Dependency direction and standalone packages                |
| REQ-0004 (independent consumption)        | Constraint on producer independence            | Independent consumption without the producer                |
| REQ-0005 (scientific traceability)        | Constraint on traceability                     | Traceable inputs, settings, outputs and references          |
| REQ-0006 (independent verification)       | Intended outcome                               | Independent verifiability without unrelated implementations |
| REQ-0007 (partition integrity)            | Information and task constraints               | Partition membership and grouping preserved                 |
| REQ-0008 (learning protocol)              | Information constraint and phase separation    | Phase access, updates, completion and interruption          |
| REQ-0009 (scientific partition selection) | Scientific approach                            | Partition and novelty justification                         |

Subordinate clause references partition their parents without adding obligations: `REQ-0007.a/b` distinguish membership and grouping from preserved separation; `REQ-0008.a–d` distinguish phase information, permitted updates, completion or interruption and adherence to the declared protocol; `REQ-0009.a/b` distinguish justified selection from task-imposed constraints; `REQ-0005.a–d` distinguish inputs, settings and randomness, revisions and evaluation, and outputs. Clause references at local requirements behave the same way, for example `CTRL.a–f`, `Scientific reproduction targets.a–c` and `Prospect controlled knowledge use.a–d`. Each is assessed separately under its parent.

Representative local requirements and their verification focus:

| Requirement or subject (owner)                                                                                 | Intended verification focus                                                                                                                       |
| -------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------- |
| Independent contribution success ([EHP](ehp.md))                                                               | Separate framework usefulness, implementation fidelity and scientific knowledge; finding validity follows evaluation methodology.                 |
| Scientific resource guarantees ([contracts](../contracts/core/correspondence.md))                              | Domain, vocabulary, topology, field, semantic and correspondence guarantees assessed without private producer conventions.                        |
| Programme contract refinement (this document)                                                                  | Scientific meanings, guarantees, applicability and criteria, then logical and detailed refinements, for every required family.                    |
| Common-contract scope (this document)                                                                          | Guarantees determined by the contract's clauses, independently of maturity; substrate-specific invariants are not imposed universally.            |
| Task formulation and joint validity ([tasks](../tasks/contract.md))                                            | Joint route validity; distinct goals, waypoints and supervision; configuration versus distinguished formulation.                                  |
| Prospect information regime ([Prospect](../tasks/prospect.md))                                                 | Environment–memory association, phase separation, retained knowledge, permitted reasoning and access restrictions.                                |
| Model scientific semantics and reference basis ([models](../models/contract.md))                               | Defining computation and learning rules; justified references, disclosed discrepancies and bounded fidelity claims.                               |
| Mechanism contract pattern ([mechanisms](../mechanisms/contract.md))                                           | Independent responsibility, formulation, configuration, state, differentiation, applicability and guarantees.                                     |
| Scientific finding validity and Prospect attribution ([methodology](../experiments/evaluation/methodology.md)) | Defects and inadequate controls excluded as negative findings; query relationships, alternative pathways and memory or consolidation attribution. |
| Execution and scientific outcomes ([experimental record](../contracts/experiment-record.md))                   | Four outcome dimensions; errors, interruptions, budgets and unauthorized access distinguished.                                                    |

The complete labelled-owner inventory is retained at each owner; the maps here record basis and intended checks rather than duplicate normative wording.

## Scientific definition regression

A change to an authoritative scientific definition requires an identified definition, a compatibility assessment of affected claims and preservation of retained meaning for unaffected information. Reassessment propagates through dependent contracts and learning profiles rather than being absorbed silently into a revision. Document-level inspection of a changed definition is distinct from executable regression and from empirical evidence.

Model-owner discriminating checks:

| Definition               | Discriminating analysis or future conformance check                                                                                                                                                                                                 |
| ------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TEM                      | Gaussian product normalization; transpose-consistent write and retrieval; hierarchy masks and stopping; three prediction paths; half-squared losses; through-memory gradients; detached and reset carry.                                            |
| TEM-t                    | Zero- and one-memory bootstrap; causal prediction and correction ordering; admission and ties; paired keys and values; logarithmic memory-count scaling; EHP conventions distinguished from unavailable author defaults.                            |
| HRM-ACT                  | Final-pair gradient graph; nonzero persistent initialization; carried low state; Stablemax normalization; half-weighted control targets; detached lookahead; 16-segment evaluation.                                                                 |
| HRM-RL                   | Selected observation, action, reward, horizon, credit and update contracts once defined; no oracle input or test feedback; no unqualified policy transfer; quality and computation assessed separately.                                             |
| RCMM                     | Acquired snapshots unchanged; no forgetting, admission or query feedback; initialization from the endpoint observation; learned completion without task masks or oracle completion; complete candidacy rather than append-only prefix restrictions. |
| Bounded evidence regimes | Remaining semantic hypotheses enumerated; missing-edge and prior counterexamples tested; coverage, untraversed implied edges, aliased observations and movement-answer correspondence checked.                                                      |
| Substrate invariants     | Structured graph bounds, terminal invariants and declared stochastic-law scope; disconnected regions preserved under the selected profile; boundary and neighbour meanings inspected.                                                               |

## Development and execution environments

EHP shall support independent development of reusable packages and reproduction of applicable experiments under documented computational conditions. Development tooling and supported execution infrastructure follow the technology selection. Exact environments, dependency versions and groups, hardware strategies and concrete process realization remain detailed-design work.

The assessment calls for a clean installed-package consumption probe outside the repository, with required resources supplied explicitly and the original producer unavailable. That probe has not been executed.

## Installation and minimal execution

Usage guidance is informative unless it invokes an independently defined requirement. Independent package installation and explicit resource provision follow the software constraints: own-scope operation needs no checkout, experiment import or prohibited dependency, and scientific dependencies resolve through allowed contracts rather than experiment internals.

## Software quality and CI

Engineering checks support deterministic review of applicable software constraints, interoperable data handling and regression prevention. Property-based tests address applicable scientific invariants and boundary cases. Static checks and code coverage alone establish neither numerical fidelity nor scientific validity. Exact continuous-integration realization, tool versions and quality thresholds remain detailed-design work.

## Acceptance and readiness

### D2 assessment and readiness

Acceptance scenarios apply the owning requirements to architectural evaluation; they are not executed tests and do not select detailed task protocols or numerical performance targets. Each scenario records a source and stimulus, environment, affected capability, expected response and observable criterion; a pass means the scoped probe's recorded evidence meets that criterion and cannot establish a universal guarantee. All scenarios currently have **not executed** status.

**Contribution dimensions.** Independent scientific composition succeeds when an independently developed producer and consumer interoperate through the applicable contract without knowledge of each other's implementation, and fails when components require producer-specific assumptions, undocumented conversions or implementation dependencies outside the contract; one successful pairing does not establish a general guarantee. Fidelity succeeds when defining reference computation is preserved and fails when consequential changes are presented as faithful implementation. Scientific investigation succeeds when its finding is methodologically supported, including negative or inconclusive findings, and fails when defects or invalid controls are interpreted as scientific evidence.

**Scenario population.** The scenarios exercise: independent interpretation and contract evolution with equal local identifiers in unrelated domains and missing references; canonical task time and model fidelity with shifted targets, premature next-observation exposure and carried-over state; benchmark correspondence with alternate optima, blocked shortcuts and mismatched record meaning; joint validity and hidden semantic learning with two valid branches, a forbidden shortcut and equally optimal reference ties; Prospect prediction, retention and access with privileged start identifiers, environment steps, oracle rewards and knowledge writes; package independence with repository-relative configuration and prohibited imports; generalization, partitions and intervention claims with lineage overlap and exposed optima; reproducibility and outcome integrity with interruption, missing phase or state references and zero-denominator populations; route quality, multiplicity and learning with tied optima, detours, invalid shortcuts and zero-length success; memory operations and dissociation with equal-shape incompatible memory; and contract realization with reordered dictionaries, unsupported representations and duplicated loader samples.

Where underlying task or reference semantics remain undefined, the probe is **blocked pending functional definition**, not passed by its wording. One negative case can expose a design failure; passing a finite set supports only its stated coverage.

**Rescored readiness.** The last recorded document-level reassessment of the initial scope produced 84/100 under the nine logical-design criteria. That score is an engineering judgment of logical specification adequacy, not a conformance probability, empirical validity or certification, and it has not been recalculated for the corrected RCMM formulation and the revised computation-control direction. A favourable average cannot override an unmet essential contract or acceptance gate.

| Readiness statement                         | Status          |
| ------------------------------------------- | --------------- |
| Whole-document logical closure              | Not established |
| Whole-scope detailed-design entry readiness | Not established |
| Author acceptance                           | Pending         |
| Executed implementation probes              | None            |
| Numerical or reference conformance          | None            |
| Empirical model results                     | None            |

Remaining closure obligations include owner-level logical interaction and configuration contracts for the endorsed composition direction; the model configuration decisions for TEM, TEM-t and HRM; configuration completeness for models and mechanisms; binding, learning and experiment configuration; RouteBind closure; the corrected RCMM formulation and its integration; controller admission and qualification; and a coordinated reassessment after owner resolutions. Missing selected contract semantics and pending scientific choices block readiness; unresolved research outcomes alone do not. Scoped detailed-design work may use already defined contracts only with explicit dependencies and limitations and must not silently choose missing scientific semantics.

## Compositional assessment

### D2 assessment obligations and scoped owner findings

Compositional cases assess the logical design separately from implementation fidelity and learned competence. All numerical fixtures and implementation probes are specified, not executed.

| Case                                    | Positive criterion                                                                                                                                                  | Negative or boundary criterion                                                                                                                                                                      |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| State effects                           | A same-environment detach has equal forward state and changed gradient history; restoration of knowledge is distinguished from complete learner continuation        | Reject detach-as-erasure, parameter-freeze-as-write-freeze and shape-only exchange; unit retention with zero remembering still permits content-changing clipping                                    |
| Mechanism boundaries                    | Attractor reads with configured masks and schedules compose with separate runtime state; positional recurrence and positional-key attention serve several models    | Reject attractor-to-attention equivalence, propagation-to-recurrence substitution, automatic parameter tying and multi-consumer admission prerequisites                                             |
| Composition time                        | Exactly one causal prediction per Arena transition, each arrival assimilated only after its prediction; one HRM segment traced without invented environmental steps | Reject corrected reconstruction as a next-observation prediction, omitted final targets, padding as experience, low-state reset between cycles and committed lookahead                              |
| RCMM preservation                       | Fixed bank and parameters with transient-only updates preserve endpoint knowledge over every rollout step, with independent reinitialization                        | Reject observation-correction callbacks, imagined conjunctions, decay, unaccounted caches and previous-query feedback; wrong learned termination is not oracle completion                           |
| Mathematical and gradient compatibility | Oriented write and read transposed together; normalized Gaussian product; zero- and one-memory cases; declared GRU equation                                         | Reject reoriented write without matching read, unnormalized fusion, fixed attention scale replacing the logarithmic factor, moved GRU reset and full backpropagation replacing final-pair gradients |
| Learning composition                    | Each controller and model parameter maps to its objective and scope once the controller contract is selected                                                        | Reject oracle or test feedback, unselected controller algorithms, unauthorized core or readout updates and confusion of reference ACT targets with the alternative controller                       |
| Training versus evaluation              | Acquisition, supervised reasoning rollout and fixed-parameter evaluation traced separately; bank and endpoint unchanged during rollout                              | Reject predicted-route admission, reference-prefix training treated as movement, evaluation reward feedback and forced non-differentiability of read-only computation                               |
| Compatibility and attribution           | A memory-interpreting change blocks stale reuse until reacquisition or justified compatibility; frozen-structure updates respect sharing                            | Reject shape-only compatibility, untracked shared-parameter updates, incompatible snapshot restoration and attribution without controls                                                             |
| Package independence                    | A reusable map has no concrete model or task dependency and composes in a dedicated adapter without changing its law                                                | Reject model imports into the shared package or dedicated task behavior embedded in a generic capability                                                                                            |
| Binding reuse and isolation             | Compatible sequence and mapping capabilities traced through distinct model lifecycles; native mask interpretation and task judgment preserved                       | Reject imposing one model's reset on another, exposing a hidden graph or repairing an invalid mask                                                                                                  |
| Effective composition                   | Recover selected connections, effective settings, parameter and exposure conditions and relevant costs                                                              | Reject undeclared defaults, unrecorded composition changes and joint effects assigned to one mechanism without compatible controls                                                                  |

### Configuration architecture assessment

These [configuration architecture](config.md) cases are local inspection and implementation-verification intentions, not executed tests or new scientific requirements. Pending decisions cannot be passed or failed as adopted policy.

| ID | Case | Expected outcome | Trace |
| --- | --- | --- | --- |
| CFG-V01 | default 64, preset 128, override 256 | 256, origin override; removal exposes correct previous source. | CFG.b, CFG.d |
| CFG-V02 | two same-rank distinct values; two typed-identical declarations | Conflict blocks resolution; identical declarations accepted with origins. | CFG.d |
| CFG-V03 | duplicate TOML key; malformed table | Parse failure. | CFG.a |
| CFG-V04 | required field missing; optional absent; explicit false or zero | Required missing fails; optional interpreted by owner; actual values distinct from absence. | CFG.c |
| CFG-V05 | unknown key even if shadowed; bad intrinsic value in shadowed layer | Unknown fails; strict-shadowed policy requires approval and then failure. | CFG.c, CFG.d |
| CFG-V06 | replace atomic vector; independently override declared nested field | Entire vector replaced; independent field preserved. | CFG.d |
| CFG-V07 | missing reference; A→B→A; valid chain | Affected resolution blocked for first two; valid dependency order. | CFG.b, CFG.d |
| CFG-V08 | Installed package outside checkout, explicit settings; explicit packaged resource if supported | Works without assuming a particular working directory or a repository checkout. | CFG.d, REQ-0003.c |
| CFG-V09 | grid4 dimensions 1/10; 0, fractional, Boolean or numeric string | Positive integers valid; others rejected. Singleton producer validity separate from Arena applicability. | CFG.c |
| CFG-V10 | Grid6 profile with explicit grid4 width and no axial domain | Reject inactive fields and missing geometry without silently dropping or supplying them. Profile-switch semantics beyond the effective declaration are pending. | CFG.c |
| CFG-V11 | Attempt to change FlatWorld boundaries or the Arena start policy; supply an Arena persistence coefficient or try to override a derived count | Reject the unsupported change; preserve fixed guarantees and derivation. A separate input for asserting a fixed or derived property is not selected. | CFG.c |
| CFG-V12 | same-shaped but mismatched domain/vocabulary or unavailable input at phase | Compatibility fails; no implicit adaptation. | CFG.d |
| CFG-V13 | invalid restored state or changed reference computation under unchanged fidelity claim | Composition rejected. | CFG.d |
| CFG-V14 | two instances select same preset, distinct overrides | Isolation of per-instance values and origins; no shared mutation. | CFG.d, CFG.e |
| CFG-V15 | mutate original preset after run condition recorded | Historical effective settings reconstructed unchanged. | CFG.e, REQ-0005.b |
| CFG-V16 | authorized condition change affecting compatibility | Distinct recorded condition and affected checks repeated. | CFG.d, CFG.e |
| CFG-V17 | effective record missing required evidence; invalid resource; failed execution | Distinguish reporting block, applicability failure and execution failure from scientific prediction. | CFG.d, CFG.e |
| CFG-V18 | selected component/profile inventory against whole owner definition | All required domains/presence/default/constraints/fixed/derived/unsupported semantics covered; unresolved mandatory field stays open. | CFG.c, L2-10 |

### Component configuration completeness (L2-10)

Assess every selected component and profile at its authoritative owner against the [component configuration contract](config.md#component-configuration-contract): substrates, tasks, selected models, MC-01–MC-12 (MC-13 only if separately selected), bindings, learning procedures and experiment controls. Include supported constituent, adapter and connection inventories. Check that meanings, domains, units, presence, defaults or omission, fixed and derived properties, compatibility and rejection conditions are defined or explicitly not applicable. A missing mandatory field remains open.

The following preserves the scope of recorded document inspections in baseline §11.5.3 (specification v2.1), not a new assessment. Concrete schemas, executable conformance, sampling evidence, reference fidelity and whole-scope readiness are not established by these findings.

| Owner population | Scoped findings and outstanding evidence |
| --- | --- |
| [DagFlow](../substrates/dagflow.md), [Dungeon](../substrates/dungeon.md), [ObsField](../substrates/obsfield.md), [FlatWorld](../substrates/flatworld.md) | Initial logical contracts were assessed: DagFlow's two regimes, Dungeon's bounded initial profile, ObsField's vocabulary and assignment regimes, and both FlatWorld families. Producer validity remains distinct from task applicability. |
| [Arena](../tasks/arena.md), [Prospect](../tasks/prospect.md), [MazeHard](../tasks/mazehard.md), [RouteBind](../tasks/routebind.md) | Initial Arena, bounded Prospect and MazeHard fixed-benchmark contracts have scoped logical findings. MazeHard's accepted two-input contract does not authorize dataset use. RouteBind RB-01–RB-08 are integrated; independent closure assessment remains pending. Remaining selected task profiles and resource combinations need owner assessment. |
| [Models](../models/contract.md) and [mechanisms](../mechanisms/contract.md) | Scoped findings retain their boundaries: MC-01/02 bounded contracts, MC-04's selected domains and consolidation profiles, MC-07–09's initial scope, the accepted MC-10 reusable core and the prior MC-05/06/11/12 mechanism findings. These findings do not establish completeness of the mechanism population or composed models. Model configuration decisions, revised HRM-RL/RCMM correspondences and controller qualification remain open at their owners. |
| [Bindings](../execution/task-model/foundations.md), [learning procedures](../learning/procedure.md), [experiment controls](../experiments/composition.md) | Earlier learning review retains only unaffected profiles; superseded LP-04 and reopened LP-05 do not qualify the revised controller. Outstanding model/reference dependencies, binding mappings and investigation controls require owner resolution and assessment. |

## Scientific identity assessment

Identity cases trace the five identity policies to their owners. They are specified assessment obligations, not executed conversion or conformance tests.

| Case                                      | Positive criterion                                                                                                                                                       | Negative or boundary criterion                                                                                                                                                               |
| ----------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Assignment and preservation               | Copying or loading an identified resource, reordering unordered rows or recoding with complete correspondence retains domain, vocabulary and realization references      | Reject regenerated identity on loading, lost scientific attributes, experience reordering treated as harmless table order and silently merged equivalent generation                          |
| Scope-sensitive evolution                 | Changing one field assignment preserves domain and vocabulary and creates a new field with lineage; adding a traversable tile creates a new domain and affected topology | Reject changed membership under an old declaration identity, category-meaning changes called recoding, and inherited substrate validity from a modified predecessor                          |
| Independent resolution and interpretation | Complete declarations without producer code; dataset and retained state associated with exact input, parameter and acquisition conditions                                | Missing or conflicting declarations leave interpretation undetermined; equal positions across unrelated domains establish no alignment, and distinct identifiers establish no generalization |

## Performance and scalability

Scientific validity and correct interoperability take priority over speculative optimization. Representative workloads and evidence-based thresholds are required before adopting performance-driven changes to identities, representations or execution strategy.

Representative measurements should include independently loading retained resources, graph and field sizes and resolution costs, episode and memory growth, reasoning steps and batches, and route-evaluation workloads where used. Measure elapsed time and peak resource use under recorded conditions before setting budgets or choosing a more complex runtime. A resource limit may invalidate a proposed execution scale without invalidating the scientific role allocation. No workload size or capacity has been demonstrated; this remains a feasibility condition for scaled investigations.

## Extension and contribution conventions

New scientific capabilities should preserve responsibility boundaries, document their source evidence and contracts, and justify shared abstractions under the technology foundation policy within the project's non-goals. An extension supplies its own logical profile and verification criteria; extending the ecosystem does not require universal interchangeability or implementation of unselected paradigms.

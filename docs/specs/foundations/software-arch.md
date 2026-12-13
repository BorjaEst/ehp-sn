# Software architecture

**Specification ID:** `foundations.software-arch`

Software allocation realizes the scientific responsibilities of [scientific architecture](science-arch.md) without redefining them. The contract-first strategy follows from the interoperability objective: shared contracts supply meanings and guarantees for producer-independent composition while implementations retain scientific responsibility.

## Architectural strategy

Scientific responsibility defines what a capability means; specification ownership identifies where that meaning is authoritative; software allocation identifies where it is implemented. Specification boundaries do not prescribe Python module boundaries.

![Three boxes distinguish scientific meaning, authoritative specification and implementation location, using a memory update as the example.](../../assets/ehp-architectural-responsibility-dimensions.svg)

_Figure 1. An associative-memory mechanism may be defined by its mechanism specification and implemented in `ehp-sn` without transferring model composition authority._

Shared concepts may derive proactively from intended capabilities, science, standards and research scenarios, then be refined by implementations and experiments; neither a prior implementation nor multiple consumers is a prerequisite. Custom abstractions are justified only under the [foundation policy](tech.md#scope-and-selection-policy). Shared labels such as _recurrence_ or _memory_ do not establish mathematical equivalence; reuse is decided at the [mechanism contract](../mechanisms/contract.md).

## Repository organization

The conceptual Python repository contains `packages/`, `experiments/`, `config/`, `data/`, supporting documentation, notebooks and tests. This top-level organization expresses software ownership, not runtime services. Investigation directories are flat under `experiments/` and use the same scientific identifiers as their specification owners ([experiment composition](../experiments/composition.md)):

```text
experiments/
├── associative-memory/
├── attention-memory/
├── hierarchical-reasoning/
├── adaptive-computation/
├── semantic-routing/
└── prospective-reasoning/
```

These are specified locations, not a claim that the directories or runnable configurations already exist.

## Software ownership

| Boundary       | Primary ownership                                                                                                                                                                                         |
| -------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ehp-sn`       | Generic scientific contracts and conventions; independently reusable mechanisms, adaptation and binding capabilities; justified generic composition, compatibility, data consumption and learning support |
| `ehp-research` | Concrete models, substrates, tasks, scientific compositions and bindings; dedicated mechanisms and adapters, task-specific data preparation and consumption and scientific learning procedures            |
| `config/`      | Reusable settings for scientific capabilities and implementations ([configuration architecture](config.md))                                                                                               |
| `experiments/` | Investigation selection, execution, evaluation coordination and recording                                                                                                                                 |

Both packages may contain reusable capabilities: complete models, tasks, substrates, specific bindings and research procedures belong in `ehp-research` regardless of consumer count; justified generic mechanisms belong in `ehp-sn`. Experiments own investigation composition and orchestration ([experiment composition](../experiments/composition.md)).

Substrates own guarantees about the information they produce, not the validity of task submissions. The [task](../tasks/contract.md#solution-assessment) owns solution validity and evaluation semantics; its binding owns concrete model correspondence. An experiment invokes the applicable evaluator and coordinates [aggregation](../experiments/evaluation/aggregation.md) and recording without redefining how an answer is judged.

Source-specific integrations and task-specific acquisition or construction belong in `ehp-research`; justified generic acquisition and persistence infrastructure may belong in `ehp-sn`. Retained scientific information belongs under `data/`. A concrete substrate may use generic mechanisms and external libraries directly without transferring its scientific generation policy to `ehp-sn`. Neither a wrapper for every library nor a universal resource-management service is required without demonstrated need.

**Requirement — Compositional computational ownership (Selected):** `ehp-sn` shall own common computational conventions, justified generic computational contracts and concrete independently meaningful scientific mechanisms. Decomposition shall follow computational responsibility, mathematical semantics and intended independent applicability, not biological labels or the originating model. A mechanism may itself be composite and may initially have one consumer. `ehp-research` shall own concrete model selection, configuration and composition, information flow, execution order, temporal correspondence, state-lifecycle coordination and model-specific scientific learning behavior, subject to task permissions and the selected formulation. Concrete substrates, tasks, bindings and research procedures retain their existing ownership. Experiments select and coordinate investigations, not redefine model mathematics or task evaluation.

**Extension:** Allocate normalized contracts and independently justified reusable adaptation, binding and compatibility capabilities to `ehp-sn`; concrete correspondences and scientific composition remain in `ehp-research`. Prefer configuration alone when existing capabilities meet the entire contract. Use a dedicated composition when generic or native operations suffice but the correspondence or coordination is specific; use a dedicated implementation when they cannot realize the scientific behavior. A dedicated implementation can become a reuse candidate on evidence of independent meaning and applicability, not merely because it gains a second consumer. These allocations do not change the dependency directions below.

Common definitions do not require corresponding software abstractions. Families organize related purposes without implying interchangeable implementations, mandatory inheritance, a universal lifecycle or a base class. Native PyTorch is used for ordinary linear maps, convolutions, activations and sequential neural composition where sufficient ([technology adoption](tech.md)). EHP-specific generic compatibility and independently meaningful non-native capabilities are allocated to `ehp-sn`, and formulation-specific composition to `ehp-research`. No new tensor framework, neural graph executor, universal registry or adapter hierarchy is justified. The [mechanism contract](../mechanisms/contract.md) owns reuse decisions and logical contracts.

**Stable clauses:** `Compositional computational ownership.a` — conventions, contracts and concrete mechanism ownership. `Compositional computational ownership.b` — model and investigation authority. `Compositional computational ownership.c` — no unjustified universal abstraction or consumer-count prerequisite.

| Illustrative capability                              | Allocation                                                                 |
| ---------------------------------------------------- | -------------------------------------------------------------------------- |
| Ordinary linear projection                           | Native PyTorch, without an EHP wrapper when sufficient                     |
| Independently specified associative-memory update    | `ehp-sn`, if admitted under the mechanism contract                         |
| TEM composition of memory and positional computation | `ehp-research`: model-owned invocation, information flow and state effects |
| Arena–TEM observation and action adaptation          | `ehp-research`: binding-owned scientific correspondence                    |
| Dungeon-specific generator integration               | `ehp-research`: source interpretation and preparation                      |
| Independently meaningful artifact validation         | `ehp-sn`, when justified without a concrete producer or task dependency    |
| Task-specific solution validity                      | Task implementation in `ehp-research`                                      |
| Selection of investigation conditions                | `experiments/`: supported configurations and compatible components         |

For example, a generic update $M' = U_\theta(M,x)$ computes updated memory $M'$ from existing memory $M$, supplied information $x$ and parameters $\theta$. The mechanism owner defines $U_\theta$; the model determines when it is called and coordinates its permitted inputs and state effects. The experiment selects a supported configuration, not a new update law.

Applying the mechanism contract, common implementation requires compatible semantics, including mathematical behavior, domains, state effects, gradient behavior and lifecycle. Matching tensor shapes does not establish equivalence. Admissible parameter changes use configuration; distinct compatible computations are owner-supported alternatives; combining computations uses composition. Keep a dedicated implementation when supported capabilities cannot realize the required behavior.

For native contract support beyond computation, see the [contract-wide realization assessment](../contracts/core/conformance.md#contract-wide-realization-assessment). A native representation or library can supply operations without supplying EHP's scientific interpretation or compatibility guarantees.

## Package dependency policy

### REQ-0003 — Dependency direction and package independence

Reusable packages shall not depend on `experiments/`, and `ehp-sn` shall not depend on `ehp-research`. Independently installed packages shall not assume an EHP repository checkout; resources may be explicitly supplied or distributed with the package.

**Stable clauses:** `REQ-0003.a` — no reusable-package dependency on `experiments/`. `REQ-0003.b` — no `ehp-sn` dependency on `ehp-research`. `REQ-0003.c` — standalone installation and explicit resources.

Experiments may depend on either reusable package; `ehp-research` may depend on `ehp-sn`. These permissions are not mandatory imports. Verification follows [requirement traceability](verification.md#requirement-traceability).

![Experiments point to both reusable packages; ehp-research points to ehp-sn. No reverse arrows are shown.](../../assets/ehp-permitted-package-dependencies.svg)

_Figure 2. Arrows run from a dependent to a permitted dependency. They express permissions, not required imports._

Let $E$, $R$ and $S$ denote experiment code, `ehp-research` and `ehp-sn`, respectively. For actual direct dependencies $D$ crossing these boundaries, the permitted set is $A = \{(E,R),(E,S),(R,S)\}$, so $D \subseteq A$. Imports within a boundary are outside this relation. Indirection does not bypass the policy: neither package may reach experiment code through helpers or plugins, and `ehp-sn` may not reach `ehp-research` through an optional or dynamic import. This relation describes software dependencies, not specification-graph predicates.

### Distribution and independent installation

The recommended realization is a separately buildable and regularly installable Python distribution for each reusable package. A conventional [`src` layout](https://packaging.python.org/en/latest/discussions/src-layout-vs-flat-layout/) can reduce accidental imports from the checkout; it is not prescribed. Distribution names and Python import names need not match. Building or testing both packages together for development does not establish installed-package independence.

Use [native packaging metadata](https://packaging.python.org/en/latest/specifications/pyproject-toml/) for required runtime, optional feature and build dependencies. Distinguish those from development/test tools and dependencies used for isolated external references or source integration. Technology adoption does not require every capability to install every adopted library. A supported optional feature still obeys the dependency policy. Exact dependency groups, versions, build backend and source layout are not selected here.

### Configuration and resource independence

The checkout is a development boundary, not a runtime prerequisite. Pass explicitly selected settings and required resources, or use declared packaged resources; do not require the current working directory, repository root or experiment directory to locate them. Explicit paths, streams or native values are possible contract-specific inputs. For static package-owned resources, [`importlib.resources`](https://docs.python.org/3/library/importlib.resources.html) is an option when appropriate; package resources need not be ordinary filesystem paths.

[Configuration architecture](config.md#configuration-resolution) owns resolution: component defaults give way to the selected preset and then to explicit per-instance overrides. Experiments coordinate resolution and compatibility checks, components interpret and validate supported values, and the [effective settings and their origins](../experiments/reproducibility.md#scientific-traceability) form part of the recorded execution condition. A preset filename alone is not that record. Invalid or unresolved configuration blocks dependent execution; installed packages can receive already resolved settings without accessing the repository's `config/` directory.

## Data lifecycle and resource organization

EHP distinguishes the following information categories without prescribing a universal storage abstraction. Storage category and resource location do not establish scientific identity, compatibility, or permanence. [Scientific artifacts](../contracts/core/artifacts.md) defines artifact concepts and interchange obligations.

| Information category         | Purpose                                   | Example                                 |
| ---------------------------- | ----------------------------------------- | --------------------------------------- |
| External source material     | Preserve originally acquired information  | MazeHard CSV files                      |
| Acquisition cache            | Avoid repeated downloads                  | Hugging Face Hub cache                  |
| Generation cache             | Avoid repeated expensive computation      | Retained dungeon layouts                |
| Intermediate information     | Support subsequent preparation            | Converted tile arrays                   |
| Scientific contract instance | Enable independent scientific consumption | Spatial topology                        |
| Prepared task dataset        | Enable execution and evaluation           | Arena trajectories or MazeHard problems |

Ordinary implementation caches need not implement EHP scientific contracts. Information exposed for independent scientific reuse must preserve the applicable identities, interpretation context and scientific guarantees ([retention and explicit reuse](../contracts/core/artifacts.md#retention-and-explicit-reuse)).

A retained source, a converted scientific realization and a prepared task dataset may have different scientific identities and reuse conditions. Preparation retains or references the interpretation and derivation context relevant to each resulting artifact ([scientific identity](../contracts/core/identity.md), [experimental record](../contracts/experiment-record.md)). Directory names establish neither identity nor provenance, interpretation, conformance, task applicability or permission to retain a source.

### Artifact preparation and independent consumption

![A producer retains an artifact for an installed consumer; both use the shared contract. Missing or incompatible resources require an explicit preparation decision.](../../assets/ehp-independent-artifact-consumption.svg)

_Figure 3. Producer and consumer share scientific interpretation, not producer-private code. Correspondence and task applicability are separate judgments._

A source-specific producer acquires or generates information explicitly, validates its own guarantees, and retains resources with their interpretation context. Under [REQ-0004](../contracts/core/artifacts.md#independent-consumption), a consumer interprets the artifact without invoking or importing its original producer, even when both share a distribution. A producer environment may differ from the consumer runtime. Generic declarations and validators may be shared through `ehp-sn`. Qualification depends on a sufficiently defined contract and a producer-free demonstration ([correspondence](../contracts/core/correspondence.md), [conformance](../contracts/core/conformance.md)).

Preparation may combine external acquisition, external computation and supplied contract instances within one component. Dungeon can invoke dungeonGen; MazeHard can acquire existing problems; another task can consume retained topology and use an external solver to generate supervision. These are complementary operations whose outputs may be retained and reused, not mutually exclusive execution architectures.

Under [retention and explicit reuse](../contracts/core/artifacts.md#retention-and-explicit-reuse), consumption never implicitly acquires or regenerates a resource. After a missing or incompatible input, orchestration may explicitly select preparation subject to applicable terms; the result is assessed before use. For example, two observation tables with the same shape and integer codes may refer to different vocabularies. A successful read does not establish correspondence.

Illustrative behavior, not a common API or mandated sequence of checks:

```text
resolve the explicitly identified resource
if missing: report it and stop without preparation
interpret the resource using its declared context and contract profile
if malformed or unsupported: report the condition and block consumption
assess applicable contract guarantees and identity correspondence
if violated or undetermined: report the result and block dependent use
assess task applicability under task-owned rules
if inapplicable or undetermined: report the result and block the task operation
return the interpreted resource for the assessed use
```

| Condition                            | Architectural response                                              |
| ------------------------------------ | ------------------------------------------------------------------- |
| Missing resource                     | Report the missing input; any preparation is a separate decision    |
| Malformed representation             | Reject interpretation                                               |
| Unsupported contract profile         | Block the unsupported consumption path                              |
| Incompatible scientific identity     | Reject the required correspondence                                  |
| Insufficient compatibility evidence  | Record Undetermined and block dependent use                         |
| Valid but task-inapplicable resource | Reject the dependent task operation                                 |
| Unresolved source authorization      | Block affected acquisition, retention or use under applicable terms |

These are diagnostic meanings, not a common exception hierarchy.

## Runtime execution

EHP initially operates through artifact preparation, independent consumption and dataset-based execution. It does not mandate an artifact service, distributed runtime or experiment workflow engine.

### Dataset-based execution and evaluation

**Selected — Initial dataset-first execution:** Arena, MazeHard, RouteBind and Prospect use previously generated or acquired datasets. Resource acquisition and generation are distinct from the relevant model execution. Dataset-first does not require precomputed predictions or deterministic computation, and it does not rule out learning or the generation of candidate solutions during execution. None of these initial tasks requires an interactive spatial simulator or Gymnasium environment.

| Initial task                                                | Architectural path                                                                                                                        |
| ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| [Arena](../tasks/arena.md)                                  | Replay ordered environmental experience while preserving task timing and episode semantics.                                               |
| [MazeHard](../tasks/mazehard.md)                            | Consume fixed-benchmark problem records and separately authorized reference context.                                                      |
| [RouteBind](../tasks/routebind.md)                          | Consume problem instances under task-owned submission semantics; the model-independent path requires no selected binding.                 |
| [Prospect](../tasks/prospect.md#prospective-query-protocol) | Replay acquisition experience, then execute prospective queries using permitted retained knowledge without new environmental acquisition. |

![The dataset feeds model computation through a binding; interpreted predictions and separate reference truth meet at task evaluation. Dashed paths show conditional feedback and updates.](../../assets/ehp-dataset-first-information-boundaries.svg)

_Figure 4. Model input and evaluator-only truth follow separate paths. Learning uses phase-authorized information; a separate supervised-target path is not drawn. This binding-based view does not prescribe serial stages or a binding for model-independent submissions._

The loader preserves task timing or record meaning and partitions. Under [REQ-0002](science-arch.md#information-access), the binding projects only permitted inputs, interprets model outputs without repairing the submission, aligns targets where supervised learning uses them, and coordinates model state. Learning applies only the declared update protocol. The evaluator accesses reference truth separately, assesses predictions and supplies feedback only where authorized. Reference-target supervision can be disconnected while task-defined evaluation remains available for authorized reward computation ([reinforcement learning](../learning/rl.md)).

For illustration, let $z$ be a task record, $c$ the execution context and $P_\phi$ the task-permitted projection at phase $\phi$. Let $B$ adapt its output for the model $F$, $s$ and $s'$ denote state before and after the operation, $I$ interpret the native prediction $y$, and $V$ evaluate the interpreted submission $\hat{u}$ against reference context $r$:

$$
\begin{aligned}
x &= B(P_\phi(z,c)), & (y,s') &= F(x,s), \\
\hat{u} &= I(y), & e &= V(\hat{u},r).
\end{aligned}
$$

Here $x$ is the permitted model input and $e$ the evaluation result. The equations illustrate one prediction and assessment, not universal signatures, a single state object or a mandatory sequential pipeline. In particular, evaluator-only $r$ does not feed prediction through a reference-bearing object, callback, cache or unauthorized feedback. This is methodological isolation for cooperative components, not a sandbox.

### Interactive execution

Where a later protocol requires interaction, task-owned reset, transition, observation, feedback and termination meanings constrain the environment. The binding adapts permitted action and observation exchange. The experiment selects acquisition or learning conditions; it cannot broaden task visibility by choosing an interactive API. Prospect acquisition may use interaction if its protocol permits it, while the initial approach replays retained experience. Prospective query execution cannot call the environment to obtain new information ([Prospect](../tasks/prospect.md)). Reinforcement learning over generated solutions or internal decisions does not by itself require this interactive path ([reinforcement learning](../learning/rl.md)).

### Environment and execution assumptions

Independent-consumption assessment uses previously supplied resources and need not require a distributed service, shared database, accelerator or network access. This does not establish offline, CPU-only or portable execution for every workload. Each path still needs its declared resources under applicable terms, compatible libraries and sufficient capacity ([performance and scalability](verification.md#performance-and-scalability)). Separate environments can test package independence without prescribing production process isolation.

## Architectural verification

The following proposed fixtures operationalize existing obligations. They are not new requirement IDs or reports of executed checks. [Engineering verification](verification.md#installation-and-minimal-execution) owns evidence and qualification methodology; model and task owners define their scientific checks.

| Fixture                                 | Method and observable acceptance condition                                                                                                                                                                                                                                                                                                                                   | Trace                                                                      |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------- |
| A-V1 — Dependency direction             | Inspect shipped source, distribution metadata, and supported optional and dynamic paths, mapping import names to distribution names. Neither package reaches experiments; `ehp-sn` does not reach `ehp-research`, including through an intermediary.                                                                                                                         | REQ-0003.a, REQ-0003.b                                                     |
| A-V2 — Independent installation         | Build each distribution separately and install it normally in a clean environment. Run representative owned operations from an unrelated working directory without checkout paths or editable installs; `ehp-sn` runs without `ehp-research`, and `ehp-research` uses only allowed declared dependencies. Verify loaded module origins and installed dependency consistency. | REQ-0003.a–c                                                               |
| A-V3 — Explicit provision               | Supply resolved settings and compatible resources outside the checkout; exercise declared bundled resources where applicable. With a required resource removed, report it without implicit repository lookup, acquisition or regeneration.                                                                                                                                   | REQ-0003.c, CFG, REUSE.c–d                                                 |
| A-V4 — Producer-independent consumption | Interpret a conforming fixture without its producer or producer-private imports. Verify expected scientific values, identity and interpretation context; distinguish unsupported profiles, incompatible correspondence and task inapplicability from valid use.                                                                                                              | REQ-0004, artifact and task contracts                                      |
| A-V5 — Configuration resolution         | Exercise defaults, an explicit preset and per-instance overrides; verify effective values and recorded origins. Reject applicable conflict, cycle, missing-reference and invalid-value cases without silent fallback.                                                                                                                                                        | CFG, [REQ-0005](../experiments/reproducibility.md#scientific-traceability) |
| A-V6 — Information isolation            | Hold permitted inputs, initial state and applicable randomness fixed while varying evaluator-only truth; the current prediction remains invariant. Inspect interfaces, retained objects, callbacks, caches and feedback for unauthorized access, and check authorized learning separately.                                                                                   | REQ-0002, task and binding permissions                                     |
| A-V7 — Computational ownership          | Review representative native, generic and concrete computations against the allocation rules and mechanism contract. Generic implementations have independently justified meaning; model composition and task evaluation remain with their owners.                                                                                                                           | Compositional computational ownership.a–c; foundation policy               |
| A-V8 — Runtime scope                    | Execute representative dataset-first paths without a mandatory simulator or execution service. Check the applicable task conditions, including model-independent RouteBind submission and no new environmental acquisition during a Prospect query. Record actual resources and execution conditions.                                                                        | Selected dataset-first execution; task protocols                           |

Use built distributions and a sanitized import path for installation evidence. A metadata check such as [`pip check`](https://pip.pypa.io/en/stable/cli/pip_check/) does not establish dependency direction or scientific behavior. A static scan cannot exclude dynamic paths, and an unchanged prediction alone cannot exclude unauthorized information access. Use source-independent fixtures when necessary and do not report synthetic cases as benchmark results.

Record the revision, built distribution identifiers, environment, enabled features, fixture, commands and observed results. Assess each applicable clause separately as demonstrated, violated or Undetermined, or record justified nonapplicability. A successful import, artifact read or experiment does not by itself establish the corresponding architectural requirement.

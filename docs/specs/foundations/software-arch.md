# Software architecture

**Specification ID:** `foundations.software-arch`  
**Depth:** D2 logical and scientific definition.

Software allocation realizes the scientific responsibilities of [scientific architecture](science-arch.md) without redefining them. The contract-first strategy follows from the interoperability objective: shared contracts supply meanings and guarantees for producer-independent composition while implementations retain scientific responsibility.

## Architectural strategy

Shared concepts may derive proactively from intended capabilities, science, standards and research scenarios, then be refined by implementations and experiments; neither a prior implementation nor multiple consumers is a prerequisite. Custom abstractions are justified only under the [foundation policy](tech.md#technology-selection-policy). Shared labels such as _recurrence_ or _memory_ do not establish mathematical equivalence; reuse is decided at the [mechanism contract](../mechanisms/contract.md).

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
| `config/`      | Reusable configurations for scientific capabilities and implementations                                                                                                                                   |
| `experiments/` | Investigation composition, execution, evaluation, and recording                                                                                                                                           |

Both packages may contain reusable capabilities: complete models, tasks, substrates, specific bindings and research procedures belong in `ehp-research` regardless of consumer count; justified generic mechanisms belong in `ehp-sn`. Experiments own investigation composition and orchestration ([experiment composition](../experiments/composition.md)).

Source-specific integrations and task-specific acquisition or construction belong in `ehp-research`; justified generic acquisition and persistence infrastructure may belong in `ehp-sn`. Retained scientific information belongs under `data/`. A concrete substrate may use generic mechanisms and external libraries directly without transferring its scientific generation policy to `ehp-sn`. Neither a wrapper for every library nor a universal resource-management service is required without demonstrated need.

**Requirement — Compositional computational ownership (Selected):** `ehp-sn` shall own common computational conventions, justified generic computational contracts and concrete independently meaningful scientific mechanisms. Decomposition shall follow computational responsibility, mathematical semantics and intended independent applicability, not biological labels or the originating model. A mechanism may itself be composite and may initially have one consumer. `ehp-research` shall own concrete model selection, configuration and composition, information flow, execution order, temporal correspondence, state-lifecycle coordination and model-specific scientific learning behavior, subject to task permissions and the selected formulation. Concrete substrates, tasks, bindings and research procedures retain their existing ownership. Experiments select and coordinate investigations, not redefine model mathematics or task evaluation.

**Extension:** Allocate normalized contracts and independently justified reusable adaptation, binding and compatibility capabilities to `ehp-sn`; concrete correspondences and scientific composition remain in `ehp-research`. Prefer configuration alone when existing capabilities meet the entire contract. Use a dedicated composition when generic or native operations suffice but the correspondence or coordination is specific; use a dedicated implementation when they cannot realize the scientific behavior. A dedicated implementation can become a reuse candidate on evidence of independent meaning and applicability, not merely because it gains a second consumer. These allocations do not change the dependency directions below.

Common definitions do not require corresponding software abstractions. Families organize related purposes without implying interchangeable implementations, mandatory inheritance, a universal lifecycle or a base class. Native PyTorch is used for ordinary linear maps, convolutions, activations and sequential neural composition where sufficient ([technology adoption](tech.md)). EHP-specific generic compatibility and independently meaningful non-native capabilities are allocated to `ehp-sn`, and formulation-specific composition to `ehp-research`. No new tensor framework, neural graph executor, universal registry or adapter hierarchy is justified. The [mechanism contract](../mechanisms/contract.md) owns reuse decisions and logical contracts; module names and directory layouts remain detailed-design work.

**Stable clauses:** `Compositional computational ownership.a` — conventions, contracts and concrete mechanism ownership. `Compositional computational ownership.b` — model and investigation authority. `Compositional computational ownership.c` — no unjustified universal abstraction or consumer-count prerequisite.

## Package dependency policy

**Requirement — Dependency direction and package independence:** Reusable packages shall not depend on `experiments/`, and `ehp-sn` shall not depend on `ehp-research`. Independently installed packages shall not assume an EHP repository checkout; resources may be explicitly supplied or distributed with the package.

**Stable clauses:** `REQ-0003.a` — no reusable-package dependency on `experiments/`. `REQ-0003.b` — no `ehp-sn` dependency on `ehp-research`. `REQ-0003.c` — standalone installation and explicit resources.

Experiments may depend on either reusable package; `ehp-research` may depend on `ehp-sn`. These permissions are not mandatory imports. Verification follows [requirement traceability](verification.md#requirement-traceability).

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

A retained source, a converted scientific realization and a prepared task dataset may have different scientific identities and reuse conditions. Preparation therefore retains or references the interpretation and derivation context relevant to each resulting artifact ([scientific identity](../contracts/core/identity.md), [experimental record](../contracts/experiment-record.md)). A consumer should be able to request existing resources explicitly; missing resources lead to an explicit preparation decision rather than an implicit generator invocation. Directory names do not prove lineage, validity, or permission to retain a source.

## Runtime execution

EHP initially operates through artifact preparation, independent artifact consumption and dataset-based model execution. Interactive scientific environments remain available where a later investigation requires them. The architectural path does not mandate an artifact service, distributed runtime or experiment workflow engine.

### Artifact preparation and independent consumption

A source-specific producer acquires or generates information explicitly, validates its own guarantees, and retains resources with their interpretation context. An independently installed consumer resolves those resources without importing the producer, checks applicable contract clauses and correspondence, and asks the task to assess applicability. A generation environment may differ from the consumer's runtime. Generic declarations and validators may be shared through `ehp-sn`; needing the producer's private code to interpret an artifact violates independent consumption ([independent consumption](../contracts/core/artifacts.md#independent-consumption)). This path remains conditional on a sufficiently defined contract and a producer-free demonstration ([correspondence](../contracts/core/correspondence.md), [conformance](../contracts/core/conformance.md)).

Preparation may combine external acquisition, external computation and supplied contract instances within one component. Dungeon can invoke dungeonGen; MazeHard can acquire existing problems; another task can consume retained topology and use an external solver to generate supervision. These are complementary operations whose outputs may be retained and reused, not mutually exclusive execution architectures.

### Dataset-based execution and evaluation

**Selected — Initial dataset-first execution:** Arena, MazeHard, RouteBind and Prospect use previously generated or acquired datasets as their initial execution approach. Arena replays environmental experience; MazeHard and RouteBind supply problem instances with applicable reference data; Prospect replays acquisition experience before presenting prospective queries. Resource generation or acquisition is distinct from model execution. None of these initial tasks requires an interactive spatial simulator or Gymnasium environment.

The loader preserves task timing or record meaning and partitions. The binding projects permitted inputs, interprets model outputs, aligns targets where supervised learning uses them, and coordinates model state. Compatible learning executes the declared update protocol. The task evaluator accesses necessary reference truth separately, assesses predictions and supplies only phase-authorized feedback. Reference-target supervision can be disconnected while task-defined evaluation remains available for reward computation ([reinforcement learning](../learning/rl.md)). This is a responsibility path, not a requirement for serial pipeline stages, particular files, or a framework. Task-specific conditions remain owned by the [substrates](../substrates/contract.md) and [tasks](../tasks/contract.md).

### Interactive execution

Where a later protocol requires interaction, task-owned reset, transition, observation, feedback and termination meanings constrain the environment. The binding adapts permitted action and observation exchange. The experiment selects acquisition or learning conditions; it cannot broaden task visibility by choosing an interactive API. Prospect acquisition may use interaction if its protocol permits it, while the initial approach replays retained experience. Prospective query execution cannot call the environment to obtain new information ([Prospect](../tasks/prospect.md)). Reinforcement learning over generated solutions or internal decisions does not by itself require this interactive path ([reinforcement learning](../learning/rl.md)).

### Environment and execution assumptions

The assessment requires no distributed service, shared database, accelerator, or network access during independent consumption; whether a concrete workload needs particular resources remains unmeasured ([performance and scalability](verification.md#performance-and-scalability)). It assumes required declared resources can be supplied under applicable terms, with compatible libraries and sufficient computational capacity. Those are feasibility conditions to check for each chosen path, not established portability or capacity guarantees. Separate environments can test package independence without prescribing process isolation as the production architecture.

# Technology adoption

**Specification ID:** `foundations.tech`

This document selects the technology ecosystem within which EHP design and implementation proceed, and states the policy that governs competing foundations. It distinguishes three permanent concerns: the selected adoption policy, the concrete technological realization of that policy, and the scoped evidence that a realization preserves EHP's scientific requirements. Selection is based on functional coverage, established capabilities, interoperability, maintainability, scientific suitability and dependency complexity. Scientific definitions and selected reference computations take precedence over library defaults.

Technology adoption owns capability-scoped selection, supported usage, exclusions and the conditions for qualification. It does not own scientific meaning, package allocation, effective configuration, contract-wide realization assessment or executed verification. A library name, a documentation reference or a successful dependency resolution establishes none of those.

![Scientific requirements constrain technology adoption; selected foundations govern concrete realization; verification establishes scoped evidence.](../../assets/ehp-technology-adoption-responsibility.svg)

_Figure: Scientific requirements constrain technology adoption; selected foundations govern realization, which is independently verified. Illustrative; selection is not evidence of conformance._

## Scope and selection policy

**Requirement — Foundation policy:** Prefer established libraries, scientific representations, serialization formats, and tools when they meet verified requirements. A custom EHP abstraction requires a demonstrated need.

**Selected — EHP technological ecosystem:** The project brief supplies governing constraints on ownership, dependencies and reuse of established foundations. The named technologies and their adoption dispositions are separate, author-selected architectural constraints. Both govern within their scope and are not reopened by default ([source authority](governance.md#requirement-and-definition-ownership)). A competing foundation requires explicit revision of this selection, not an incidental implementation choice. Prefer native representations and operations; add EHP-specific behavior only for missing scientific semantics or guarantees, or a demonstrated computational need. This selection does not establish a universal dependency stack, representation profile, class hierarchy or execution protocol.

Four dimensions remain independent: the capability a technology provides, the adoption disposition that permits its use, the maturity of the architectural decision, and the qualification evidence for a concrete realization. PyTorch can be a selected foundational technology while a particular distributed PyTorch realization remains unqualified. Fabric can be supported without becoming a mandatory dependency of every model.

| Dimension              | Question                                                              | Example                                                                |
| ---------------------- | --------------------------------------------------------------------- | ---------------------------------------------------------------------- |
| Technology category    | What capability does the technology provide?                          | Differentiable computation                                             |
| Adoption disposition   | How may EHP use it within the declared scope?                         | Foundational                                                           |
| Decision maturity      | How established is the architectural choice?                          | Selected                                                               |
| Qualification evidence | What concrete behavior has been verified, and under which conditions? | Reference-compatible computation under a specified execution condition |

All five dispositions below describe adoption policy, not demonstrated conformance. Each applies within its declared scope: the same technology may be Not adopted for native development and External for isolated reference execution.

| Adoption disposition | Meaning                                                                                                                                                                                                                                                      |
| -------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Foundational         | Governing technology selection for new EHP work within the assigned capability. It need not be imported by components that do not use that capability.                                                                                                       |
| Supported            | Approved preferred technology when the scoped functionality is needed and the chosen use preserves scientific requirements. It need not be used by every component or investigation.                                                                         |
| External             | Permitted for external sources, integrations or reference execution, without becoming an EHP foundation. Source-use conditions remain governed by [acquisition and external resources](../contracts/core/artifacts.md#artifact-acquisition-and-persistence). |
| Deferred             | Potentially useful complementary capability, not adopted within the initial scope; a later demonstrated need and scoped suitability assessment are required before adoption.                                                                                 |
| Not adopted          | Deliberately excluded from native EHP development within the stated scope because it conflicts with or unnecessarily duplicates a selected foundation. This is not a prohibition on isolated external reference execution.                                   |

**Scoped technological realization.** A scoped technological realization is a use of a named technology, or a coordinated set of technologies, to implement a specific scientific or engineering responsibility under identified conditions. Qualifying that use requires evidence proportional to its effects. This is a conceptual definition, not a new class, registry, artifact format or approval board.

For example, PyTorch provides tensor algebra and differentiation for an associative-memory realization. The scientific owners still define [retrieval](../mechanisms/memory/associative/attractor-retrieval.md) and [update](../mechanisms/memory/associative/oriented-update.md) behavior; reference traces can test whether the composition preserves it under the intended conditions.

For each material adopted use, identify the scientific capability and owner; the technology and adoption disposition; relevant operations and compatibility range; unsupported guarantees and EHP-owned behavior; applicable execution conditions; discriminating checks and results; and material limitations or blockers. These details may live in component specifications, project metadata, execution records and verification evidence as appropriate. This document does not duplicate the whole dependency closure.

| Evidence                           | What it supports                                                                       | What it cannot establish alone                                       |
| ---------------------------------- | -------------------------------------------------------------------------------------- | -------------------------------------------------------------------- |
| Official documentation or standard | Documented capabilities and constraints for an identified version and scope            | Whether EHP implements the scientific contract                       |
| Constructive reasoning             | A plausible mapping from required semantics to native operations and additional checks | Executed compatibility, numerical fidelity or measured capacity      |
| Executed verification              | Outcomes under recorded versions, inputs, conditions and acceptance criteria           | Conformance outside the tested scope or empirical scientific success |

An illustrative decision procedure is: identify the requirement and existing disposition; check native capabilities and constraints; use native facilities where sufficient and add only missing scientific behavior; resolve actual dependencies; execute applicable verification; and record the qualified scope or blocker. If a capability is Deferred, document a demonstrated need and suitability for explicit adoption under governance. A competing native foundation requires explicit revision of the existing selection, not ordinary deferred-tool adoption. Where a material risk remains unresolved, a bounded probe or an explicit blocker is required before depending on that use. No additional universal evidence-file schema is proposed.

## Selected technological ecosystem

The inventory below is authoritative for adoption dispositions. Rows are grouped by capability family for readability; grouping creates no separate status and no additional technology selection. The first column retains the component-facing category.

### Computational foundations

| Capability / technology category                           | Selected technology and disposition                                                   | Scope and rationale                                                                                                                                                                                                                                                                                                                                                                                                        |
| ---------------------------------------------------------- | ------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Programming and native representations / foundation        | Python — Foundational                                                                 | Native finite-domain values, collections and identifiers where sufficient; no universal EHP object framework.                                                                                                                                                                                                                                                                                                              |
| General numerical computation and sampling / foundation    | NumPy and NumPy Generator — Foundational                                              | Numerical preparation, generation and sampling; PyTorch-native stochastic computation remains permitted. Experiments coordinate all applicable random sources as run conditions.                                                                                                                                                                                                                                           |
| Neural and differentiable computation / foundation         | PyTorch — Foundational, exclusive initial native neural and differentiable foundation | Tensor computation, Autograd, `torch.nn`, device execution, `torch.distributions` and compatible `torch.optim` facilities. [Models](../models/contract.md) own scientific equations and updates; a required optimizer absent from `torch.optim` remains valid scientific computation, including HRM's selected author Adam-atan2 and SignSGD behavior ([parameter optimization](../learning/optimization/foundations.md)). |
| Scientific mathematics and statistics / supporting library | SciPy — Supported                                                                     | Established numerical and statistical methods where applicable, rather than duplicate general-purpose implementations. Method assumptions and uncertainty interpretation remain investigation-owned.                                                                                                                                                                                                                       |
| Graph representation and computation / foundation          | NetworkX — Foundational                                                               | Directed and undirected topology and semantic graphs, structural checks and graph algorithms. Scientific meanings and producer and task guarantees remain with their owners. No universal requirement to enumerate all optimal routes.                                                                                                                                                                                     |

### Scientific representations and interchange

| Capability / technology category                                      | Selected technology and disposition                                                            | Scope and rationale                                                                                                                                                                                                                                                                                        |
| --------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Structured scientific information / foundation                        | Apache Arrow / PyArrow — Foundational                                                          | Tables, categorical representations and correspondence information. Local dictionary indices do not establish global category identity; no mandatory conversion of every native array or model state.                                                                                                      |
| Retained tabular and sequential data / interoperability standard      | Apache Parquet — Foundational                                                                  | Preferred persistence for structured resources and episodes; temporal meaning, scientific metadata and lossless interpretation require scoped profiles.                                                                                                                                                    |
| Portable graph interchange / interoperability standard                | GraphML — Foundational                                                                         | Initial supported graph profiles through NetworkX; not a promise to encode mixed graphs, hyperedges or arbitrary Python attributes.                                                                                                                                                                        |
| Identity representation / interoperability standards                  | UUID and URN — Foundational                                                                    | Standard identifier forms where global identity or naming is needed. They do not establish scientific equivalence; assignment, recognition and resolution semantics are defined by [scientific identity](../contracts/core/identity.md); concrete encoding and resolution checks remain later design work. |
| Configuration / foundation and supporting tools                       | TOML, standard-library `tomllib` and explicit Python composition — Foundational                | Preserve [configuration](config.md) ownership and explicit experiment selection. `tomllib` parses but does not write TOML; writing tools and supported language and library versions remain detailed compatibility choices.                                                                                |
| Structured validation and metadata / supporting library and standards | Pydantic — Supported; JSON and JSON Schema — Foundational for portable structured declarations | Typed declarations, structural validation and schema representation or generation where applicable. Scientific constraints require component-owned checks; Pydantic acceptance or generated schemas alone prove no scientific guarantee.                                                                   |
| Multi-resource artifact description / interoperability standard       | Data Package 2.0 — Supported                                                                   | Preferred description of independently exchanged resource collections, including GraphML, Parquet and JSON. No mandatory wrapper for every resource or universal internal container; EHP scientific declarations remain necessary.                                                                         |

### Execution, data and learning infrastructure

| Capability / technology category                                   | Selected technology and disposition                                                                               | Scope and rationale                                                                                                                                                                                                                          |
| ------------------------------------------------------------------ | ----------------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Model-facing tensor collections / supporting library               | TensorDict — Supported                                                                                            | Coordinated tensor batching, indexing and device movement where justified. Ordinary tensors and native mappings remain sufficient alternatives when these collection capabilities are unnecessary.                                           |
| Learning execution / foundation and supporting library             | Native Python/PyTorch — Foundational; TorchRL — Supported                                                         | Retain direct scientific-loop control. Reuse compatible objectives, replay and TD/RL utilities without selecting a universal learning algorithm, collector, environment or trainer. Replay is not mandatory for all learning.                |
| Hardware, precision and distributed execution / supporting library | Lightning Fabric — Supported                                                                                      | Preferred reusable execution infrastructure from the initial ecosystem; preserves custom training and inference logic. Distinct from Lightning Trainer. Neither universal Fabric use, distributed execution nor mixed precision is required. |
| Dataset consumption and batching / supporting facilities           | `torch.utils.data.Dataset` and `DataLoader` — Supported preferred facilities                                      | Compatible dataset-based model execution with task and binding-owned timing and visibility. Map-style versus iterable access, collation and sampler allocation belong to later design work.                                                  |
| Interactive execution / supporting library                         | Gymnasium — Supported where required                                                                              | Only for a scoped interactive protocol; initial dataset-first tasks do not acquire an environment dependency. Temporal conventions remain task-owned.                                                                                        |
| Checkpoints and source acquisition / supporting facilities         | PyTorch checkpoint facilities; Fabric checkpoint support when used; Hugging Face Hub where applicable — Supported | Preserve declared scientific state and continuation and explicit source acquisition. Paths use native `pathlib`. No source authorization follows from a download or cache.                                                                   |

### Development and research tooling

| Capability / technology category                | Selected technology and disposition                                                                                    | Scope and rationale                                                                                                                                                                                                                                   |
| ----------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Experimentation and analysis / research tooling | MLflow, pandas, Matplotlib, JupyterLab and PyTorch Profiler — Supported                                                | Preferred tracking, exploratory tabular analysis, plotting, interactive investigation and tensor profiling respectively; graph visualization uses NetworkX and Matplotlib. MLflow does not replace scientific provenance or require a hosted service. |
| Software engineering / development tooling      | uv, `pyproject.toml`, Ruff, Pyright, pytest, Hypothesis, `coverage.py` with optional `pytest-cov`, and Git — Supported | Preferred environment and project management, metadata, lint and format, static analysis, tests, property checks, coverage and version control. These are not scientific runtime contracts or package-consumption prerequisites.                      |
| CLI, logging and progress / supporting tools    | Python `argparse` and `logging` — Foundational for these utilities; tqdm — Supported                                   | Reuse ordinary command-line, logging and progress facilities rather than create equivalent EHP frameworks. Logging follows task information-access restrictions.                                                                                      |

### External reference execution

| Capability / technology category                              | Selected technology and disposition             | Scope and rationale                                                                                                                                                                                                                                                                                          |
| ------------------------------------------------------------- | ----------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| External scientific reference execution / external technology | TensorFlow and source-specific tools — External | Original TEM Cell/TF1 behavior remains the scientific reference while the EHP realization uses PyTorch; external execution is isolated from native EHP implementations. This External disposition does not authorize TensorFlow as a native EHP foundation or impose a TensorFlow runtime dependency on EHP. |

### Deferred alternatives

| Capability / technology category                          | Selected technology and disposition                                                                     | Scope and rationale                                                                                                                                                                                                                                                                                                                                      |
| --------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Advanced orchestration / deferred alternatives            | Hydra/OmegaConf, Lightning Trainer, Stable-Baselines3, Weights & Biases, Optuna and Ray Tune — Deferred | Advanced configuration, high-level loops, complete conventional RL algorithms and search or scheduling are not initial infrastructure requirements; MLflow is preferred over Weights & Biases for initial tracking. Adopt established tools if such needs arise; do not build equivalent general-purpose EHP sweep infrastructure without justification. |
| Additional specialized capabilities / deferred assessment | DuckDB, Zarr, PyTorch Geometric and einops — Deferred                                                   | Assess only for a demonstrated analytical, large-array, graph-neural or tensor-transformation need; einops remains a scoped candidate rather than an approved dependency.                                                                                                                                                                                |

## Competing foundations and justified exceptions

**Selected — Competing foundations and duplicate infrastructure:** One preferred foundation governs each defined functionality; parallel native ecosystems require explicit scientific justification and an explicit revision of the applicable selection, not an ordinary deferred-tool adoption. The following exclusions apply to native EHP development under the foundation policy above. They do not exclude original scientific mechanisms, required reference-specific computations or extensions justified by an explicit scientific or functional requirement.

| Technology / scope not adopted                                      | Selected alternative                                                  | Rationale / boundary                                                                                                                                                |
| ------------------------------------------------------------------- | --------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| TensorFlow as native neural and differentiable foundation           | PyTorch                                                               | Avoid competing tensor, differentiation and model conventions. Isolated original reference execution remains External, including TEM Cell/TF1 comparisons.          |
| Keras as native neural architecture and training abstraction        | `torch.nn` and EHP scientific procedures                              | Avoid an additional architecture and training abstraction, irrespective of its backend.                                                                             |
| JAX / Flax as native tensor, differentiation and module foundations | PyTorch                                                               | Avoid a parallel computational and neural-module ecosystem.                                                                                                         |
| TensorFlow Probability as native probability foundation             | `torch.distributions` and applicable SciPy methods                    | Preserve the assigned PyTorch and numerical boundaries rather than add another probability ecosystem.                                                               |
| Custom general-purpose neural computation framework                 | PyTorch                                                               | Do not duplicate established tensor, differentiation or module infrastructure. Original neural mechanisms and scientifically required operations remain encouraged. |
| Custom general-purpose graph representation framework               | NetworkX                                                              | Use native graphs with EHP scientific declarations and checks; those declarations and checks are not an excluded graph framework.                                   |
| Custom dataset storage format replacing established persistence     | Arrow and Parquet, with GraphML and JSON for their assigned resources | Preserve portable scientific information. EHP-specific schemas, declarations and scientific guarantees using selected formats remain legitimate later design work.  |
| Custom general-purpose optimization framework                       | `torch.optim` and compatible TorchRL facilities                       | Reuse infrastructure while retaining original scientific learning rules and required reference optimizers, including the selected HRM updates.                      |

No framework-neutral tensor abstraction for hypothetical interchange among PyTorch, TensorFlow and JAX is required or adopted. A concrete unmet scientific or functional requirement must justify an exception before introducing equivalent general-purpose infrastructure; hypothetical future portability alone is insufficient. External reference implementations may retain their original dependencies in isolated execution. Scientific correctness, reference fidelity, interoperability and reproducibility govern every disposition. Deferred complementary tools remain eligible for later scoped adoption without being treated as permanently excluded foundations.

These technologies are complementary: NumPy supports general numerical work, Arrow structured scientific information, PyTorch differentiable and model computation and TensorDict justified tensor collections. No common abstraction covering all four is required. Supporting tools may be used directly by concrete components; their support does not transfer scientific ownership into `ehp-sn`.

## Native representation and interchange

Native Python, NumPy, NetworkX, Arrow, PyTorch and TensorDict are used where appropriate to their selected capabilities. Three concerns remain distinct:

| Concern                             | Meaning                                                                                       |
| ----------------------------------- | --------------------------------------------------------------------------------------------- |
| Native representation               | Information as manipulated during computation                                                 |
| Portable interchange representation | Encoded information plus sufficient declared interpretation context for retention or exchange |
| Scientific contract                 | Identity, interpretation, constraints and guarantees associated with the information          |

These are not mandatory software layers or wrappers. A Data Package descriptor can describe multiple resources without defining EHP-specific scientific meaning ([R7]). NetworkX GraphML and Arrow/Parquet provide native serialization capabilities under scoped type and metadata profiles ([R5], [R6]); they do not prove identity or correspondence.

![Native NetworkX graph and Arrow table flow into portable resources, then to an independent consumer with declarations.](../../assets/ehp-native-interchange-contract.svg)

_Figure: GraphML and Parquet preserve scoped resource representations; scientific declarations enable independent interpretation and correspondence checks._

Let $x$ be a valid scientific information instance under contract $C$; $E_p$ and $D_p$ are the encoder and decoder for interchange profile $p$; and $\approx_C$ denotes equivalence of the contract-relevant interpretation, not byte identity. The preservation condition within the supported profile is

$$
D_p(E_p(x)) \approx_C x.
$$

If an interpretation-essential property cannot be represented, the resource shall be rejected or an explicitly approved alternate profile used; it shall not be silently coerced. For independent consumption, $D_p$ and the associated interpretation shall not require original producer-private code ([independent consumption](../contracts/core/artifacts.md#independent-consumption), [scientific identity](../contracts/core/identity.md)). The scientific contract owner defines $\approx_C$ and its negative cases; technology adoption explains the obligation without establishing a universal equality operator.

### Categorical dictionary encoding

Arrow dictionary arrays associate integer indices with category values. Two representations can preserve the same categorical information under different local codes:

| Representation | Dictionary            | Encoded indices | Decoded categories |
| -------------- | --------------------- | --------------- | ------------------ |
| A              | 0 → `red`, 1 → `blue` | `0, 1, 0`       | `red, blue, red`   |
| B              | 0 → `blue`, 1 → `red` | `1, 0, 1`       | `red, blue, red`   |

Both representations preserve the same categorical sequence when interpreted under the same vocabulary. Therefore equality of dictionary indices is neither necessary nor sufficient for scientific equivalence; vocabulary identity and decoded category meaning remain essential. A graph round trip likewise shall preserve node identity, edge direction and required attribute meaning, and GraphML reader types and defaults require profile-specific qualification. Check decoded categories, vocabulary and position-domain identity, and assignment coverage and cardinality under the [categorical observation field contract](../contracts/resources/obs-field.md). Matching label strings alone shall not establish that a topology and a field belong to the same domain ([cross-resource correspondence](../contracts/core/correspondence.md)).

**Representative probe.** Retain a small directed graph, a categorical assignment table, sufficient declarations and explicit references. Load them through the selected native libraries in a producer-free environment, compare interpreted structure and decoded assignments, then apply task-owned applicability. Reorder dictionary codes while preserving values; reverse a directed edge; remove a declaration; present identical labels under different domain identities. Expected outcomes are unchanged scientific categories in the first case, changed topology in the second, and rejection or unresolved compatibility in the latter cases according to the contract. Exact schemas, attributes and validation results belong to the respective owners.

## Dependency and environment semantics

Python packaging distinguishes distribution metadata from development and resolution tooling. EHP uses these native distinctions rather than implementing a custom dependency manager.

| Native mechanism                                              | Responsibility                                                                       |
| ------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| `[project].dependencies`                                      | Required installation dependencies                                                   |
| `[project].optional-dependencies`                             | Installable extras for optional functionality                                        |
| `[dependency-groups]`                                         | Internal development or project requirements that are not published runtime metadata |
| `[build-system].requires`                                     | Build-time requirements                                                              |
| `requires-python`, version specifiers and environment markers | Admissible environment conditions                                                    |
| `uv.lock`                                                     | Resolved project dependency information                                              |

See [R1], [R2], [R3] and [R4].

Direct requirements follow the distribution that actually uses the capability. Experiments may use either reusable package; `ehp-research` may depend on `ehp-sn`; neither reusable package depends on experiments; and `ehp-sn` does not depend on `ehp-research` ([package dependency policy](software-arch.md#package-dependency-policy)). A third-party dependency does not justify reversing those directions. Optional tooling used only for testing, documentation or investigation does not become a mandatory consumer dependency. A package that imports a library unconditionally at runtime cannot justify it solely through a development group. Conversely, an unused supported technology need not be declared by either package.

An admissible environment constrains Python, direct dependencies and relevant platform or accelerator combinations; a resolver determines a compatible closure if one exists. A resolved closure is a set of concrete installed distributions and versions. Compatibility of that closure is necessary, not sufficient, for successful import or scientific execution. A project lockfile is a reproducible resolution aid, not an independent artifact schema and not a complete record of drivers, devices or stochastic state.

| Illustrative consumer                 | Capability used | Dependency responsibility                          |
| ------------------------------------- | --------------- | -------------------------------------------------- |
| Reusable associative-memory mechanism | PyTorch         | `ehp-sn`                                           |
| Concrete graph-based task             | NetworkX        | `ehp-research`, if directly used there             |
| Distributed investigation             | Fabric          | The package or investigation owning the actual use |
| Experiment tracking                   | MLflow          | The applicable investigation                       |
| Unit testing                          | pytest          | Development environment                            |

The allocation is illustrative and does not prescribe package manifest contents. Dependency ownership follows implementation responsibility. A Foundational technology does not require every package to declare it.

**Qualification of an independently consumed package.** Inspect native metadata and the resolved environment; build and install the distribution into a clean environment outside the checkout; exercise the declared supported capabilities with explicit resources and without forbidden EHP imports; exercise absent optional tooling, missing or invalid resource inputs and unsupported conditions; and record the tested interpreter, versions, platform and relevant execution configuration. Editable installs support development but cannot by themselves satisfy independent installation ([REQ-0003.c](software-arch.md#req-0003-dependency-direction-and-package-independence)). The engineering verification owner retains tests and results ([installation and minimal execution](verification.md#installation-and-minimal-execution)). Exact ranges, lockfile policy and supported platform matrices remain open decisions ([open decisions](#open-decisions)).

## Execution infrastructure boundary

**Selected — Execution infrastructure boundary:** Fabric supplies hardware and device, precision, distributed synchronization and checkpoint infrastructure; EHP retains objectives, learning and update order, recurrent-state evolution, memory interventions, acquisition and reasoning phases, stopping and experimental orchestration. Adopting Fabric authorizes none of its execution defaults to change the scientific protocol. A selected use shall establish sampler and episode ordering and exposure preservation, correct environmental-memory isolation, authorized gradient, parameter and buffer synchronization, precision fidelity and complete scientific continuation before relying on the corresponding capability ([episodic consumption](../execution/data/episodic.md), [learning execution](../learning/execution.md), [requirement traceability](verification.md#requirement-traceability)). Supported adoption is not a claim that every backend or strategy works for every model. Native single-process PyTorch remains permitted.

[Learning execution](../learning/execution.md#execution-compatibility) sets single-process native PyTorch with FP32 neural computation as its initial baseline; integer indices and Boolean masks retain their appropriate types. Unqualified conditions fail compatibility validation rather than silently falling back. TorchRL and TensorDict facilities, where used, must preserve owner-defined batch and time alignment, replay grouping, permissions for targets and rewards, phase and state rules. Neither distributed execution nor automatic mixed precision is required.

### Exposure and episode integrity

Let $U$ be the set of scientific record identities in a declared epoch or evaluation population, and let $m(i)$ be the count of actual exposures of identity $i$ across workers and ranks. For an exact-once evaluation, the required invariant is

$$
m(i)=1 \quad \text{for each } i \in U, \qquad m(j)=0 \quad \text{for } j \notin U.
$$

This is conditional on the declared protocol, not a universal EHP sampling rule. Replacement or repeated sampling may be legitimate when an investigation specifies it. Sequence and grouping constraints also matter: preserving only the multiset of identities cannot preserve a recurrent episode.

[Fabric loader setup][R8] can replace a loader's sampler for distributed execution and provides a switch to disable replacement. PyTorch's `DistributedSampler` may pad indices or drop trailing indices to balance replicas ([R9]). For five records $\{0,1,2,3,4\}$, two ranks and no shuffle, padding yields rank 0 `[0,2,4]` and rank 1 `[1,3,0]`; dropping yields rank 0 `[0,2]` and rank 1 `[1,3]`. Neither realizes exact-once exposure.

| Protocol   | Exposures | Record 0 | Record 4 |
| ---------- | --------- | -------- | -------- |
| Exact once | 5         | 1        | 1        |
| Padding    | 6         | 2        | 1        |
| Dropping   | 4         | 1        | 0        |

![Original sequence and rank-specific sequences showing one duplicate or omitted item.](../../assets/ehp-distributed-sampler-exposure.svg)

_Figure: For five records and two replicas, padding repeats record 0 while dropping omits record 4; neither realizes exact-once exposure._

Illustrative per-record scores `[0,1,1,1,1]` have true mean $4/5=0.8$. Padding produces $4/6\approx0.6667$; dropping produces $3/4=0.75$. The model has not changed; the evaluated population has. An exact-once exposure protocol needs a sampler and loader configuration that preserves actual exposures. Where a different protocol permits identity-aware aggregation, it can correct a reported denominator but cannot undo altered training exposure or contamination of recurrent state or acquisition history. Disabling automatic sampler replacement may be necessary, but it does not by itself ensure rank partitioning; verify the records actually emitted.

### Objective weighting

For additive, equally weighted example losses, let

$$
L_r=\frac{1}{n_r}\sum_{i=1}^{n_r}\ell_{ri}
$$

be the local mean on rank $r$, with $n_r>0$ valid examples and $\ell_{ri}$ the loss of example $i$ on that rank. For $R$ ranks, the global objective and its gradient are

$$
L=\frac{\sum_{r=1}^{R} n_r L_r}{\sum_{r=1}^{R} n_r},
\qquad
\nabla_\theta L=\frac{\sum_{r=1}^{R} n_r \nabla_\theta L_r}{\sum_{r=1}^{R} n_r}.
$$

Standard rank averaging of the gradients of local means computes $(1/R)\sum_r \nabla_\theta L_r$, which is generally unequal when valid counts differ. With $n_0=3$, $n_1=1$ and local scalar mean gradients $2$ and $6$, the global gradient is $(3\cdot2+1\cdot6)/4=3$, while the unweighted rank mean is $4$. For this narrowly defined synchronized additive case, scaling each local loss by

$$
w_r=\frac{R n_r}{\sum_j n_j}
$$

before rank-averaged gradient reduction realizes the required objective. The derivation assumes a common parameter state, valid synchronized reductions, a fixed nonzero denominator and no additional nonadditive terms. Empty ranks, masked objectives, auxiliary learning signals, gradient accumulation and uneven steps require their own owner-defined treatment. This is not a universal distributed-training algorithm. PyTorch DDP supplies synchronization infrastructure; the learning procedure remains responsible for preserving the scientific objective ([loss and batch reduction](../learning/execution.md#loss-and-batch-reduction), [R10]).

### State and precision

Distinguish shared trainable parameters, optimizer state, synchronized model buffers and independent environmental or recurrent scientific state.

| State                          | Relevant synchronization question                             |
| ------------------------------ | ------------------------------------------------------------- |
| Shared trainable parameters    | Does the learning procedure require synchronized updates?     |
| Optimizer state                | Does the selected optimization strategy require coordination? |
| Environment-specific memory    | Must independent environments remain isolated?                |
| Recurrent working state        | Does the model lifecycle preserve or reset it?                |
| Retained prospective knowledge | Is unauthorized modification prevented during queries?        |
| Random-generator state         | Which sources and conditions must be recorded or coordinated? |

Registering a tensor as a PyTorch buffer does not establish that its synchronization is scientifically appropriate, and disabling gradient computation does not prevent explicit memory modification. DDP may broadcast buffers depending on configuration ([R10]). Verify that an intervention in one rank's environment-specific memory cannot change another rank's independent memory; that allowed shared parameters update as declared; and that the execution prevents unauthorized changes to [retained Prospect query knowledge](../models/rcmm/retained-state.md#retained-knowledge-preservation). Respect model-owned carry, reset and detach semantics ([model state and lifecycle](../models/contract.md#model-state-and-lifecycle)). If the recommended controller-only scope is selected for HRM-RL, verify the declared frozen state and gradient boundaries; the [final update scope](../models/hrm-rl/learning.md#parameter-update-scope) remains open.

Qualify numerical precision on operation traces and decisions, not simply on loss convergence. For a finite floating-point result $y$ and finite reference $y^\ast$, an illustrative comparison is

$$
|y-y^\ast| \le \varepsilon_{\mathrm{abs}} + \varepsilon_{\mathrm{rel}}|y^\ast|,
$$

but tolerances, dtype and nonfinite policies belong to the applicable computation owner. Discrete outputs, masks, category identities and stop or continue decisions need their own exact or declared acceptance rules; a small numerical error near a decision boundary can change a decision. No global tolerance or universal mixed-precision default is selected here.

### Checkpointing and continuation

Fabric and PyTorch checkpoint facilities persist explicitly supplied state; they do not automatically identify all scientific state. Checkpoint coverage follows the declared continuation claim: parameters, optimizer, relevant random states, data progress, phase, recurrent and retained state, and execution conditions as applicable. Restore from a scientifically coherent cut: any captured partial progress must distinguish committed from uncommitted work and support the declared continuation semantics. Compare resumed and uninterrupted state, outputs and progress under the declared equivalence, with no silent replay or omission of committed work. Weights-only initialization can define a new condition, not full continuation. Traceability and verification remain with the applicable owners ([scientific reproducibility](../experiments/reproducibility.md), [learning execution](../learning/execution.md#continuation)).

## Established-technology feasibility and qualification

**Requirement — Established-technology feasibility:** Every required scientific contract family shall have a scoped assessment of documented established capabilities, a constructive realization argument, unsupported scientific guarantees, material limitations and representative verification criteria. The assessment shall distinguish authoritative documentation, constructive analysis and executed verification. Unresolved material feasibility risks require a bounded probe or an explicit blocker before dependent adoption. [Contract-wide realization](../contracts/core/conformance.md#contract-wide-realization-assessment) owns contract coverage, [models](../models/contract.md) and [learning](../learning/procedure.md) own scientific computation, and [engineering verification](verification.md) owns assessment execution.

**Stable clauses:** `Established-technology feasibility.a` — scoped capability and limitation assessment. `Established-technology feasibility.b` — distinguished documentation, analysis and execution evidence. `Established-technology feasibility.c` — probe or blocker before dependent adoption.

Technology choice can precede implementation when purpose, basis and scope are explicit; selecting the ecosystem does not require implementing it. A native NetworkX graph may suffice without an EHP graph class. Complete interchange profiles and model-specific numerical conformance remain outstanding.

Fabric's documentation describes custom-loop execution support; its methods document model and optimizer setup, backward execution and configurable loader and sampler handling ([R8]). The distinction from Trainer is the basis for supported adoption: reuse execution infrastructure without adopting a universal training lifecycle. Concrete integration and backend qualification remain unexecuted. Supporting capability documentation covers TensorDict batch collections, TorchRL objectives and replay utilities, Data Package resource descriptions, MLflow tracking, uv projects, Ruff formatting, pytest, Hypothesis and `coverage.py`. These support the assigned capabilities; no combined dependency installation or EHP execution was performed. External publications and specifications underpinning these selections are listed under [external sources and provenance](governance.md#external-sources-and-provenance) and in the technology capability references below.

## Reproducibility and technology evolution

A seed is not a complete specification of random execution. NumPy Generator stream compatibility depends on conditions including the bit generator, seed, call sequence and environment ([R11]); PyTorch documents reproducibility limitations across releases, platforms and devices ([R12]). The experiment records applicable random sources and their conditions, relevant software and data revisions, effective settings, precision, device and strategy where relevant, and the other conditions required by the [experimental-record contract](../contracts/experiment-record.md) ([REQ-0005](../experiments/reproducibility.md#scientific-traceability), [reproduction conditions](../experiments/reproducibility.md#reproduction-conditions)).

| Evidence concern                           | What it establishes                                                              | What it does not establish                 |
| ------------------------------------------ | -------------------------------------------------------------------------------- | ------------------------------------------ |
| Dependency reproducibility                 | A recorded package, interpreter and resolved dependency environment              | Scientific equivalence of an execution     |
| Computational continuation                 | Declared parameters, optimizer, random state, data progress and phase conditions | Scientific interpretation or comparability |
| Scientific interpretation and reproduction | Scientific inputs, formulations, protocol, evaluation and comparison criteria    | Executed conformance without evidence      |

These concerns are complementary; they do not imply a mandatory artifact structure. A reproducible dependency environment is valuable, but it does not establish reproducibility of scientific execution. MLflow may index runs but cannot become necessary for interpreting an independently reusable artifact ([artifact availability and independence](../experiments/reproducibility.md#artifact-availability-and-independence)). External reference execution preserves its source terms and isolated dependencies; record the source revision, relevant conditions and comparison criteria without injecting TensorFlow into native EHP requirements.

When an adopted dependency changes, assess the changed capability and affected contracts, not merely the version number:

1. Identify the changed capability.
2. Identify affected scientific and software contracts.
3. Resolve the updated dependency environment.
4. Execute the affected discriminating verification checks.
5. Establish the new qualified scope or record the blocker.

Requalification is scoped: a plotting-tool change need not trigger every model numerical-conformance check unless it affects the evidence or its interpretation. If a required probe fails, that use is not qualified under the new conditions; retain a qualified alternative where available or record the blocker. Governance controls actual changes to the ecosystem ([specification governance](governance.md)).

## Open decisions

The following matters remain open or require confirmation against their authoritative owners. They are scoped engineering or governance choices, not inferred changes to the selected ecosystem.

| Decision                                    | Status                                                                                                      |
| ------------------------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Minimum supported Python version            | Not selected; determine from actual compatibility requirements and dependency resolution.                   |
| Concrete dependency versions and ranges     | Not selected; qualify required combinations rather than choosing versions from current documentation alone. |
| Dependency groups and workspace arrangement | Requires repository inspection; use native packaging conventions.                                           |
| Distributed execution strategies            | Scoped engineering decision; qualify only those needed by actual investigations.                            |
| Mixed-precision execution                   | No universal default; preserve owner-specific numerical and behavioral fidelity.                            |
| Specification graph relationships                         | Requires predicate and owner validation before adding assertions.                                           |
| Deferred technologies                       | Retain existing dispositions; no new adoption is recommended without a demonstrated need.                   |

## Technology capability references

The sources below document capabilities and constraints for the selected technologies. They support the technical explanations in this document but do not establish EHP adoption authority, implementation fidelity or experimental outcomes. Existing project references remain under [external sources and provenance](governance.md#external-sources-and-provenance).

| Ref | Source                                                           | Scope                                                       |
| --- | ---------------------------------------------------------------- | ----------------------------------------------------------- |
| R1  | [Python Packaging User Guide — pyproject.toml specification][R1] | Metadata, build and runtime declarations                    |
| R2  | [Python Packaging User Guide — Dependency Groups][R2]            | Internal groups that are not published runtime requirements |
| R3  | [uv — Configuring projects][R3]                                  | Python range and editable and non-editable modes            |
| R4  | [uv — Locking and syncing][R4]                                   | Lock resolution and environment synchronization             |
| R5  | [NetworkX — read_graphml][R5]                                    | Supported reader and type choices                           |
| R6  | [Arrow — data model][R6] and [Parquet handling][R6P]             | Tables, dictionary arrays and persistence                   |
| R7  | [Data Package standard][R7]                                      | Descriptor and resource packaging                           |
| R8  | [Lightning Fabric methods][R8]                                   | Setup, sampler replacement and checkpoint capabilities      |
| R9  | [PyTorch data utilities][R9]                                     | Sampler padding and dropping, and data loading              |
| R10 | [PyTorch DistributedDataParallel][R10]                           | Gradient and buffer synchronization                         |
| R11 | [NumPy random compatibility policy][R11]                         | Scope of stream compatibility                               |
| R12 | [PyTorch reproducibility][R12]                                   | Limits of reproducibility and randomness control            |

[R1]: https://packaging.python.org/en/latest/specifications/pyproject-toml/
[R2]: https://packaging.python.org/en/latest/specifications/dependency-groups/
[R3]: https://docs.astral.sh/uv/concepts/projects/config/
[R4]: https://docs.astral.sh/uv/concepts/projects/sync/
[R5]: https://networkx.org/documentation/stable/reference/readwrite/generated/networkx.readwrite.graphml.read_graphml.html
[R6]: https://arrow.apache.org/docs/python/data.html
[R6P]: https://arrow.apache.org/docs/python/parquet/parquet.html
[R7]: https://datapackage.org/standard/data-package/
[R8]: https://lightning.ai/docs/fabric/stable/api/fabric_methods
[R9]: https://docs.pytorch.org/docs/stable/data.html
[R10]: https://docs.pytorch.org/docs/stable/generated/torch.nn.parallel.DistributedDataParallel.html
[R11]: https://numpy.org/doc/stable/reference/random/compatibility.html
[R12]: https://docs.pytorch.org/docs/stable/notes/randomness.html

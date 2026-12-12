# Scientific architecture

**Specification ID:** `foundations.science-arch`  
**Depth:** D2 logical and scientific definition.

EHP's architecture separates scientific responsibilities, information access and state semantics before software allocation. Concrete models, tasks and contracts own the meanings they define; this document establishes the common scientific frame and the obligations that hold across those owners.

## Scientific roles and responsibility boundaries

EHP distinguishes seven scientific responsibilities, independent of software classes or inheritance structures:

| Role                    | Responsibility                                                                                                                       |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Substrate               | Produce, provide, and validate independently interpretable scientific information                                                    |
| Task                    | Define problems, applicability, access, outputs, and evaluation                                                                      |
| Task–model binding      | Establish scientifically compatible information, representation, prediction and lifecycle correspondences between a task and a model |
| Scientific model        | Implement investigated computation and model-internal behavior                                                                       |
| Computational mechanism | Provide justified, independently reusable computation                                                                                |
| Learning procedure      | Provide learning and optimization methods executing applicable objectives and update rules                                           |
| Experiment              | Compose, execute, evaluate, and record investigations                                                                                |

These roles cover EHP's current scope without claiming universal exhaustiveness. One component may fulfill several roles while preserving their responsibilities. Datasets, loaders, simulation engines, interactive environments, and configuration mechanisms realize or support roles according to scientific purpose; technical form does not create another role. [Software architecture](software-arch.md) owns package placement and dependencies.

Within this composition, a dataset organizes concrete instances of scientific contracts: environmental experience, problems and, where applicable, reference data ([artifact concepts](../contracts/core/artifacts.md), [data consumption](../execution/data/foundations.md)). Its organizational responsibility does not replace task ownership of problem meaning, supervision and evaluation. Supervised and reinforcement learning are alternative or complementary procedures operating over these problems and model outputs ([learning procedure](../learning/procedure.md)), subject to model compatibility and information restrictions.

A substrate's information has scientific meaning independently of a consuming task. Tasks may generate, acquire, convert, derive, or compose information under their problem definitions. Models and experiments may also produce reusable information. Performing a production operation does not by itself establish the substrate role.

**Definition — Scientific information and task interpretation:** Substrates describe scientific environments through shared contracts; tasks define computational problems using that information. Substrate guarantees shall remain independent of consuming tasks' objectives and interpretation rules. Tasks shall express required information through shared contracts rather than particular substrate implementations. A substrate need not know how a task will use its information, and a task need not know how conforming information was produced. Experiments shall select and configure compatible components and coordinate resource provision without redefining these scientific responsibilities. Contracts establish the meaning of the description; task interpretation shall preserve that meaning ([progressive refinement](governance.md#progressive-contract-refinement), [task responsibilities](../tasks/contract.md)).

External resources are supporting dependencies, not an additional scientific role. They may supply existing datasets, generation algorithms, simulation capabilities, scientific libraries or supplementary information. Both substrates and tasks may combine them with independently provided scientific contract instances while retaining responsibility for their outputs.

**Requirement — Scientific resource composition:** Substrates and tasks shall acquire, generate, transform and compose scientific information according to their respective scientific responsibilities. Components may combine independently provided scientific contract instances with external resources and supporting computational capabilities at any applicable production or preparation stage. The consuming component shall remain responsible for scientific interpretation, validity and applicable output guarantees. Task resource requirements shall be independent of specific substrate implementations; information available by other means shall not create an artificial substrate dependency. Retention and reuse follow [retention and explicit reuse](../contracts/core/artifacts.md#retention-and-explicit-reuse).

**Stable clauses:** `SRC.a` — producer/task responsibility for acquisition, generation, transformation and composition. `SRC.b` — consumer responsibility for interpretation, validity and output guarantees. `SRC.c` — task information requirements independent of producer implementation; no artificial substrate dependency.

The generalized functional relationships are

$$
A_S=\mathcal P_S(\mathcal R_S,\mathcal X_S,c_S,\xi_S),\qquad
D_T=\mathcal P_T(\mathcal R_T,\mathcal X_T,c_T,\xi_T).
$$

Here $\mathcal R$ denotes independently provided scientific resource instances, $\mathcal X$ external resources and capabilities, $c$ effective component configuration and $\xi$ applicable randomness. Component-owned $\mathcal P$ produces substrate information $A_S$ or acquires and constructs task dataset $D_T$. Either resource collection may be empty, subject to scientific requirements. These expressions prescribe no universal Python interface, resource container or execution pipeline.

**Definitions — Computation, adaptation and composition:** A computational mechanism is an independently meaningful capability with a defined scientific purpose, formulation and contract ([computational mechanism](../mechanisms/contract.md)). An adapter transforms or combines information to provide a compatible representation for a receiving capability. Adaptation is a responsibility within a composition, not an eighth scientific role or necessarily a distinct mechanism: for example, the same attention computation may serve retrieval, feature integration or adaptation where its contract applies. Computational composition selects, connects and coordinates capabilities under a scientific formulation. Models own internal composition; bindings own task–model correspondence ([model contract](../models/contract.md), [reuse decisions](../mechanisms/contract.md), [binding foundations](../execution/task-model/foundations.md)).

Three dimensions remain independent: **specification ownership** identifies who defines the scientific meaning; **software allocation** identifies where the capability is realized; **computational responsibility** identifies what the capability does in a composition. For example, RCMM would own the meaning and permissions of a controller observation formed from working state and retrieval, even if an `ehp-research` adapter realized it using native projection and independently justified `ehp-sn` integration. This is illustrative; it does not select those inputs for MCFG-05.

## Scientific independence and interoperability

Independent capabilities compose through compatible scientific meanings; source-code modularity alone is insufficient.

| Independence dimension           | Meaning                                                                                                                                                                        |
| -------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Scientific independence          | Information has meaningful scientific semantics independently of a consuming task.                                                                                             |
| Producer-independent consumption | Retained information is interpretable without importing or invoking its original producer ([independent consumption](../contracts/core/artifacts.md#independent-consumption)). |
| Production independence          | Production does not require a particular consuming task's implementation.                                                                                                      |
| Task applicability               | The task independently determines suitability for its computational problem.                                                                                                   |

A specialized, single-consumer substrate may retain task-independent scientific meaning and production; reusability has no minimum consumer count. Consumers may request properties or supply parameters; producers own interpretation and output validity.

| Responsibility                                         | Owner                                                                       |
| ------------------------------------------------------ | --------------------------------------------------------------------------- |
| Common scientific semantics and conformance guarantees | Shared contract ([information foundations](../contracts/core/artifacts.md)) |
| Producer-specific output validity and guarantees       | Substrate or other applicable producer                                      |
| Input compatibility with a consuming operation         | Consuming component                                                         |
| Applicability to a computational scientific problem    | Task ([task contract](../tasks/contract.md))                                |

Consumers check operation compatibility; producer validity and conformance do not establish task applicability.

**Requirement — Scientific applicability:** Consuming tasks shall determine the applicability of supplied scientific information from its declared identities, interpretation, and relevant scientific properties. Matching labels, shapes, or file formats alone shall not establish compatibility.

**Stable clauses:** `REQ-0001.a` — scientific applicability from declared identities, interpretation and properties. `REQ-0001.b` — no compatibility inference from labels, shapes or formats alone.

**Requirement — Configurable computational composition (Proposed):** Scientific components shall compose independently defined capabilities through compatible scientific contracts. Where supported by the owning formulation, configuration may select, parameterize and compose alternative mechanisms and adapters. A connection need not contain an adapter, and not every mechanism or connection must be configurable. Fixed or trainable, stateless or stateful adaptations shall make their inputs, computational contribution, state effects and learning behavior identifiable. Composition shall preserve required meanings, information permissions, lifecycle conditions and claimed reference fidelity ([configuration architecture](config.md), [reuse decisions](../mechanisms/contract.md)).

The source qualifier _Proposed_ is retained here and is not one of the project maturity classifications defined by [decision maturity](governance.md#decision-maturity).

## Information access

Scientific information has distinct roles: construction input, acquisition experience, model-visible input, supervision, reference solution, evaluation-only truth. Roles overlap only with explicit permission; construction-time availability does not authorize model exposure.

**Requirement — Information access:** All model-facing pathways, including bindings, dataset loaders, interactive environments, and learning procedures, shall enforce the task's restrictions on model-visible information, supervision, evaluation-only truth, and temporal or phase-dependent access.

**Stable clauses:** `REQ-0002.a` — model-visible inputs. `REQ-0002.b` — supervision. `REQ-0002.c` — evaluation-only truth. `REQ-0002.d` — temporal and phase-dependent access.

**Assumption — Scientifically cooperative components (Selected):** EHP assumes components comply with their scientific contracts. Information isolation is methodological: explicit boundaries and verification under REQ-0002 address unintended leakage and contract violations. This research scope does not include a security sandbox against deliberately malicious components; the assumption does not relax task information restrictions.

Exact phase protocols and prediction-time input alignment belong to the task and its concrete binding, not to a universal EHP interface.

For architectural assessment, information moves through the following distinct boundaries. The table applies REQ-0002 and the task definitions; it supplies no new universal payload or phase protocol.

| Information use                                     | Scientific owner / receiving boundary                   | Architectural check                                                                                                  |
| --------------------------------------------------- | ------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------- |
| Construction inputs and oracle/reference structures | Task construction and task-owned evaluation             | Keep privileged structures out of model-facing records, closures, callbacks, caches, and logging feedback.           |
| Acquisition experience                              | Task-permitted experience through a binding             | Expose only permitted observations, actions and transitions; record temporal availability.                           |
| Prediction inputs                                   | Binding to model                                        | Check the task's visibility at the prediction instant, including any teacher-forcing path.                           |
| Supervision                                         | Task/model-defined objective through learning execution | Separate training access from prediction and evaluation access; target availability does not imply input permission. |
| Evaluation truth and feedback                       | Task evaluator to experiment                            | Aggregate results do not authorize a feedback path into the current prediction or an independent later query.        |

Cooperative components may colocate privileged and permitted objects; colocation grants no access. Inspecting reachable privileged methods on retained task objects: freezing parameters or removing an input field alone proves no isolation. Concrete enforcement and instrumentation remain detailed-design work ([Prospect](../tasks/prospect.md), [binding foundations](../execution/task-model/foundations.md)).

## Scientific state and knowledge

Domain position, environment progression, recurrent activations, acquired memory, trainable parameters and optimizer state are distinguished by meaning, ownership, representation, initialization, persistence and reset. The shared label _state_ establishes none of these correspondences; the task, model and learning owners define their semantics and execution.

**Knowledge dimensions:** acquisition — origin; representation — retention and encoding; utilization — retrieval and application. Experiential origin and parametric encoding may overlap: experience can change memory and parameters, and parametric knowledge need not originate in pretraining. These dimensions select neither memory representation nor biological equivalence.

Utilization may infer conclusions not acquired as complete experiences, without new environmental acquisition. Prospect's retained, working and query-derived information roles and permissions are defined by [Prospect](../tasks/prospect.md).

The following allocation makes state effects reviewable without imposing a common state interface.

| State category                                        | Scientific authority                                                | Coordination / feasibility obligation                                                                                                                                              |
| ----------------------------------------------------- | ------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Environment position and task progression             | Task ([task contract](../tasks/contract.md))                        | Dataset replay or interactive execution preserves task transitions; privileged state remains evaluator-side where required.                                                        |
| Recurrent activations and computational working state | Model ([model contract](../models/contract.md))                     | Binding maps episode and query boundaries to model-defined initialization and reset; working evolution follows the formulation.                                                    |
| Acquired environmental memory                         | Model representation under the task's regime                        | Acquisition changes only authorized state; Prospect query utilization preserves retained knowledge ([Prospect](../tasks/prospect.md)).                                             |
| Trainable parameters                                  | Model-defining computation and permitted learning protocol          | Learning execution applies only authorized updates; parameters encoding environmental knowledge are included in Prospect's retention restriction.                                  |
| Optimizer state                                       | Learning procedure ([learning execution](../learning/execution.md)) | Coordinate resets and continuation with the declared run; an optimizer is not task memory merely because both persist.                                                             |
| Checkpoint and resumption record                      | Experiment and learning coordination                                | Identify which model, optimizer, random, data-progress and phase conditions are needed for the declared continuation claim ([reproducibility](../experiments/reproducibility.md)). |

State categories may share tensors or buffers. A Prospect binding remains unresolved unless preservation of all encoded environmental knowledge during permitted reasoning is justified; buffer names or arbitrary freezing do not establish separation ([Prospect](../tasks/prospect.md), [binding foundations](../execution/task-model/foundations.md)). Any needed model modification requires disclosure at the model owner.

**Definition — State separation:** For a candidate computation, write $\mathcal S_k=(\theta_k,M_k,h_k)$, where $k\in\mathbb N_0$ indexes internal reasoning steps, $\theta_k$ denotes learned computational parameters, $M_k$ acquired environmental memory and $h_k$ transient reasoning or working state. This is a functional partition, not a required three-object implementation. Every persistent encoding of environmental knowledge must be accounted for, including parameters, recurrent buffers and caches; assigning an encoding to $h_k$ does not exempt it from retention restrictions.

An illustrative realization of independent queries fixes the permitted pre-query knowledge and parameters while allowing working computation:

$$
M_k=M_0,\qquad \theta_k=\theta_0,\qquad
h_{k+1}=F_{\theta_0}(h_k,M_0,q),\qquad
\hat y_k=D_{\theta_0}(h_k).
$$

Here $q$ is the permitted query (start and semantic goal), $F$ maps compatible working, memory and query states to working state, and $D$ decodes a candidate solution. Initialize $h_0$ only from declared permitted conditions. Candidate updates in $h_k$ with read-only $M_0$ give a constructive compatibility argument: induction on $k$ preserves $M_0$ and $\theta_0$ while candidates can change. Environmental-knowledge writes by $F$ violate the premise. This establishes neither evidence sufficiency, learned competence nor universal reference-model compatibility. Fixed parameters illustrate a regime, not a universal requirement beyond Prospect's preservation rule.

**Knowledge classes:** **generalizable** — reusable relationships; **environment-specific** — acquired realization-specific associations; **query-derived** — conclusions for the current problem. Content, origin and representation are distinct: parameters need not contain all generalizable knowledge, nor associative matrices all environment-specific knowledge. Removing one representation does not establish complete removal of a knowledge class. Memory operations and compatibility belong to [models](../models/contract.md) and [mechanisms](../mechanisms/memory/foundations.md); attribution and intervention controls belong to [scientific evaluation](../experiments/evaluation/methodology.md).

### Knowledge representation and use

Knowledge representation and use are assessed along the three dimensions above: what was acquired (origin and evidence), how it is retained (representation and encoding), and how it is applied (retrieval and inference). A retained representation is scientifically usable only together with the interpretation context and guarantees established by its contract. Parametric knowledge and episodic or associative memory are alternative encodings, not interchangeable by name; equivalence requires an explicit scientific argument.

### Computational lifecycle and state effects

**Requirement — Computational state effects (Selected):** Mechanism operations shall distinguish forward values, retained scientific information, gradient history, computational parameters and learning state. These are semantic dimensions, not mutually exclusive tensor classes. Structural state describes represented positional or relational context; it can also be working state or retained environmental knowledge. The permissions attached to encoded information apply wherever it resides, including parameters and caches. This refines state separation and REQ-0002; generic operation contracts belong to `ehp-sn`, while invocation conditions belong to the owning model and task.

| Supported operation | Required effect and preservation meaning                                                                                                                                                                                                                                                                                           |
| ------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Initialize / reset  | Establish the declared initial condition within an identified scope; distinguish learned prior, persistent initialization buffer and zero value. Reset does not imply parameter reinitialization or erasure of every memory.                                                                                                       |
| Read                | Return information under the declared retrieval law; a read-only operation preserves retained content and parameters, while its gradient behavior is separately declared.                                                                                                                                                          |
| Write               | Identify changed information, including forgetting or decay, admission, replacement and side effects; no optimizer step is needed for a scientific memory write.                                                                                                                                                                   |
| Detach              | Preserve forward values while disconnecting the specified preceding gradient history; no reset, erasure or permission change follows.                                                                                                                                                                                              |
| Snapshot / restore  | Identify captured scope, compatibility, value and gradient policy and restoration purpose. A knowledge snapshot is not automatically a complete training checkpoint. Restoration requires compatible interpreting parameters and declarations ([associative mechanisms](../mechanisms/memory/associative/attractor-retrieval.md)). |
| Freeze              | Prohibit explicitly identified effects. Freezing optimization alone neither disables memory admission nor prevents decay or buffer updates.                                                                                                                                                                                        |
| Exchange            | Substitute retained information only under the memory and representation compatibility contract; sharing implementation code does not authorize sharing state.                                                                                                                                                                     |
| Optimize            | Apply the authorized update rule to its declared parameter set; optimizer moments, counters and forward scientific state retain separate ownership.                                                                                                                                                                                |

Not every mechanism supports every operation. An unsupported operation or failed compatibility precondition leaves that composition unsupported; it shall not silently approximate the requested intervention. Recommended explicit state inputs and outputs do not impose a universal software interface. Mechanisms shall declare consequential side effects; models coordinate them and experiments record relevant interventions.

The same state accounting applies to adapters, including state or caches introduced by otherwise native operations. A parameter freeze does not freeze adapter buffers, recurrent state or retained scientific information; the owning composition shall separately declare permitted effects and reset or restoration boundaries.

**Stable clauses:** `Computational state effects.a` — semantic dimensions and information-based permissions. `Computational state effects.b` — scoped operation effects, preservation and side effects. `Computational state effects.c` — unsupported-operation and compatibility disposition.

## Controlled memory interventions

**Requirement — Controlled memory interventions:** Where a model or reusable memory mechanism offers freezing, exchange, reset, modification, duplication, restoration or consolidation, the scientific conditions and effects of the operation shall be declared. An intervention shall obey the task's phase permissions and the model's scientific semantics, and its affected state and interpretation shall be recorded as a run condition. These are investigable capabilities, not mandatory operations on every memory representation. Experimental controls belong to [scientific evaluation](../experiments/evaluation/methodology.md); acquisition and consolidation update permissions belong to [learning execution](../learning/execution.md).

**Stable clauses:** `Controlled memory interventions.a` — declared conditions and effects. `Controlled memory interventions.b` — task and model permission compliance. `Controlled memory interventions.c` — recorded affected state and interpretation.

Initial Prospect carries compatible endpoint parameters, memory and positional grounding together ([Prospect](../tasks/prospect.md)). Positional and structural working rollout permits no environmental-memory writes. Mixing a historical position with later memory is outside this regime; restoration needs separately established compatibility. Reference research must establish each model's faithful operation support or identify a disclosed modification ([model contract](../models/contract.md)).

## Scientific resource composition

Substrates and tasks compose independently provided contract instances and external resources under their own responsibilities (the SRC clauses above). Composition does not transfer ownership: a task may require a topology and an observation field without depending on the Dungeon or ObsField implementations; a substrate may use an external library without transferring its scientific generation policy to that library ([substrate contract](../substrates/contract.md), [data lifecycle](software-arch.md#data-lifecycle-and-resource-organization)).

## Scientific composition and responsibility allocation

Experiments select investigation activities. Scientific relationships are not execution order or software dependencies; the roles above apply.

Preparation, prediction, learning and evaluation are distinct information exchanges, not necessarily different processes. The following allocation refines this document's roles; it does not add a scientific role.

| Responsibility                    | Receives / returns                                                                                                 | May not do                                                                             |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------- |
| Producer or source adapter        | Declared inputs and generation or acquisition conditions → resource realization with interpretation and provenance | Assert downstream task applicability solely from producer validity                     |
| Task construction / applicability | Interpreted resources and task conditions → identified problem, permitted experience or query and separate truth   | Delegate scientific correctness to a model or expose construction truth by default     |
| Binding                           | Task-permitted projection, model-compatible state and phase → model-native inputs and prediction interpretation    | Repair scientific predictions, invent missing science or expose evaluator capabilities |
| Model computation                 | Declared inputs, parameters and permitted state → native prediction and declared state effects                     | Infer permission from physical availability of a tensor or callback                    |
| Learning execution                | Authorized supervision or objective and update scope → permitted updates and progress                              | Enable query-time feedback or redefine model update mathematics                        |
| Task evaluation                   | Submitted prediction and evaluator-only context → task judgments and measurements                                  | Feed privileged judgments into an independent query                                    |
| Experiment coordination           | Selected components, effective conditions and scoped results → execution record                                    | Override component scientific constraints for orchestration convenience                |

REQ-0002 visibility is purpose- and phase-specific: construction and evaluator visibility need not imply prediction visibility. Logical views need not be separately serialized; permitted information and reachable capabilities must remain reviewable. Isolation assumes cooperative components, not an adversarial security boundary.

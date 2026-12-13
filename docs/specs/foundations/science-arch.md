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

![Substrate information reaches the task; the binding connects task and model; mechanisms and learning contribute to model computation; the experiment coordinates the selected investigation.](../../assets/ehp-scientific-role-composition.svg)

_Figure 1. Selected scientific exchanges among the seven roles. Experiment coordination does not redefine their authority; arrows do not prescribe execution order or software dependencies._

Within this composition, a dataset organizes concrete instances of scientific contracts: environmental experience, problems and, where applicable, reference data ([artifact concepts](../contracts/core/artifacts.md), [data consumption](../execution/data/foundations.md)). Its organizational responsibility does not replace task ownership of problem meaning, supervision and evaluation. Supervised and reinforcement learning are alternative or complementary procedures operating over these problems and model outputs ([learning procedure](../learning/procedure.md)), subject to model compatibility and information restrictions.

A substrate's information has scientific meaning independently of a consuming task. Tasks may generate, acquire, convert, derive, or compose information under their problem definitions. Models and experiments may also produce reusable information. Performing a production operation does not by itself establish the substrate role.

**Definition — Scientific information and task interpretation:** Substrates describe scientific environments through shared contracts; tasks define computational problems using that information. Substrate guarantees shall remain independent of consuming tasks' objectives and interpretation rules. Tasks shall express required information through shared contracts rather than particular substrate implementations. A substrate need not know how a task will use its information, and a task need not know how conforming information was produced. Experiments shall select and configure compatible components and coordinate resource provision without redefining these scientific responsibilities. Contracts establish the meaning of the description; task interpretation shall preserve that meaning ([progressive refinement](governance.md#progressive-contract-refinement), [task responsibilities](../tasks/contract.md)).

External resources are supporting dependencies, not an additional scientific role. They may supply existing datasets, generation algorithms, simulation capabilities, scientific libraries or supplementary information. Both substrates and tasks may combine them with independently provided scientific contract instances while retaining responsibility for their outputs.

### Scientific resource composition

**Requirement — Scientific resource composition:** Substrates and tasks shall acquire, generate, transform and compose scientific information according to their respective scientific responsibilities. Components may combine independently provided scientific contract instances with external resources and supporting computational capabilities at any applicable production or preparation stage. The consuming component shall remain responsible for scientific interpretation, validity and applicable output guarantees. Task resource requirements shall be independent of specific substrate implementations; information available by other means shall not create an artificial substrate dependency. Retention and reuse follow [retention and explicit reuse](../contracts/core/artifacts.md#retention-and-explicit-reuse).

**Stable clauses:** `SRC.a` — producer/task responsibility for acquisition, generation, transformation and composition. `SRC.b` — consumer responsibility for interpretation, validity and output guarantees. `SRC.c` — task information requirements independent of producer implementation; no artificial substrate dependency.

The generalized functional relationships are

$$
A_S=\mathcal P_S(\mathcal R_S,\mathcal X_S,c_S,\xi_S),\qquad
D_T=\mathcal P_T(\mathcal R_T,\mathcal X_T,c_T,\xi_T).
$$

Here $\mathcal R$ denotes independently provided scientific resource instances, $\mathcal X$ external resources and capabilities, $c$ effective component configuration and $\xi$ applicable randomness. Component-owned $\mathcal P$ produces substrate information $A_S$ or acquires and constructs task dataset $D_T$. Either resource collection may be empty, subject to scientific requirements. These expressions prescribe no universal Python interface, resource container or execution pipeline.

For example, [Arena](../tasks/arena.md#resource-applicability) needs a spatial topology and a categorical observation field, not FlatWorld, Dungeon or ObsField as implementations. The resources may be generated independently, acquired externally or reused from a retained realization if their interpretation, compatibility and applicability can be established. Likewise, a substrate can use an external library without transferring its scientific generation policy to that library ([substrate contract](../substrates/contract.md), [data lifecycle](software-arch.md#data-lifecycle-and-resource-organization)).

**Definitions — Computation, adaptation and composition:** A computational mechanism is an independently meaningful capability with a defined scientific purpose, formulation and contract ([computational mechanism](../mechanisms/contract.md)). An adapter transforms or combines information to provide a compatible representation for a receiving capability. Adaptation is a responsibility within a composition, not an eighth scientific role or necessarily a distinct mechanism: for example, the same attention computation may serve retrieval, feature integration or adaptation where its contract applies. Computational composition selects, connects and coordinates capabilities under a scientific formulation. Models own internal composition; bindings own task–model correspondence ([model contract](../models/contract.md), [reuse decisions](../mechanisms/contract.md), [binding foundations](../execution/task-model/foundations.md)).

Three dimensions remain independent: **specification ownership** identifies who defines the scientific meaning; **software allocation** identifies where the capability is realized; **computational responsibility** identifies what the capability does in a composition. For example, the task defines an observation and when it is available; the binding maps its permitted representation; a mechanism may perform an independently defined transformation; the model defines how the result is used. The experiment selects compatible implementations, and software architecture allocates them. These responsibilities remain distinct even if a single function performs several of them.

Likewise, RCMM would own the meaning and permissions of a controller observation formed from working state and retrieval, even if an `ehp-research` adapter realized it using native projection and independently justified `ehp-sn` integration. This is illustrative; it does not select those inputs for MCFG-05.

### Scientific composition and responsibility allocation

Preparation, prediction, learning and evaluation are distinct information exchanges, not necessarily different processes. The following allocation refines the roles without adding a role or altering the [software allocation](software-arch.md).

| Responsibility                    | Receives / returns                                                                                                 | May not do                                                                             |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------------- |
| Producer or source adapter        | Declared inputs and generation or acquisition conditions → resource realization with interpretation and provenance | Assert downstream task applicability solely from producer validity                     |
| Task construction / applicability | Interpreted resources and task conditions → identified problem, permitted experience or query and separate truth   | Delegate scientific correctness to a model or expose construction truth by default     |
| Binding                           | Task-permitted projection, model-compatible state and phase → model-native inputs and prediction interpretation    | Repair scientific predictions, invent missing science or expose evaluator capabilities |
| Model computation                 | Declared inputs, parameters and permitted state → native prediction and declared state effects                     | Infer permission from physical availability of a tensor or callback                    |
| Learning execution                | Authorized supervision or objective and update scope → permitted updates and progress                              | Enable query-time feedback or redefine model update mathematics                        |
| Task evaluation                   | Submitted prediction and evaluator-only context → task judgments and measurements                                  | Feed privileged judgments into an independent query                                    |
| Experiment coordination           | Selected components, effective conditions and scoped results → execution record                                    | Override component scientific constraints for orchestration convenience                |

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

Consumers check operation compatibility; producer validity and conformance do not establish task applicability. Distinguish five questions: can the referenced definitions and identities be resolved and interpreted? Does the artifact conform within the checked scope? Did the producer meet its own guarantees? Is the information compatible with the intended operation? Is it applicable to the task's scientific problem? The [assessment responsibilities](../contracts/core/conformance.md#assessment-responsibilities) and [outcome semantics](../contracts/core/conformance.md#assessment-outcomes) belong to the information contract. Unresolved evidence is not a pass and should not be confused with a demonstrated failure.

![Five distinct assessment questions share a context. Same local labels across domains require justified correspondence.](../../assets/ehp-interoperability-judgments.svg)

_Figure 2. Interpretation, conformance, producer validity, operational compatibility and task applicability are distinct context-dependent judgments, not stages of a required validation pipeline._

**Requirement — Scientific applicability:** Consuming tasks shall determine the applicability of supplied scientific information from its declared identities, interpretation, and relevant scientific properties. Matching labels, shapes, or file formats alone shall not establish compatibility.

**Stable clauses:** `REQ-0001.a` — scientific applicability from declared identities, interpretation and properties. `REQ-0001.b` — no compatibility inference from labels, shapes or formats alone.

**Requirement — Configurable computational composition (Proposed):** Scientific components shall compose independently defined capabilities through compatible scientific contracts. Where supported by the owning formulation, configuration may select, parameterize and compose alternative mechanisms and adapters. A connection need not contain an adapter, and not every mechanism or connection must be configurable. Fixed or trainable, stateless or stateful adaptations shall make their inputs, computational contribution, state effects and learning behavior identifiable. Composition shall preserve required meanings, information permissions, lifecycle conditions and claimed reference fidelity ([configuration architecture](config.md), [reuse decisions](../mechanisms/contract.md)).

The source qualifier _Proposed_ is retained here and is not one of the project maturity classifications defined by [decision maturity](governance.md#decision-maturity).

### Compatibility at a scientific boundary

In [contract reasoning](https://www.eiffel.org/doc/eiffel/I2E-_Design_by_Contract_and_Assertions), let $(y,s')=f(x,s;c)$ denote input $x$, relevant state $s$, context $c$, result $y$ and resulting state $s'$. If the preconditions $P_f(x,s,c)$ hold and the operation completes successfully, its postconditions $Q_f(x,s,c,y,s')$ must hold. In a composition $f$ followed by $g$, the guarantees of $f$ and the established context together must establish $g$'s applicable preconditions. Relevant dimensions can include representation, identity and meaning, timing, preserved invariants, lifecycle, information permissions, learning effects and claimed reference fidelity. This reasoning prescribes neither a framework nor successful termination.

For example, a topology on $D_A=\{a,b,c\}$ and an observation field on $D_B=\{a,b,c\}$ may have identical local labels but refer to different scientific entities. A justified [correspondence](../contracts/core/correspondence.md#correspondence-semantics) $m$ from positions in $D_A$ to positions in $D_B$ permits interpreting the field as $o_A(v)=o_B(m(v))$ where $m$ is defined and preserves the required meaning. If $m(c)$ is undefined, a task requiring observations at all three positions cannot establish applicability. Even a total correspondence does not prove equivalence of connectivity, observation meaning or experimental conditions. Similarly, a cyclic graph can conform to a directed-graph contract while being incompatible with a DAG-only operation; that rejection does not invalidate the graph itself.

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

### Prediction integrity

Write $\operatorname{Allow}_T(i,r,p,u,t,c)$ for whether task $T$ authorizes use of information $i$ (including derived forms) by recipient $r$, in phase $p$, for purpose $u$, at scientific event or prediction instant $t$, and under task and learning conditions $c$. This explains REQ-0002; it is not a permissions API. Logical views need not be separately serialized; the allowed information and reachable capabilities must remain reviewable.

![An authorized projection reaches the model; the interpreted prediction and separately withheld truth meet only at task evaluation, without feedback to independent prediction.](../../assets/ehp-prediction-information-boundary.svg)

_Figure 3. Prediction receives an authorized view; evaluation uses withheld truth separately and learning uses supervision only as permitted by the declared protocol._

For a particular invocation, let $\mathcal C$ be the complete task context and $V=\pi(\mathcal C)$ its authorized prediction view. With permitted parameters $\theta$, retained and working state $S$ and randomness $\xi$, an illustrative decomposition is

$$
\hat y=F_\theta(V,S,\xi),\qquad e=E_T(B(\hat y),Z).
$$

The binding's interpretation $B$ preserves the model prediction rather than repairing it; the task evaluator $E_T$ uses separately withheld reference information $Z$. In a paired-context check, hold the authorized view (including derived information), permitted state, parameters and randomness fixed across admissible contexts. Varying evaluator-only information must not influence the prediction through a prohibited path. For nondeterministic execution use an appropriately controlled comparison; matching individual outcomes is not proof of isolation. If no valid pair exists, inspect or instrument the permitted interfaces rather than fabricate an inadmissible context. This is not a claim of statistical independence: authorized evidence can legitimately predict withheld truth.

For [Arena](../tasks/arena.md#temporal-protocol), consider $O_0,A_0,O_1,A_1,O_2$. At the prediction associated with $A_0$, the model may use the permitted history through $O_0$ and $A_0$, but not $O_1$. Only after that prediction may $O_1$ be used as authorized supervision or later experience. Batch boundaries do not change scientific time. The distinction resembles [training and evaluation leakage prevention](https://scikit-learn.org/stable/common_pitfalls.html), without precluding task-authorized acquisition.

Check model-facing records, preprocessing and transformations, closures and callbacks, reachable task or evaluator methods, auxiliary losses, persistent buffers and caches, evaluation logging and feedback, and information carried over from prior queries. Colocation grants no permission, and removing one input or freezing parameters does not rule out these pathways. For example, [RouteBind](../tasks/routebind.md) can provide authorized indirect supervision without exposing the hidden DAG at prediction. During independent [Prospect](../tasks/prospect.md) reasoning, the true semantic graph, privileged physical endpoint, oracle reward or halting and environment stepping remain inaccessible. Concrete checks belong to the [binding](../execution/task-model/foundations.md), [data consumption](../execution/data/foundations.md), task and learning owners. A violation of the access regime is not an ordinary incorrect prediction.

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

**Definition — State separation:** For a candidate computation, write $\mathcal S_k=(\theta_k,M_k,h_k)$, where $k\in\mathbb N_0$ indexes internal reasoning steps, $\theta_k$ denotes learned computational parameters, $M_k$ acquired environmental memory and $h_k$ transient reasoning or working state. This is a functional accounting, not necessarily physically disjoint storage or a complete checkpoint. Every persistent encoding of environmental knowledge must be accounted for, including parameters, recurrent buffers and caches; assigning an encoding to $h_k$ does not exempt it from retention restrictions.

An illustrative realization of independent queries fixes the permitted pre-query knowledge and parameters while allowing working computation:

$$
M_k=M_0,\qquad \theta_k=\theta_0,\qquad
h_{k+1}=F_{\theta_0}(h_k,M_0,q),\qquad
\hat y_k=D_{\theta_0}(h_k).
$$

Here $q$ is the task-authorized query context, $F$ updates the working state from compatible arguments, and $D$ decodes a candidate solution. Initialize $h_0$ only from declared permitted conditions. In initial [Prospect](../tasks/prospect.md), the start is grounded in the compatible acquisition endpoint; the evaluator does not supply a privileged physical position. The semantic goal is fixed and learned through authorized experience, not supplied as an arbitrary external goal.

![Compatible endpoint parameters, memory and grounding supply permitted reads to evolving working states; a candidate is decoded and the next independent query reinitializes working state.](../../assets/ehp-knowledge-preserving-reasoning.svg)

_Figure 4. Illustrative independent query: retained endpoint knowledge stays fixed while working computation evolves. The figure does not prescribe a rollout or step count._

Fixing $M$ and $\theta$ is sufficient only if every other protected encoding is accounted for. Let $K(\mathcal S)$ denote all protected environmental knowledge, including retained grounding and any protected buffers or caches. For every permitted reasoning transition $U$, preservation means

$$
K(U(\mathcal S_k,q))=K(\mathcal S_k).
$$

If the condition holds at each transition, then $K(\mathcal S_k)=K(\mathcal S_0)$ for every reasoning step by induction. Equality refers to the declared preservation semantics, not an architecture-wide tolerance. Preserved grounding does not prevent a transient estimate of position from changing. Fixed parameters illustrate one regime; knowledge-preserving training rollouts do not prohibit separately authorized updates. Evidence sufficiency, knowledge preservation and reasoning competence are distinct assessments: preservation alone proves neither sufficient evidence nor a correct prediction or faithful reference realization.

**Knowledge classes:** **generalizable** — reusable relationships; **environment-specific** — acquired realization-specific associations; **query-derived** — conclusions for the current problem. Content, origin and representation are distinct: parameters need not contain all generalizable knowledge, nor associative matrices all environment-specific knowledge. Removing one representation does not establish complete removal of a knowledge class. Memory operations and compatibility belong to [models](../models/contract.md) and [mechanisms](../mechanisms/memory/foundations.md); attribution and intervention controls belong to [scientific evaluation](../experiments/evaluation/methodology.md).

### Knowledge representation and use

Knowledge representation and use are assessed along the three dimensions above: what was acquired (origin and evidence), how it is retained (representation and encoding), and how it is applied (retrieval and inference). A retained representation is scientifically usable only together with the interpretation context and guarantees established by its contract. Parametric knowledge and episodic or associative memory are alternative encodings, not interchangeable by name; equivalence requires an explicit scientific argument.

## Computational lifecycle and state effects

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

Not every mechanism supports every operation. An unsupported operation or failed compatibility precondition leaves that composition unsupported; it shall not silently approximate the requested intervention. Recommended explicit state inputs and outputs do not impose a universal software interface. Mechanisms shall declare consequential side effects; models coordinate them and experiments record relevant interventions under [REQ-0005](../experiments/reproducibility.md#scientific-traceability). The phase and update conditions follow [REQ-0008](../learning/procedure.md#learning-contract).

The same state accounting applies to adapters, including state or caches introduced by otherwise native operations. A parameter freeze does not freeze adapter buffers, recurrent state or retained scientific information; the owning composition shall separately declare permitted effects and reset or restoration boundaries.

**Stable clauses:** `Computational state effects.a` — semantic dimensions and information-based permissions. `Computational state effects.b` — scoped operation effects, preservation and side effects. `Computational state effects.c` — unsupported-operation and compatibility disposition.

Read-only does not imply non-differentiable. For an illustrative retrieval $r=Mv$, with $M\in\mathbb R^{d\times n}$, $v\in\mathbb R^n$ and $r\in\mathbb R^d$, a scalar loss $L$ gives $\nabla_v L=M^\top\nabla_r L$. A training rollout can learn how to construct queries without writing to memory during retrieval. If a later authorized parameter update changes how the memory is interpreted, the owner must establish compatibility before reusing it.

Disabling admission or optimization does not imply preservation. In the illustrative update $M_{k+1}=\lambda M_k+\eta uv^\top$, setting $\eta=0$ still leaves decay when $\lambda=0.9$ and $M_k\ne0$: after ten steps the memory has about $34.9\%$ of its initial magnitude. The example is not a selected update law. Define freezing by the effects prohibited, not by an implementation flag. For example, [PyTorch gradient modes and module evaluation mode](https://docs.pytorch.org/docs/stable/notes/autograd.html) are not general write guards, and a [detached tensor](https://docs.pytorch.org/docs/stable/generated/torch.Tensor.detach.html) shares storage rather than creating an independent snapshot.

## Controlled memory interventions

**Requirement — Controlled memory interventions:** Where a model or reusable memory mechanism offers freezing, exchange, reset, modification, duplication, restoration or consolidation, the scientific conditions and effects of the operation shall be declared. An intervention shall obey the task's phase permissions and the model's scientific semantics, and its affected state and interpretation shall be recorded as a run condition under [REQ-0005](../experiments/reproducibility.md#scientific-traceability). These are investigable capabilities, not mandatory operations on every memory representation. Experimental controls belong to [scientific evaluation](../experiments/evaluation/methodology.md); acquisition and consolidation update permissions belong to [learning execution](../learning/execution.md).

**Stable clauses:** `Controlled memory interventions.a` — declared conditions and effects. `Controlled memory interventions.b` — task and model permission compliance. `Controlled memory interventions.c` — recorded affected state and interpretation.

Initial Prospect carries compatible endpoint parameters, memory and positional grounding together ([Prospect](../tasks/prospect.md)). Positional and structural working rollout permits no environmental-memory writes. Mixing a historical position with later memory is outside this regime; restoration needs separately established compatibility. Reference research must establish each model's faithful operation support or identify a disclosed modification ([model contract](../models/contract.md)).

Assessment of a proposed intervention checks the scope and evidence of the claimed effect, the compatibility of the information and interpreting state, and the task permissions. A same-shaped snapshot interpreted under incompatible parameters is not a valid restore; carrying working state or feedback across independent queries is not a valid reset. See [computational lifecycle and state effects](#computational-lifecycle-and-state-effects) for operation semantics.

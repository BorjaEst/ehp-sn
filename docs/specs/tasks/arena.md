# Arena

**Specification ID:** `tasks.arena`  
**Depth:** D2 logical and scientific definition.

## Scientific definition

Arena is a concrete, configuration-driven scientific task in `ehp-research` for constructing sequential spatial-experience datasets from compatible substrate contract instances. It investigates observation prediction, relational-memory acquisition, structural representation and generalization under controlled exploration. It owns trajectory generation and its statistical properties, observation semantics, episode construction, prediction targets and evaluation conditions. The consuming model does not control environmental exploration in the initial formulation. Shared spatial and sequential experience contracts, and justified generic dataset and validation infrastructure, belong in `ehp-sn`; concrete Arena policies, construction and task–model bindings belong in `ehp-research`.

The movement-and-sensory-prediction paradigm is grounded in Whittington et al. (2020) and Whittington, Warren, and Behrens (2022, Sections 3–5). Arena is an EHP task definition, not an adopted published benchmark. Its initial scientific objectives are sensory and spatial generalization: transfer of acquired structural knowledge across declared environmental or sensory realizations, rather than memorization of one sensory arrangement. Experimental novelty declarations follow [generalization and exposure](../experiments/evaluation/generalization-exposure.md).

**Definition — Initial Arena (Selected):**

| Property               | Selected behavior                                                                                        |
| ---------------------- | -------------------------------------------------------------------------------------------------------- |
| Spatial domains        | Four-connected rectangular and six-connected hexagonal grids                                             |
| Boundaries             | Finite and non-periodic                                                                                  |
| Environmental dynamics | Static topology and observation assignments within each realization                                      |
| Movement               | Deterministic directional movement; only topology-permitted movements are available                      |
| Blocked actions        | Excluded from generated trajectories                                                                     |
| Observation            | Total, single-valued categorical assignment at the resulting position                                    |
| Exploration            | Task-generated; explicit uniform random walk selection only                                              |
| Objective              | Subsequent categorical observation prediction; reward not required                                       |
| Execution              | Dataset-based; no interactive environment, learned exploration policy or reinforcement learning required |

## Information inputs and outputs

Arena consumes applicable [PositionDomain](../contracts/resources/position-domain.md), [SpatialTopology](../contracts/resources/topology.md), [ObservationVocabulary](../contracts/resources/obs-vocab.md) and [CategoricalObservationField](../contracts/resources/obs-field.md) instances with established cross-resource correspondence. It outputs an `EpisodicExperienceDataset` with its scientific context and an evaluation specification. Substrates supply topology and observation assignments; Arena does not own their generation.

**Requirement — Arena resource applicability:** Arena shall consume applicable `PositionDomain`, `SpatialTopology`, `ObservationVocabulary` and `CategoricalObservationField` instances with established cross-resource correspondence. Substrates supply topology and observation assignments; Arena shall not own their generation. Arena shall independently assess task applicability: a valid topology need not satisfy the selected Arena protocol. It shall reject incompatible topology or field domains unless valid correspondence is established.

**Stable clauses:** `Arena resource applicability.a` — applicable resources and correspondence. `Arena resource applicability.b` — no substrate generation ownership. `Arena resource applicability.c` — independent applicability and rejection.

Let $G=(V,E)$ describe supplied permitted spatial connectivity and $o:V\to\mathcal O$ the categorical field. With deterministic directional transition $T$,

$$
\mathcal A(s)=\{a:T(s,a)\text{ is defined and permitted}\},\qquad
S_{t+1}=T(S_t,A_t),\qquad O_t=o(S_t).
$$

These resources suffice to generate the initial environmental process directly; a separately instantiated simulation environment is unnecessary. Stochasticity comes from the generation policy, initial-position distribution and substrate realization, rather than the initial transition dynamics.

## Resource applicability

**Definition — Arena initial-position eligibility (Selected):** For positive-length trajectories, let $V_{\mathrm{eligible}}=\{s\in V:|\mathcal A(s)|>0\}$. Independent trajectories shall start uniformly on this set, $\Pr(S_0=s)=1/|V_{\mathrm{eligible}}|$ for eligible $s$. If it is empty, the requested positive-length experience is inapplicable; this does not invalidate the topology. A continuing trajectory instead starts at its preceding endpoint. Any zero-movement record regime must declare its initial-position conditions separately; no empty-set uniform law is inferred.

Arena applicability is independent of producer: compatible resources may be generated, loaded from retained artifacts or supplied by another conforming producer. Grid family and dimensions, vocabulary production and size, and observation assignment distribution remain substrate-owned; Arena selects none of them through its generation controls.

## Trajectory generation

Let $H_t^{\mathrm{gen}}$ denote relevant generation history. In general,

$$
A_t\sim\pi_{\mathrm{gen}}(\cdot\mid S_t,H_t^{\mathrm{gen}}).
$$

Generation may use privileged physical positions and visitation history without making them model inputs. This history is distinct from the permitted model history used for prediction.

The selected initial simple random walk samples uniformly among available movements, wherever $|\mathcal A(s)|>0$:

$$
\pi_{\mathrm{gen}}(a\mid s)=
\begin{cases}
1/|\mathcal A(s)| & a\in\mathcal A(s),\\
0 & \text{otherwise}.
\end{cases}
$$

Uniform action selection does not guarantee uniform spatial coverage. Policy conformance includes its declared statistical properties; a single sampled trajectory cannot establish agreement with a probability distribution.

**Requirement — Arena generation policy:** Arena shall generate trajectories using an explicitly declared, validated policy and configuration, independently of the consuming model's learned policy or learning procedure.

## Trajectory-generation policy

| Alternative policy            | Candidate scientific condition                                         |
| ----------------------------- | ---------------------------------------------------------------------- |
| Persistent random walk        | Configurable directional persistence; reference-reproduction candidate |
| Non-backtracking random walk  | Avoid immediate reversal when alternatives exist                       |
| Coverage-directed exploration | Prefer underexplored positions or transitions                          |
| Goal-directed exploration     | Generate trajectories towards selected destinations                    |

These alternatives are candidates, not supported configuration variants of the initial profile. They may change the experience distribution while preserving Arena's prediction problem and output contracts, and shall be introduced according to scientific requirements, including faithful TEM/TEM-t reproduction. Each requires an independently established scientific definition and logical configuration contract before adoption, including precise distributions, coefficients, initialization, fallback and relevant cross-episode history conditions. A persistence coefficient alone does not establish a reference-reproduction distribution.

## Temporal protocol

**Requirement — Arena canonical time (Selected):** Arena shall preserve $S_t,A_t\to S_{t+1},O_{t+1}$, with reward $R_{t+1}$ where defined. Initial and subsequent observations shall remain distinct. Offline episodes and any later interactive experience shall preserve this scientific time relation; models shall receive only information permitted at the prediction instant.

**Stable clauses:** `Arena canonical time.a` — canonical transition timing. `Arena canonical time.b` — prediction-instant access.

The convention follows Sutton and Barto (2018, Chapter 3) and is illustrated by Gymnasium's reset and step semantics: reset supplies an initial observation; step takes an action and returns a subsequent observation and transition feedback. It selects task indexing, not Gymnasium adoption, a reward function, a Markov assumption on observations or an interactive requirement. Here $S_t$ is task and reference state, not permission to expose physical state to the model.

For the selected next-observation prediction objective,

$$
\hat O_{t+1}=f_\theta(H_t,A_t),
$$

where $H_t$ contains only the task-permitted model history through $t$. $O_{t+1}$ shall be withheld until its prediction is made and may subsequently serve as a target or later experience according to the declared protocol. A reference using another indexing convention needs a justified task–model mapping preserving its defining computation.

**Requirement — Arena complete experience:** An episode of $N$ movements shall preserve

$$
e=(O_0,A_0,O_1,\ldots,A_{N-1},O_N).
$$

It has $N+1$ positions and observations, $N$ actions and transitions and $N$ prediction targets. The final resulting observation remains a target; no extra movement or prediction is created beyond the declared trajectory. Missing a subsequent observation for an executed transition is incomplete experience and shall be rejected.

Arena shall construct and validate instances of shared episodic experience contracts ([episodic experience dataset](../contracts/task/episode-dataset.md), [episodic consumption](../execution/data/episodic.md)). Their guarantees preserve independent scientific consumption without selecting a storage layout or universal class hierarchy.

| Retained information                           | Scientific purpose and visibility                                                                  |
| ---------------------------------------------- | -------------------------------------------------------------------------------------------------- |
| Environment-realization and episode identities | Establish correspondence and trajectory identity; visibility protocol-dependent                    |
| Temporal ordering                              | Establish sequence semantics; exposed only within the permitted history                            |
| Position sequence                              | Establish actual progression; privileged                                                           |
| Observation sequence                           | Categorical sensory experience; temporally restricted                                              |
| Action sequence                                | Movement information; temporally restricted, including future actions and availability information |
| Prediction targets                             | Learning and evaluation; available after prediction or through authorized supervision              |
| Episode boundaries and boundary reasons        | Distinguish completion, termination and truncation; visible as required                            |
| Generation context                             | Interpretation and provenance; not required as model input                                         |

Targets may be derived from the observation sequence rather than duplicated in storage. Revisit truth may likewise be derived from privileged positions.

## Episode lifecycle

**Requirement — Arena episode and state boundaries:** Each Arena protocol shall declare episode boundaries, termination versus truncation, environment changes and associated state permissions. End of experience, change of environmental realization, working-state reset, episodic-memory reset and parameter reset shall remain distinct events. Their coincidence shall require an explicit task and model protocol; an episode boundary shall not implicitly erase every kind of state. Model-native reset and learning semantics remain model-owned.

**Stable clauses:** `Arena episode and state boundaries.a` — declared episode and environment boundary conditions. `Arena episode and state boundaries.b` — distinct state-reset events with explicit coincidence.

Episode completion means the end of the declared trajectory. The initial formulation requires no intrinsic environmental terminal condition. Truncation denotes an externally imposed experience or execution limit: a random walk stopped at a movement budget may be truncated when its process could continue. Merely reaching the end of a stored record does not establish environmental termination. Completion of a declared trajectory and interruption of its underlying continuing process describe different aspects and must retain their declared meanings; the final executed transition remains valid in either case. This follows Gymnasium's termination and truncation distinction without adopting its interface.

**Requirement — Initial Arena boundaries (Selected):** Reaching the movement budget shall complete the record and retain its final resulting observation as a prediction target. If no permitted movement is available, trajectory generation shall end with that boundary reason and retain all completed transitions, without fabricating a blocked-action transition. External interruption shall be recorded separately from completed movements. Changing environment shall establish new realization correspondence and compatible model-state initialization. In an undirected regular grid, a valid move cannot arrive at an isolated position; the no-movement rule also governs supported extensions. Unfinished requested length shall remain visible rather than being silently represented as a full-budget record.

**Definition — Arena lifecycle dimensions (Selected):** Spatial continuity, acquired-memory continuity, recurrent-state continuity and parameter continuity are independent. Experiments coordinate them under model-native scientific semantics; memory lifecycle is not implicitly a trajectory-generation parameter.

| Event                                                  | Spatial trajectory               | Acquired memory                                                              | Learned parameters                    |
| ------------------------------------------------------ | -------------------------------- | ---------------------------------------------------------------------------- | ------------------------------------- |
| Continuing episode in the same environment             | Continue from preceding endpoint | Preserve according to the model protocol                                     | Preserve                              |
| Independent trajectory in the same environment         | Sample a new eligible start      | Preserve or reset as declared for the investigation                          | Preserve                              |
| New environmental realization                          | Initialize position              | Reset or explicitly replace with compatible memory                           | Preserve by default                   |
| Controlled removal or retrieval-disabling intervention | As declared                      | Remove associations or disable retrieval as separately identified operations | Preserve for an isolated intervention |
| Independent training run                               | Reinitialize                     | Initialize                                                                   | Initialize                            |

Each event must also establish compatible recurrent and positional initialization. Randomly moving the physical start while retaining an incompatible latent positional state violates continuity. Reference-specific reset mappings remain scientific-research and binding obligations; the lifecycle rules above do not authorize changing a defining reference computation. Retained datasets remain consumable without regeneration.

## Information availability

Arena's temporal and boundary semantics constrain which information is available at prediction time. Revisit truth, grouping membership, positions and future actions remain evaluator-side unless explicitly permitted. The initial objective requires no reward, and the experiment may select feedback controls only within task-permitted access ([information access](../foundations/science-arch.md#information-access)).

## Solution semantics

For categorical predictions, initial correctness is $C_t=\mathbb 1[\hat O_{t+1}=O_{t+1}]$. Probability-distribution outputs may use predictive losses and additional metrics according to the model formulation and learning procedure.

**Requirement — Arena evaluation conditions:** Arena shall own prediction correctness and scientific grouping, supporting experienced versus unexperienced target positions, experienced versus unexperienced directed transitions, new observation assignments and new compatible spatial realizations. Applicable memory investigations shall additionally support removal, restoration and compatible replacement under the model's declared operations. Experiments select controls and metrics within these semantics. Revisit truth shall not become model input merely because it selects an evaluation group.

**Stable clauses:** `Arena evaluation conditions.a` — task-owned correctness and grouping. `Arena evaluation conditions.b` — applicable memory interventions. `Arena evaluation conditions.c` — no privileged grouping input.

**Definition — Arena cross-episode history (Selected):** For memory-based evaluation, applicable history includes all relevant authorized experience across episodes in the declared environmental continuity scope. Let $\mathcal I_t$ index prior observed positions through the current position, and $\mathcal J_t$ index completed movements strictly before the transition being evaluated. Only within-trajectory movements belong to $\mathcal J_t$; resampling a start creates no movement edge. The grouping definitions are

$$
V_t^{\mathrm{seen}}=\{S_i:i\in\mathcal I_t\},\qquad
E_t^{\mathrm{seen}}=\{(S_i,S_{i+1}):i\in\mathcal J_t\}.
$$

The target is a revisit when $S_{t+1}\in V_t^{\mathrm{seen}}$; the directed transition is previously experienced when $(S_t,S_{t+1})\in E_t^{\mathrm{seen}}$. The evaluated transition contributes neither its resulting target position nor its edge to its own prior-history classification. Within one uninterrupted episode these sets reduce to $\{S_0,\ldots,S_t\}$ and $\{(S_i,S_{i+1}):0\le i<t\}$. Evaluation shall distinguish cumulative environmental exposure from experience supplied since the most recent memory reset or retrieval-disabling intervention. Removing memory does not erase prior exposure. Environmental changes delimit the scope unless justified correspondence supports a declared cross-realization comparison. History membership is evaluator-side information, not an additional model input.

### Construction, provenance and verification

The experiment selects presets, coordinates validation and resource resolution, and resolves retained resources or explicitly requests new generation. Arena receives resolved settings and compatible resources, samples trajectories, extracts observations, constructs episodes, validates the dataset and retains contract instances. Model execution then loads the dataset through the applicable binding and learning procedure. An existing compatible dataset shall be consumable without regeneration; generation and consumption remain distinct. The investigation record retains effective settings, artifact identities, results and reproduction conditions.

**Requirement — Arena generation context:** A dataset shall retain or reference its realization identity, applicable contract definitions, spatial and observation-field realization identities, effective Arena configuration, movement policy and coefficients, randomness conditions, and episode boundaries, budgets and continuity conditions. A TOML filename alone is insufficient because its contents may change. A seed alone is insufficient without the generation procedure and applicable randomness conditions. Exact metadata schemas and persistence mechanisms remain later design work.

Arena's generation policy produces environmental experience; the model predicts or makes cognitive decisions from permitted experience, and a compatible learning procedure updates model behavior. Arena's initial objective requires no reinforcement learning. The general sequential experience contract can subsequently support Prospect acquisition followed by prospective queries and authorized learning feedback, including route-construction or internal-control learning, without transferring dataset-generation ownership to the learner or requiring interactive physical navigation.

**Verification obligations — independent of successful TEM/TEM-t training:**

| Scenario                                                          | Expected behavior                                                                                                |
| ----------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Incompatible topology or field domains                            | Reject applicability unless valid correspondence is established.                                                 |
| Movement outside supplied connectivity                            | Reject trajectory.                                                                                               |
| Observation differs from field assignment                         | Reject experience.                                                                                               |
| Executed transition lacks subsequent observation                  | Reject incomplete experience.                                                                                    |
| Target exposed before prediction                                  | Detect information-access violation.                                                                             |
| Final transition has a subsequent observation                     | Retain its prediction target.                                                                                    |
| Configured movement budget reached                                | Preserve declared completion and truncation semantics and final transition.                                      |
| Candidate alternative policy selected in the initial profile      | Reject configuration; future adoption requires its scientific definition and logical configuration contract.     |
| Unsupported policy or invalid coefficient                         | Reject configuration.                                                                                            |
| Positive movement length with no eligible start                   | Reject task applicability without declaring the topology invalid.                                                |
| No permitted movement at a supported extension's current position | End with that boundary reason; retain completed transitions and invent no blocked movement.                      |
| Independent trajectory resamples a start                          | Establish compatible model grounding; create no fictitious transition between trajectories.                      |
| Same-environment episode follows a memory reset                   | Report cumulative exposure separately from since-reset experience; a reset does not erase historical exposure.   |
| Environmental realization changes                                 | Reset or replace acquired memory compatibly and initialize applicable state; preserve parameters by default.     |
| Same dataset consumed by TEM and TEM-t                            | Preserve experience semantics through each binding.                                                              |
| Episode ends without an authorized memory reset                   | Preserve applicable retained knowledge.                                                                          |
| Existing compatible dataset supplied                              | Permit consumption without regeneration.                                                                         |
| Package independently installed                                   | Execute with explicitly supplied resources and configuration.                                                    |
| Declared statistical policy assessed                              | Assess sampling properties across adequate samples; do not infer distributional conformance from one trajectory. |

A discriminating feasibility probe uses a short trajectory with a revisit and distinguishable consecutive observations. Review which observation is available when each prediction is made, which action drives the corresponding state transition, and whether declared resets prevent unintended carryover while preserving authorized memory. It must detect a one-step shift, a target passed as a current input and conflation of episode end with environmental-memory or parameter reset. A successful probe supports only the scoped binding case; it does not demonstrate TEM fidelity, generalization or reproduction.

## Logical configuration contract

**Selected — Initial Arena configuration:** The following decisions resolve the initial profile under the [component configuration contract](../foundations/config.md#component-configuration-contract). Arena consumes independently supplied scientific resources, assesses applicability, generates trajectories and constructs and validates an `EpisodicExperienceDataset` with scientific context and evaluation specification. It neither generates spatial topologies nor observation fields.

| Logical parameter or setting | Domain / units                                                   | Presence and default                    | Conditions and meaning                                                                                                                                                                       |
| ---------------------------- | ---------------------------------------------------------------- | --------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Episode count, $B$           | Positive integer; episodes                                       | Required explicit value; no default     | Requested number of episodes in the supplied environmental realization. No arbitrary scientific upper bound.                                                                                 |
| Movement budget, $N$         | Positive integer; movements per episode                          | Required explicit value; no default     | Requested budget for each episode, not a guarantee of full completion. Zero-movement episodes are not a supported requested regime.                                                          |
| Spatial continuity           | Boolean                                                          | Required explicit selection; no default | False: independently sample each episode's eligible start. True: first episode samples an eligible start; subsequent episodes in the same realization inherit the preceding actual endpoint. |
| Initial-position policy      | Uniform over eligible positions                                  | Fixed; not selectable                   | Applies to the first episode and every independent episode; continuing starts are inherited, not resampled.                                                                                  |
| Trajectory-generation policy | Uniform random walk                                              | Required explicit selection; no default | Sole initial supported policy; uniform over available actions, not visited positions.                                                                                                        |
| Policy-specific coefficients | None for uniform random walk                                     | Not applicable; omit                    | Coefficients and other policy-specific controls are unsupported in the initial profile. Future policies require their own domains, activation and omission semantics before adoption.        |
| Generation randomness        | Valid supplied random source applicable to stochastic generation | Required; no implicit source            | Experiment-coordinated randomness covers initial-position and action sampling; effective conditions are retained. Concrete source and stream interfaces remain later design.                 |

There are four explicitly selectable Arena parameters, together with externally coordinated randomness. Neither Boolean values nor a single supported policy are inferred from omission. Numeric strings, fractional counts and Boolean substitutes for counts do not establish positive-integer values; concrete representation and coercion rules remain detailed design. Computational capacity limits must be identified separately from the scientific domain, not silently clamp requested values or introduce scientific upper bounds.

**Continuity and actual length:** Continuation uses the endpoint after the preceding episode's actual completed movements, not its requested budget. Environmental changes require new realization correspondence and initial-position selection; continuity does not bridge unrelated realizations. It controls spatial starts only, not acquired memory, recurrent state or parameters. An episode is not a training epoch: a retained dataset may be replayed without generating new experience. Under full-budget completion, $B$ episodes contain $B(N+1)$ recorded position and observation occurrences, $BN$ actions and $BN$ prediction targets; these are occurrences, not unique entities. The shared boundary observation of continuing segments is recorded in each applicable episode without creating an extra movement or target. Partial generation retains actual lengths and boundary reasons. Excluding requested zero-movement episodes does not authorize discarding completed transitions, fabricating movements or treating an interrupted initial observation as a completed positive-budget episode.

**Fixed scientific settings:** The initial profile retains four-connected rectangular and six-connected hexagonal grids, finite non-periodic boundaries, static topology and field within each realization, deterministic movement, excluded blocked actions and total single-valued categorical observations. Subsequent-observation prediction, canonical timing, a target for every completed movement including the last, dataset-first execution, no initial reward requirement and Arena-owned exploration independent of the model remain fixed. No blocked-action strategy, boundary override, directional weighting or model-controlled exploration switch is supported.

| Supplied resource / relationship | Arena applicability obligation                                                                                                                              |
| -------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `PositionDomain`                 | Finite domain compatible with the selected initial spatial family.                                                                                          |
| `SpatialTopology`                | Applicable directional grid connectivity and deterministic transitions with the fixed boundary and movement properties.                                     |
| `ObservationVocabulary`          | Interpretable categorical vocabulary under the common contract.                                                                                             |
| `CategoricalObservationField`    | Total, single-valued categorical assignment over applicable positions.                                                                                      |
| Resource correspondence          | Identical or explicitly corresponding domains and vocabularies; matching local labels alone is insufficient.                                                |
| Initial-position eligibility     | At least one position with a permitted movement. A valid singleton without movement is inapplicable to this positive-budget task, not an invalid substrate. |

Applicability is independent of producer. Grid family and dimensions, vocabulary production and size, and observation assignment distribution remain substrate-owned. Randomness coordination belongs to the experiment and applicable component. Model, binding and protocol owners retain memory reset and recurrent initialization; learning owners retain batch size, optimizer, learning rate and epochs. Experiments own partitions and generalization selections subject to Arena's timing, exposure and evaluation semantics.

| Validation layer / condition                                                                                                                   | Required disposition                                                                                                                                   |
| ---------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Configuration: missing count, budget, continuity, policy or applicable random source                                                           | Reject before dependent generation; identify the missing setting.                                                                                      |
| Configuration: nonpositive or noninteger count or budget, non-Boolean continuity, unknown policy or invalid random source                      | Reject configuration; no implicit substitution.                                                                                                        |
| Configuration: coefficients for uniform random walk, inactive or unknown settings or attempted fixed-setting override                          | Reject unsupported parameter or combination.                                                                                                           |
| Applicability: unsupported family, incompatible resources or correspondence, or no eligible initial position                                   | Reject task applicability without conflating this with substrate validity.                                                                             |
| Dataset conformance: movement outside connectivity, observation inconsistent with field or executed movement lacking its resulting observation | Reject generated experience; do not repair by inventing scientific content.                                                                            |
| Generation boundary: no permitted movement                                                                                                     | End trajectory with that reason; preserve completed transitions and actual length.                                                                     |
| Generation boundary: external interruption                                                                                                     | Preserve completed transitions and record incomplete generation separately from budget completion, including any unfulfilled episode count or budgets. |

Configuration rejection, task-applicability rejection and dataset-conformance rejection are distinct from valid partial experience with declared boundaries. Effective resource identities and correspondence, all four selected values, fixed policy and profile, absence of coefficients, applicable randomness and procedure conditions, and actual episode lengths and boundaries shall be retained or referenced. A seed or mutable preset filename alone is insufficient; no concrete metadata envelope is selected.

| Decision | Accepted initial disposition                                                                                         |
| -------- | -------------------------------------------------------------------------------------------------------------------- |
| AR-C01   | Explicit positive episode count, without an arbitrary scientific upper bound.                                        |
| AR-C02   | Explicit positive movement budget; no requested zero-movement regime.                                                |
| AR-C03   | Explicit Boolean spatial continuity.                                                                                 |
| AR-C04   | Fixed uniform eligible-start sampling, subject to endpoint continuation.                                             |
| AR-C05   | Uniform random walk is the only supported initial generation policy.                                                 |
| AR-C06   | Alternative policies require established scientific definitions and logical configuration contracts before adoption. |
| AR-C07   | Explicit coordinated randomness and retained effective reproduction conditions.                                      |
| AR-C08   | No arbitrary numerical defaults or implicit required selections.                                                     |
| AR-C09   | Resource generation, model lifecycle and learning controls remain outside Arena configuration ownership.             |

**Discriminating documentation cases:** $B=1$ and $N=1$ request one episode with two observations and one target; $N=6$ requests seven observations and six targets per fully completed episode. Independent starts use eligible sampling without a fictitious connecting edge; continuing starts equal the actual preceding endpoint without a new sample. Review missing selections, zero, negative or fractional counts, invalid continuity, candidate policy selection, supplied coefficients, absent randomness, deceptive resource-label matches, singleton inapplicability, invalid transitions and observations, and interruption before budget or count completion. Statistical uniformity requires separate sampling evidence, not one illustrative path. Concrete schemas, random-number generation mechanics, capacity qualification, generation algorithms and executable conformance remain detailed design; reference-specific TEM/TEM-t reproduction distributions and resets remain separate scientific obligations where claimed.

## Evaluation

**Arena evaluation conditions.** Arena owns prediction correctness and scientific grouping, supporting experienced versus unexperienced target positions, experienced versus unexperienced directed transitions, new observation assignments and new compatible spatial realizations. Applicable memory investigations additionally support removal, restoration and compatible replacement. Experiments select controls and metrics within these semantics, and revisit truth does not become model input merely because it selects an evaluation group.

**Stable clauses:** `Arena evaluation conditions.a` — task-owned correctness and grouping; `.b` — applicable memory interventions; `.c` — no privileged grouping input.

For categorical predictions, initial correctness is $C_t=\mathbb 1[\hat O_{t+1}=O_{t+1}]$. Probability-distribution outputs may use predictive losses and additional metrics according to the model formulation and learning procedure.

**Cross-episode history (Selected).** For memory-based evaluation, applicable history includes all relevant authorized experience across episodes in the declared environmental continuity scope. Let $\mathcal I_t$ index prior observed positions through the current position and $\mathcal J_t$ index completed movements strictly before the transition being evaluated; only within-trajectory movements belong to $\mathcal J_t$, and resampling a start creates no movement edge. Then

$$
V_t^{\mathrm{seen}}=\{S_i:i\in\mathcal I_t\},\qquad
E_t^{\mathrm{seen}}=\{(S_i,S_{i+1}):i\in\mathcal J_t\}.
$$

The target is a revisit when $S_{t+1}\in V_t^{\mathrm{seen}}$, and the directed transition is previously experienced when $(S_t,S_{t+1})\in E_t^{\mathrm{seen}}$. The evaluated transition contributes neither its resulting target position nor its edge to its own prior-history classification. Within one uninterrupted episode these sets reduce to $\{S_0,\ldots,S_t\}$ and $\{(S_i,S_{i+1}):0\le i<t\}$.

Evaluation distinguishes cumulative environmental exposure from experience supplied since the most recent memory reset or retrieval-disabling intervention; removing memory does not erase prior exposure. Environmental changes delimit the scope unless justified correspondence supports a declared cross-realization comparison. History membership is evaluator-side information, not an additional model input.

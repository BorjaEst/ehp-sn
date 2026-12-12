# Configuration

**Specification ID:** `models.tem-t.configuration`  
**Depth:** D2 logical and scientific definition.

This document is TEM-t's complete logical configuration contract for the selected EHP operational member, under the [configuration architecture](../../foundations/config.md). It defines the effective settings, their domain and presence, the derived counts, the fixed behavior, the learned parameter inventory and the failure semantics. No concrete TOML schema, numerical default or learned-value preset is selected.

## Operational formulation parameters

**MCFG-02 — Proposed consolidation and model-level restrictions:** Retain the single selected EHP-defined operational member. The configuration consolidation below references its existing laws rather than selecting further mechanisms. MCFG-02a–f await author acceptance and consolidated compatibility assessment; the initialization requirement and model-level dimension restriction are proposals, not recovered publication constraints. TEM frequency hierarchies, attractor/Hebbian settings and schedules, and HRM blocks, heads, positional encodings and halting controls are not TEM-t configuration. The original-author-code fidelity limitation remains unchanged; no renewed implementation search or source execution is claimed.

| Effective setting                                      | Domain / presence                                                        | Authoritative definition                                                  |
| ------------------------------------------------------ | ------------------------------------------------------------------------ | ------------------------------------------------------------------------- |
| Positional dimension $d_e$                             | Required integer; proposed model restriction $d_e\ge2$                   | Positional recurrence, bank and retrieval laws; model applicability below |
| Attention-key dimension $d_k$                          | Required positive integer                                                | Attention and correction contract                                         |
| Admission threshold $\tau_e$                           | Required in $(0,1]$                                                      | Formulation; bank admission                                               |
| Cosine stabilization $\epsilon_{\mathrm{cos}}$         | Required positive finite real                                            | Formulation; bank admission                                               |
| Normalization stabilization $\epsilon_{\mathrm{norm}}$ | Required positive finite real, shared by both retrieval paths            | Formulation; attention and landmark retrieval                             |
| Objective coefficients $\lambda_e,\lambda_s,\lambda_W$ | Each required finite nonnegative real; zero explicitly disables its term | Formulation; objective                                                    |

No implicit numerical defaults apply. Both categorical cross-entropy terms retain fixed unit coefficients. Composition supplies identified nonempty finite action and observation domains and their action-to-matrix and category-to-one-hot correspondences through compatible resources and binding. Counts are derived, not independent settings: $d_x=d_v=|\mathcal V|$, with one movement matrix per action. Attention scales derive from $d_k$; there is no independent temperature, sensory embedding width or trainable value projection. Fixed behavior remains tanh recurrence, identity one-hot values, one softmax retrieval iteration, joint-cue correction, identity return projection, affine sigmoid gate, affine categorical decoder, stabilized normalization and admission, and append-only memory without eviction or decay. Publication alternatives do not become supported configuration merely by being described.

## Positional representation parameters

- **Positional dimension $d_e$:** positive integer, required or composition-derived; no default.
- **Action domain $\mathcal A$:** nonempty finite interpreted domain supplied by composition; identities, not cardinality, determine compatibility.
- **Movement matrices $W_a$:** one learned $d_e\times d_e$ matrix per action; the count is derived from $\mathcal A$. Matrix values are parameters, not static configuration.
- **Recurrence activation:** tanh fixed for the initial supported profile. Other activation families are outside the initial profile.
- **Mechanism scope:** [MC-06](../../mechanisms/recurrence/action-conditioned-recurrence.md) does not depend on topology families; four-action and six-action domains both fit without a different recurrence implementation. Physical movement admissibility is task-owned; action/model correspondence is binding-owned.

## Sensory representation parameters

- **Value encoding:** identity one-hot for the controlled categorical regime; $d_v=|\mathcal V|$ derived, not independently configurable.
- **Encoder width:** $d_x=d_v$; there is no independent trainable sensory embedding or value projection in the selected member.
- **Sensory decoder:** one affine categorical decoder with weights $W_d\in\mathbb R^{d_x\times d_x}$ and bias $b_d\in\mathbb R^{d_x}$; its architecture is fixed and a changed decoder architecture is a modified formulation.
- **Consistency:** the encoding must be identical from admission through both read paths and interpretation; changing it requires a modified formulation and bank-compatibility reassessment.

## Experiential bank parameters

- **Admission threshold $\tau_e$:** finite real in $(0,1]$, required, no default. Threshold equality satisfies the similarity condition, and zero positional vectors have similarity zero.
- **Cosine stabilization $\epsilon_{\mathrm{cos}}$:** positive finite real, required, no default; distinct from the retrieval normalization epsilon.
- **Duplicate disposition:** preserve an existing entry; append only non-duplicates. Different categories at similar positions and the same category at distinguishable positions are not automatically duplicates.
- **Growth:** append-only, admission-driven; no capacity limit, eviction or decay is supported by this member. Introducing one requires a separately justified member.
- **Paired identity:** both sides of an entry retain the same identity and order; the paired bank is owned by [MC-07](../../mechanisms/memory/experience-bank/paired-bank.md).

**MCFG-02e — Proposed model applicability restriction:** Generic bank and attention mechanisms retain their defined $d_e\ge1$ domains and degenerate cases. At $d_e=1$, per-vector z-score centering gives zero identically for every scalar, hence all positional keys are zero and softmax reads are uniform for every nonempty bank. The model-level proposal therefore requires $d_e\ge2$ without changing the generic mechanisms. Two dimensions do not guarantee rich normalized discrimination; no further numerical minimum is selected.

## Attention and correction parameters

- **Key dimension $d_k$:** required positive integer, no default.
- **Attention scales:** $\beta_0=\beta_{c,0}=1/\sqrt{d_k}$, giving $\beta(n)=\beta_c(n)=\log(n)/\sqrt{d_k}$ for $n\ge1$; derived, not independently configurable.
- **Retrieval iterations:** one fixed iteration for both paths.
- **Normalization epsilon $\epsilon_{\mathrm{norm}}$:** positive finite real, required, no default; shared by both retrieval paths with no trainable affine terms. Constant vectors produce zero normalized features.
- **Return projection:** identity for the selected correction member.
- **Correction gate:** elementwise sigmoid affine gate on the concatenated retrieved/path-integrated position, with $W_c\in\mathbb R^{2d_e\times d_e}$ and $b_c\in\mathbb R^{d_e}$.
- **Empty-bank behavior:** empty-bank read returns a zero vector without evaluating $\log0$; empty-bank correction is bypassed; a one-entry bank retrieves its sole value.
- **Shared interpretation:** both retrieval paths must receive the same effective $\epsilon_{\mathrm{norm}}$ and compatible positional normalization, key mapping and interpreting parameters. The model records effective settings and provenance; $\epsilon_{\mathrm{cos}}$ and $\epsilon_{\mathrm{norm}}$ stay distinct even if an investigation assigns equal numbers.

## Learning parameters

- **Objective coefficients $\lambda_e,\lambda_s,\lambda_W$:** each required finite nonnegative real; zero explicitly disables its term; the two categorical cross-entropies keep fixed unit coefficients; the parameter regularizer applies once per nonempty batch objective.
- **Procedure:** LP-02 owns the positive truncation window, concurrent-sequence limit, Adam settings, optional clipping, finite budget and the actual-batch and short-final-window rules. There is no new learning mechanism.
- **Ownership split:** TEM-t owns objective semantics and coefficients; the learning procedure owns truncation, optimizer and clipping; learning and experiment own budgets; Arena owns experience generation; the experiment owns repetitions and random conditions. No new learning mechanism is introduced.

## Configuration compatibility

**MCFG-02c — Learned parameter inventory:** Under the row-vector convention and fixed architectures, the complete trainable inventory is:

| Parameter                              | Shape / multiplicity                                  |
| -------------------------------------- | ----------------------------------------------------- |
| Shared positional prior $e_0$          | One vector of length $d_e$                            |
| Movement matrices $W_a$                | One matrix per action, each $d_e\times d_e$           |
| Shared positional key projection $W_e$ | One $d_e\times d_k$ matrix                            |
| Correction gate $W_c,b_c$              | One $2d_e\times d_e$ matrix and one length-$d_e$ bias |
| Sensory decoder $W_d,b_d$              | One $d_x\times d_x$ matrix and one length-$d_x$ bias  |

Thus $P=(|\mathcal A|+2)d_e^2+d_ed_k+2d_e+d_x^2+d_x$. Acquired bank entries are forward computational state, not independent optimizer-managed parameters. Illustratively, four actions, $d_e=128$, $d_k=64$ and $d_x=32$ give 107,808 scalars: 65,536 movement, 32,896 gate, 8,192 key, 1,056 decoder and 128 prior. These values are not defaults or a prescribed experiment.

**MCFG-02d — Proposed construction-time initialization:** Initialize the trainable prior with finite, nondegenerate, nonconstant random values. Use established neural-network initialization policies for the movement matrices, key projection, correction gate and decoder; explicitly declare and record the policy and applicable randomness. Exact distributions, scales and numerical realization remain detailed-design choices under these constraints and the recorded investigation conditions; neither TEM's nor HRM's numerical initializers are inherited. Environmental reset reuses the current prior and parameters and clears the bank; truncation preserves forward values while detaching history; compatible checkpoint restoration restores retained values rather than drawing new parameters.

For an exactly zero prior and initially empty bank, bias-free recurrence maps zero to zero; bootstrap stores zero position, raw positional retrieval returns zero and gated correction preserves zero. Induction therefore gives zero positional states at every step. Normalized positional scores are bilinear in keys, so at this all-zero condition their first derivatives vanish; sensory losses cannot supply a first-order positional signal through these scores. Positional consistency/state and parameter-L2 terms also vanish there, with admission decisions fixed for differentiation. Decoder parameters may still learn sensory frequencies; the conclusion is positional degeneracy, not absence of all model learning.

**MCFG-02f — Learning and failure boundaries:** Validate settings and identified domains before dependent execution under the [configuration architecture](../../foundations/config.md): reject missing or invalid values, unknown or inactive settings, independent count or scale overrides, and incompatible action/category/normalization/key mappings. Review restoration against interpreting parameters and provenance, not shapes alone. Once accepted, reject $d_e=1$ at the model boundary while preserving generic mechanism tests. Validate the parameter shapes and counts, the shared key projection, zero-term activation, nonconstant prior initialization, reset/truncation/restoration distinctions and causal prediction.

| Condition                                                                                                      | Disposition before dependent execution               |
| -------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| Missing admission threshold, or nonfinite threshold / threshold outside $(0,1]$                                | Reject configuration                                 |
| Missing, nonpositive or nonfinite applicable epsilon                                                           | Reject configuration                                 |
| Missing or invalid required dimensions / vocabulary                                                            | Reject configuration or leave composition unresolved |
| Incompatible positional/key dimensions or categorical identities                                               | Reject composition                                   |
| Inconsistent positional normalization, key mappings or interpreting parameters between the two retrieval paths | Reject composition                                   |
| Unsupported capacity, eviction or decay policy                                                                 | Reject configuration                                 |
| Scientifically incompatible retained memory                                                                    | Reject restoration                                   |

Numbers and structure are never silently clamped, defaulted or reconstructed. Configuration-validation semantics are owned by the [configuration architecture](../../foundations/config.md).

**Illustrative only (not selected):** The specification records a non-selected illustrative preset with `position_dim = 128`, `key_dim = 64`, `position_similarity_threshold = 0.95`, `cosine_epsilon = 1e-8` and `normalization_epsilon = 1e-5`, with vocabulary dimensions resolved through the identified observation vocabulary and shared retrieval settings supplied to both retrieval mechanisms. These values and the TOML structure are neither selected defaults nor final schema decisions; they are retained to show the effective-setting shape, not to establish a contract.

**Scoped disposition:** With the normalization equation selected in the formulation, the mechanisms have sufficiently defined logical configuration contracts for the selected initial scope. Concrete schema, numerical realization and executable conformance remain detailed-design work ([TEM-t verification](verification.md)). This closure establishes neither exact original-author implementation correspondence nor whole-specification logical-design closure, and attributes no unsupported numerical setting to the original authors.

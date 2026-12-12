# Scientific formulation

**Specification ID:** `models.tem.formulation`  
**Depth:** D2 logical and scientific definition.

TEM is the Tolman–Eichenbaum machine of Whittington et al., _Cell_ (2020), DOI [10.1016/j.cell.2020.10.024](https://doi.org/10.1016/j.cell.2020.10.024). This document owns the model's scientific definition: variables, hierarchy, generative and recognition computation, retrieval and acquisition laws, and prediction semantics. Reusable operations are contracted as [computational mechanisms](../../mechanisms/contract.md); their TEM allocation, information flow and model-specific remainder are defined in the [TEM computational architecture](architecture.md), model state in [TEM state and lifecycle](state-lifecycle.md), objectives and updates in [TEM learning](learning.md), and the parameter contract in [TEM configuration](configuration.md).

## Scientific definition

### TEM

TEM is a probabilistic, hierarchical, structural-knowledge model. The publication establishes the original probabilistic account and the inspected author implementations define a deterministic simulation family. Inspection identifies reference behavior; it does not adopt third-party code for redistribution or demonstrate numerical equivalence.

**Selected primary baseline (Selected):** The original _Cell_ formulation reconciled with author TF1 is the primary scientific baseline for an independent PyTorch realization targeting structural knowledge acquisition, conjunctive/associative memory, sensory prediction and generalization under Arena conditions. This does not require an exact TensorFlow port. TF2 is a separately identified reference variant; its later defaults shall not silently replace paper/TF1 conditions. TF2-specific equations and settings describe that variant only. [Formulation fidelity, released-code fidelity and experimental reproduction require distinct evidence](../../foundations/verification.md); unknown historical dependencies restrict reproduction claims rather than supply assumed settings.

**MCFG-01a — Proposed model support boundary:** Retain deterministic ordinary spatial _Cell_/TF1 as the initial implementation baseline, with grid4 and grid6 reference presets of one formulation. Support bounded deterministic architectural investigations through the existing MC-01–05 contracts, not arbitrary networks or an assertion that all compatible combinations were author-investigated. Preserve probabilistic _Cell_ TEM as a distinct scientific definition while deferring its operational qualification. TF2 remains a separately documented reference variant; object-vector-cell TEM remains outside initial Arena scope. These MCFG-01 recommendations await author acceptance and consolidated compatibility assessment; they do not reopen already selected mechanism contracts.

**Defining scope of the selected baseline:** TEM is the selected scientific reference for structural representation, conjunctive encoding and associative relational memory ([initial acceptance boundary](../../foundations/ehp.md)). Its inputs are sensory and movement evidence yielding structural and conjunctive latents; its memory and evolution are associative attractor retrieval, inference, writes and hierarchy; its learning consists of reference predictive/latent objectives and update ordering; its lifecycle is environment-specific memory with recurrent initialization and reset. The probabilistic account and the deterministic simulation family are one published family with different latent realization; the probabilistic _Cell_ definition is preserved separately with its operational qualification deferred, and the deterministic surrogate is not an exact stochastic ELBO optimization.

**Variables:** All vectors below are columns; transpose a row-oriented implementation consistently. At arrival index $t$, $x_t\in\{0,1\}^{d_x}$ is the observed category, $a_t$ the movement arriving there, $g_t^f\in\mathbb R^{d_g^f}$ structural state and $p_t^f\in\mathbb R^{d_p^f}$ conjunctive state of stream $f$. $b_t^f\in\mathbb R^{d_c}$ is its filtered sensory state. $M_t$ and optional $M_t^x$ are fast environmental memories; learned network parameters $\theta,\phi$ include transitions, readouts, inference networks and filtering/gating coefficients. They are distinct from optimizer moments. No position identifier is an input. In Arena, arrival $a_t$ maps to $A_{t-1}$, and $x_t$ to $O_t$ ([Arena](../../tasks/arena.md)).

**Generative computation:** The reference distribution is

$$
p_\theta(x_{1:T},p_{1:T},g_{1:T}\mid a_{1:T})=
\prod_t p_\theta(x_t\mid p_t)p_\theta(p_t\mid M_{t-1},g_t)
p_\theta(g_t\mid g_{t-1},a_t).
$$

At the first environmental observation the last factor is an initial prior, not an actual movement from an invented position. For later steps, the action-dependent structural prediction is

$$
\mu_t^{PI}=f_g(g_{t-1}+W_{a_t}g_{t-1}),\qquad
p_\theta(g_t\mid g_{t-1},a_t)=\mathcal N(\mu_t^{PI},\operatorname{diag}[(\sigma_t^{PI})^2]).
$$

$f_g$ clips each component to $[-1,1]$ in the inspected implementations; $W_a$ can be obtained from a learned action-to-matrix network under the declared inter-stream connectivity.

Downsampling $D_f$ takes the declared structural phase coordinates. Fixed repeat/tile maps $R_f,T_f$ align structural and sensory dimensions, $d_p^f=d_{phase}^f d_c$:

$$
\tilde g_t^f=R_fD_fg_t^f,\qquad
\hat p_t=\operatorname{Attr}(\tilde g_t,M_{t-1}),\qquad
\hat x_t=\operatorname{softmax}(f_d(w_xT_{pred}^{\mathsf T}\hat p_t^{pred}+b_x)).
$$

The designated fine stream supplies sensory decoding; the maps implement an outer-product conjunction without making phase coordinates externally supplied physical positions. $f_d$ is the learned decompressor into the observation vocabulary. The stochastic model gives $p_t$ a Gaussian centered on the attractor output; deterministic simulation uses means.

The published hierarchy uses five streams. The inspected ordinary spatial dimensions are $d_g=(30,30,24,18,18)$, $d_{phase}=(10,10,8,6,6)$ and compressed sensory dimension 10, with task-specific variants explicitly separate. Each stream has its own learned sensory time scale. Generative memory admits influences from stream $f'$ to $f$ only for $f'\ge f$; higher-index coarse streams finish after fewer attractor iterations: $(5,4,3,2,1)$. Sensory-cued inference memory uses its separately declared connectivity and, in the inspected default, five iterations for every stream. Changing these masks or schedules is a formulation change, not a generic attention substitution.

**Recognition family:** The recognition family is causal:

$$
q_\phi(g_{1:T},p_{1:T}\mid x_{1:T},a_{1:T})=
\prod_t q_\phi(g_t\mid x_{\le t},M_{t-1},g_{t-1},a_t)
q_\phi(p_t\mid x_{\le t},g_t).
$$

Compress one-hot $x_t$ to $c_t=f_c(x_t)$; the inspected two-hot variant uses a fixed injective category code rather than a learned compressor. It requires sufficient code capacity ($d_x\le\binom{d_c}{2}$ for distinct two-hot codes). For each stream,

$$
b_t^f=(1-\alpha_f)b_{t-1}^f+\alpha_fc_t,\quad 0<\alpha_f<1,
\qquad N(b)=\frac{\operatorname{ReLU}(b-\operatorname{mean}b)}{\|\operatorname{ReLU}(b-\operatorname{mean}b)\|_2},
\qquad \tilde x_t^f=T_fw_p^fN(b_t^f).
$$

Zero norm is mapped to zero, not divided by zero. The code calls the retained-history coefficient $\operatorname{sigmoid}(\gamma_f)=1-\alpha_f$; confusing these complements reverses the intended time scale. The no-movement smoothing switch is a declared variant, not implicit Arena behavior.

**Inference, retrieval and correction:** Where sensory correction is enabled, $p_t^x=\operatorname{Attr}(\tilde x_t,M_{t-1}^x)$ yields an inferred structural mean $\mu_t^x$ and positive standard deviation $\sigma_t^x$ through stream-specific networks. Precision fusion is the **normalized** Gaussian product:

$$
(\sigma_t^q)^{-2}=(\sigma_t^{PI})^{-2}+(\sigma_t^x)^{-2},\qquad
\mu_t^q=(\sigma_t^q)^2\odot[\mu_t^{PI}\odot(\sigma_t^{PI})^{-2}+\mu_t^x\odot(\sigma_t^x)^{-2}].
$$

Without correction use the path-integrated distribution. The deterministic model sets $g_t=\mu_t^q$ and $p_t^f=f_p(\tilde g_t^f\odot\tilde x_t^f)$, with clipped leaky-ReLU $f_p(v)=\operatorname{LeakyReLU}_{0.01}(\operatorname{clip}_{[-1,1]}v)$. In the inspected code, correction uncertainty depends on retrieved-code magnitude and sensory reconstruction error; those diagnostics are stop-gradient inputs to the uncertainty networks. Their log-standard-deviation outputs are scaled/offset before exponentiation, with an additional high-uncertainty term while the correction-use schedule ramps up. Dropping uncertainty fusion changes the deterministic inference mean even though no latent sampling occurs.

The model-owned sensory-correction uncertainty reuses the two-layer uncertainty architecture without a second numbered mechanism. Its stream-specific input is the detached two-vector $v_f=(\|\mu_{raw}^{x,f}\|_2^2,\operatorname{SE}(x_t,\hat x_t^x))^{\mathsf T}$: retrieved structural magnitude before clipping and sensory reconstruction error from the retrieved conjunctive code. The hidden width is the configured positive integer multiplier times $d_g^f$ (reference 2), input width is fixed at 2 and output width is derived as $d_g^f$:

$$
\sigma_t^{x,f}=\exp\{r_\sigma\tanh[U_f\operatorname{ELU}(B_f\operatorname{sg}(v_f)+b_f)+c_f]+o_\sigma\}+(1-q_u)s_\sigma,
\qquad q_u=\operatorname{sigmoid}((u-u_0)/s_u).
$$

Here $r_\sigma>0$ is finite, $o_\sigma$ finite and $s_\sigma\ge0$ finite; all are required when correction is active. Diagnostic detachment, diagonal uncertainty and positive exponential output are fixed. Runtime $q_u\in[0,1]$ is supplied by TEM composition, whose schedule uses optimizer-update count $u$, finite nonnegative midpoint $u_0$ (reference 400 updates) and positive finite scale $s_u$ (reference 200 updates). For the selected TF1 member the source window index defined in [TEM learning](learning.md) supplies this schedule progression; it is not always the committed optimizer count $u$. The additional uncertainty decreases with training; it is not itself a sensory mixture weight, which depends on relative precision. Sensory diagnostics and schedule ownership remain in TEM composition, not in the propagation mechanism.

**Retrieval and acquisition:** For cue $u$, set $h_0=f_p(u)$ and iterate

$$
h_{r+1}^f=f_p\!\left(\kappa h_r^f+\sum_{f'\in\mathcal C_f}M_{t-1}^{ff'}h_r^{f'}\right)
$$

only for streams still active at iteration $r$; other stream states persist. Generative cue is $\tilde g_t$, inference cue is $\tilde x_t$. The recorded ordinary five-stream TEM profiles use $\kappa=0.8$, generative schedule $(5,4,3,2,1)$ with hierarchical connectivity, and sensory-cued schedule $(5,5,5,5,5)$ with separately declared connectivity. These values rely on the recorded inspection of the pinned parameter files, not a new independent reopening. Retrieval reads existing memory before the current write. With $\hat p_t=\operatorname{Attr}(\tilde g_t,M_{t-1})$, the paper's column-oriented update is

$$
M_t=\lambda_tM_{t-1}+\eta_t(p_t-\hat p_t)(p_t+\hat p_t)^{\mathsf T},\qquad
M_t^x=\lambda_tM_{t-1}^x+\eta_t(p_t-p_t^x)(p_t+p_t^x)^{\mathsf T}.
$$

The second update applies only when separate sensory inference memory is enabled. Generative block masks and reference clipping apply as specified by the chosen realization. The code stores a row-acting matrix, therefore accumulates $(p+\hat p)(p-\hat p)^{\mathsf T}$ and retrieves by right multiplication. This is the transpose convention, not a reason to exchange the two factors without also changing retrieval. Its within-window fast-memory factor banks implement the same oriented outer products; consolidation into the carried matrix includes forgetting powers and clipping at the truncation boundary. Clipping is nonlinear, so moving it to every environmental step is not automatically equivalent.

**Prediction:** At arrival $t$, distinguish three sensory distributions: reconstruction from inferred $p_t$, retrieval from inferred $g_t$, and retrieval from $g_t^{PI}$ predicted before seeing $x_t$. Only the last is a next-observation prediction for Arena. The code names these `x_p`, `x_g`, `x_gt`, respectively. Computing all three in one function does not authorize exposing $x_t$ to `x_gt` through a current-step write or shared correction state.

## Scientific foundations

### TEM reference implementation

The operational evidence is the author's TF1 model and TF2 model at inspected revision `fa5d533ceb6f958e890d3f1cd83e777d090ef871`. Formulation fidelity and scientific reproduction are separate claim categories: compatible task/dataset/representation/condition adaptations need not change defining mathematics, memory behavior or learning rules; reproduction still requires declared comparability ([scientific claims and comparability](../../experiments/reproducibility.md)).

**Reference-account classifications:** These apply to every reference-based implementation without changing the selected baseline.

| Classification                    | Meaning / claim boundary                                                                                         |
| --------------------------------- | ---------------------------------------------------------------------------------------------------------------- |
| Published formulation             | Computation established by the original publication.                                                             |
| Reference implementation          | Behavior established by inspected, identified reference code.                                                    |
| Reconciled interpretation         | Explicit resolution of differences between available sources.                                                    |
| EHP operational completion        | Explicit, scientifically justified behavior completing missing source information; not attributed to the source. |
| Scientific modification           | Intentional departure from or extension of the reference.                                                        |
| Unavailable reference information | Source behavior not currently established; corresponding fidelity/reproduction claims remain unsupported.        |

**MCFG-01b — Source-reconciled initial prior; proposed configuration boundary:** The pinned TF1 model, in its initial-prior computation, defines shared trainable vectors $\mu_0,\ell_0\in\mathbb R^{D_g}$ and $p(g_0)=\mathcal N(\mu_0,\operatorname{diag}(e^{2\ell_0}))$. Generation and inference reuse this prior across environments and batch lanes. Both vectors are initialized by a zero-centered truncated normal with initializer scale `g_init=0.5`; this is not the prior distribution's standard deviation. The ordinary $D_g=120$ profile therefore has 240 prior parameters, not a zero or fixed standard-Gaussian prior. Reset reuses learned parameters. The proposed initial support fixes this learned diagonal parameterization, sharing and lack of log-scale offset; only the positive finite initializer scale may vary in the modified deterministic profile. TF2's configured prior log-scale offset (−2) and externally supplied initial mean are distinct variant behavior, not TF1 settings. Exact TensorFlow initialization equivalence remains D3.

**Assumption — Probabilistic definition retained while deterministic realization is operational:** The deterministic model is investigated initially; the probabilistic account remains the scientific definition. A deterministic squared-error surrogate is not an exact stochastic ELBO optimization, and sampling code alone establishes neither stochastic latent execution nor variational learning.

**Open — Evidence bounds:** Neither reference implementation has been executed for this assessment; numerical conformance has not been demonstrated. Exact initialization equivalence, codebook ordering, floating-point stability, gradient equivalence and near-zero normalization remain D3 realization and fidelity checks. The original complete dependency lock and run artifacts remain unavailable, which is a reproduction-evidence limitation, not permission to leave effective optimizer coefficients or epsilon convention unspecified in an EHP run. See [verification](verification.md).

## Paper/TF1 reference profile

The paper/TF1 member is the primary reference profile. It composes the mechanism contracts and the model-owned prior, decoder, correction and objective selections into one complete member; reference selection resolves the complete member, not mix-and-match defaults. Its defining values (structural and phase dimensions, five streams, vocabulary 45, compressed width 10, conjunctive width 400, action-mixing widths 15/20, attractor retention 0.8, iteration schedules, retentions, decoder width 200, correction/uncertainty widths and gains, objective coefficients, 25-step windows and optimizer convention) are contracted parameter by parameter in [TEM configuration](configuration.md); this section identifies the profile and its internal distinctions.

- **Topology presets:** grid4/square and grid6 are two presets of one formulation, differing in interpreted movement categories (4/6) and action-mixing widths (15/20); both use $D_g=120$, hence $120\times120$ effective transition matrices.
- **Initial prior:** learned diagonal parameterization shared across environments; no log-scale offset.
- **Action mixing:** mixed-action projection with the hidden-bias convention present; direct projection is supported but is not the ordinary mixed-action setting.
- **Generative versus inference uncertainty:** TF1 uses separately parameterized generative and inference transition uncertainty networks; they are not automatically tied. Transition-mean computation is shared across generation and inference, but not their uncertainty parameters.
- **Correction:** enabled by default, with the correction midpoint/scale source windows as recorded; correction-specific uncertainty uses the two-layer architecture with the reference multiplier, log-scale and offset.
- **Decoder:** one shared decoder across reconstructed, inferred-structural and predictive retrieval paths, selecting the finest stream and a trainable scalar plus trainable sensory bias.
- **Objective:** the three sensory losses, conjunctive and structural consistency, structural L2 and conjunctive L1, plus sensory-cued consistency only with correction; optional weight regularization remains a separate enabled/disabled selection.
- **Execution:** fixed full 25-transition windows, ordinary batch preset 16, TensorFlow-style Adam with the documented TF1 API convention for the second moment and epsilon, per-variable gradient-norm clipping at 2, and source-window-indexed schedules distinct from committed optimizer updates.
- **Memory schedule:** linear ramps with targets 0.9999/0.5 and lengths 200/16,000 source windows, matrix bound 1.

These are identified profile values, not generic mechanism defaults. Where a value is a learned parameter it is not static configuration. The TF1 learning contract is reconciled with pinned primary sources; this is source inspection, not TF1 training or numerical-equivalence verification.

## TF2 reference variant

TF2 is a separately documented reference variant at the same inspected revision. Its defaults shall not silently replace paper/TF1 conditions, and matching numerical values do not erase counter, window or execution differences. Its distinguishing behavior is:

- **Initial prior:** configured prior log-scale offset (−2) and an externally supplied initial mean, distinct from TF1's learned offset-free parameterization.
- **Generative uncertainty:** unit generative standard deviation after the initial-prior boundary, with a parameterized inference network instead of separately parameterized generative uncertainty.
- **Action mixing:** the action-mixing affine bias is omitted relative to TF1.
- **Correction:** source-window schedule midpoint 0 rather than the TF1 window-400 midpoint.
- **Objective:** a visited-state-masked formulation with window normalization by visited counts, temporal multiplier $a_u=\min((u+1)/2000,1)$, correction multiplier $c_u=\operatorname{sigmoid}(u/200)$, structural L2 coefficient $\rho_g(u)=0.01[1-\min((u+1)/40000000,1)]$, conjunctive L1 coefficient $\rho_p(u)=0.02[1-\min((u+1)/4000,1)]$, and optional half-squared-weight penalty; its exact expression is owned by [TEM learning](learning.md).
- **Execution:** 75-step truncated windows, per-variable gradient-norm clipping at 2, and Adam with annealed rate $(9.4\cdot10^{-4}-8\cdot10^{-5})0.5^{u/4000}+8\cdot10^{-5}$ indexed by optimizer update $u$, rather than TF1's source-window schedule.
- **Memory schedule:** remembering and forgetting multipliers ramping as $\min((u+1)/16000,1)$ and $\min((u+1)/200,1)$, with base forgetting 0.9999, remembering 0.5 and matrix bounds $[-1,1]$.

These comparisons are source inspection. They are distinct reference configurations, not evidence that TF2 defaults reproduce every _Cell_ experiment, and no TF2 training or numerical-equivalence result is claimed here.

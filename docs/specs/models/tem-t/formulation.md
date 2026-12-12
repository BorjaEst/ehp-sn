# Scientific formulation

**Specification ID:** `models.tem-t.formulation`  
**Depth:** D2 logical and scientific definition.

TEM-t is the model in Whittington, Warren and Behrens (2022), §§3–5 and Appendix A.2, arXiv:2112.04035v2. It replaces the simplified associative retrieval account with position-key/sensory-value attention. Its one-step linearized TEM comparison is not the complete _Cell_ attractor/hierarchy of [TEM](../tem/formulation.md).

This document owns TEM-t's scientific definition: the reference computation and learning, the selected EHP operational completion, and the fidelity boundary. Reusable operations are contracted as [computational mechanisms](../../mechanisms/contract.md); their TEM-t allocation is in the [TEM-t computational architecture](architecture.md), model state in [TEM-t state and lifecycle](state-lifecycle.md), objectives and updates in [TEM-t learning](learning.md), and the parameter contract in [TEM-t configuration](configuration.md).

## Scientific definition

### TEM-t

TEM-t is a model of action-conditioned positional representation and attention-based retrieval over an experiential memory. Positional state is a row vector updated by a learned per-action recurrence; the memory bank is a set of admitted position–sensory conjunctions; retrieval reads sensory values by positional-key attention, and a separate joint-cue read corrects the position after the observation arrives. TEM-t is not a variant of the associative-attractor TEM: the retrieval law and the transition law differ, so the two models retain distinct mechanism contracts and only proven subordinate maps are shared.

**Selected operational status (Selected):** The EHP member is an explicitly declared operational completion of the published formulation, not recovered original author code. Its computation and attributed published principles require verification; exact author-code correspondence and published-result reproduction are outside initial acceptance.

## Scientific foundations

### TEM-t publication reference

The publication states the defining attention-based retrieval, action-conditioned positional recurrence and learning family, and promises code. The original-publication exact thresholds and bootstrap behavior were not recoverable from the accessible paper; the inspected author TEM repository contains no TEM-t implementation, and scoped repository and publication searches did not locate an author implementation. This is an explicit reference-reproduction limitation, not permission to label a third-party implementation authoritative, and it does not block adopting a complete, explicitly justified EHP formulation. Missing source conventions are bounded as a limitation; no equation is invented to fill them.

## Publication formulation

Use row-vector positional state $e_t\in\mathbb R^{d_e}$, categorical sensory encoding $x_t$, and a memory bank $\mathcal B_t=\{(e_i,x_i)\}$ of admitted prior conjunctions. Parameters include action matrices, projections, correction networks and sensory decoder. Path integration predicts $e_{t+1}^{PI}=\sigma(e_tW_{A_t})$. Let $k(e)=\operatorname{LN}_0(e)W_e$, $v(x)=xW_x$, where $\operatorname{LN}_0$ is fixed-affine z-score normalization with a declared numerical zero-variance convention. Query and key share the positional projection; sensory values use a distinct projection. For $n>0$ memories,

$$
\operatorname{Read}_x(e,\mathcal B)=\operatorname{softmax}(\beta(n)k(e)K^{\mathsf T})V,\qquad
\hat x_{t+1}^{PI}=\operatorname{softmax}(f_d(\operatorname{Read}_x(e_{t+1}^{PI},\mathcal B_t))).
$$

Only already admitted sensory values enter $V$; future observations and the withheld target are absent. The paper combines the conventional attention scale with a memory-count logarithmic multiplier: express the declared scale as $\beta(n)=\beta_0\log n$ (absorbing $1/\sqrt{d_k}$ into $\beta_0$ when used). It gives uniform attention for $n=1$, which correctly reads the sole value. Replacing it by a fixed temperature changes memory-count dependence.

After the actual observation arrives, a second attention pathway retrieves a positional landmark estimate. With positional bank $E$ and sensory similarity scores $s_x=x_tX^{\mathsf T}$, the joint-cue variant uses elementwise multiplication with positional similarity, not concatenation or addition:

$$
e_t^{ret}=f_r\!\left[\operatorname{softmax}\left(\beta_c(n)(s_x\odot s_e)\right)E\right],\quad
s_e=k(e_t^{PI})K^{\mathsf T},\qquad
e_t=e_t^{PI}+a_\theta(e_t^{ret},e_t^{PI})\odot(e_t^{ret}-e_t^{PI}).
$$

The paper also describes sensory-only landmark retrieval; it is a separate variant because aliasing can produce incompatible positional cues. The correction gate and return projection are learned networks. Sensory similarity must use the declared sensory encoding consistently; identities are not determined by arbitrary embedding-array indices. Corrected-position retrieval supplies $\hat x_t^{corr}$ for a second sensory loss. Neither corrected prediction nor memory containing $x_t$ can replace the withheld-target next-observation prediction.

Admission suppresses repeated position–sensory conjunctions rather than storing every visit. In a fully specified member of this family, define

$$
\operatorname{Duplicate}(e,x;\mathcal B)=\exists(e_i,x_i)\in\mathcal B:
\operatorname{sim}_e(e,e_i)\ge\tau_e\ \land\ \operatorname{sim}_x(x,x_i)\ge\tau_x.
$$

Append the actual corrected $(e_t,x_t)$ only when this predicate is false. Different categories at similar positions and the same category at distinguishable positions are not automatically duplicates. Dot-product similarity is the paper's basis; normalization, thresholds, tie treatment and whether existing entries are replaced determine the precise member. They are not determined by a generic attention API. The original exact thresholds and bootstrap behavior remain unavailable, as noted above.

The stated learning family is

$$
L=\sum_t\left[\operatorname{CE}(x_t,\hat x_t^{PI})+
\operatorname{CE}(x_t,\hat x_t^{corr})+
\lambda_e\|e_t-e_t^{PI}\|^2+\lambda_s\|e_t\|^2\right]+\lambda_W\|\theta\|^2.
$$

Its coefficients, nonlinearities and window conditions are declared formulation parameters. The derivative includes action recurrence, reads, correction and retained differentiable memory representations within the declared BPTT window; a discrete admission decision is a fixed gate for that backward pass unless an explicit modification supplies another estimator. Parameter updates minimize this objective using the declared optimizer; ordinary Adam is the selected initial EHP operational optimizer, not a recovered original implementation setting, and its configuration follows the [learning procedure](../../learning/procedure.md). Memory contents and current positional state persist within an environment, reset together for a new independent environment and remain separate from learned parameters. Truncating gradients does not clear experience.

## Operational formulation

**Scientific reproduction objective:** The EHP operational member targets published action-conditioned structural learning and attention-based associative retrieval through an independent PyTorch realization. Admission thresholds, bootstrap and other operational completions shall be declared; where they can materially affect capacity, retrieval or generalization, the investigation shall assess sensitivity under recorded conditions. Unavailable original code does not block this selected scientific objective, and no exact correspondence to it is implied.

**Scientific definition — EHP-defined TEM-t operational member (Selected):** Use the joint positional/sensory correction variant, one attention retrieval iteration, $\sigma=\tanh$, identity sensory values for the controlled categorical regime, and a learned affine sensory-logit decoder. Derive $\beta_0=\beta_{c,0}=1/\sqrt{d_k}$, giving $\beta(n)=\beta_c(n)=\log(n)/\sqrt{d_k}$ for $n\ge1$; these scales are not independently configurable. For correction, return the attention-weighted raw positional bank (identity $f_r$) and use an elementwise sigmoid affine gate on the concatenated retrieved/path-integrated position; this is a concrete EHP member of the paper's correction family. Duplicate admission uses categorical identity equality and the predicate

$$
\operatorname{sim}(e,e_i)=\frac{e\cdot e_i}{\max(\|e\|\|e_i\|,\epsilon_{\mathrm{cos}})},\qquad
\operatorname{Duplicate}(e,x;\mathcal B)=\exists(e_i,x_i)\in\mathcal B:\operatorname{sim}(e,e_i)\ge\tau_e\ \land\ x=x_i.
$$

The threshold $\tau_e\in(0,1]$ and positive finite $\epsilon_{\mathrm{cos}}$ are required effective settings with no implicit defaults. Zero positional vectors have similarity zero; threshold equality satisfies the similarity condition. Preserve an existing entry on a duplicate visit rather than replacing it. The threshold is a scientifically meaningful hyperparameter: lowering it increases duplicate suppression and can reduce memory growth while increasing positional aliasing; raising it can increase memory growth and positional discrimination. The angular interpretation applies only to nonzero vectors when denominator stabilization is inactive. Investigations shall select and record the threshold and assess sensitivity where relevant; neither 0.9 nor 0.99 is a framework-wide default or a claim of publication reproduction.

For each positional vector independently, use fixed identity-affine positional z-score normalization over its features, with population variance:

$$
\mu(e)=\frac1{d_e}\sum_{j=1}^{d_e}e_j,\qquad
v(e)=\frac1{d_e}\sum_{j=1}^{d_e}(e_j-\mu(e))^2,\qquad
\operatorname{LN}_0(e)=\frac{e-\mu(e)\mathbf1}{\sqrt{v(e)+\epsilon_{\mathrm{norm}}}}.
$$

There is no trainable affine scaling or bias. Positive finite $\epsilon_{\mathrm{norm}}$ is a required effective setting with no implicit default; constant vectors produce zero normalized features. Additive epsilon inside the square root is a selected EHP operational completion, not a recovered TEM-t author-code convention. The paired-bank and attention mechanisms use compatible normalization and the same positional key-projection semantics and interpreting parameters. Admission stabilization $\epsilon_{\mathrm{cos}}$ and retrieval normalization $\epsilon_{\mathrm{norm}}$ are independently identifiable quantities, not a generic shared epsilon.

Initialize each environment from a shared learned positional prior, with an empty bank; assimilate the first observed category using that prior, bypass empty-bank correction and admit its conjunction before the first movement prediction. Define empty-bank read as a zero retrieved vector, leaving any sensory prediction to the decoder's learned prior; a one-entry bank retrieves its sole value. No capacity limit, eviction or decay is introduced. These conventions make bootstrap and zero-/one-memory cases mathematically total; they are EHP completions of underreported source conditions and must be disclosed as such.

The action-conditioned positional recurrence is owned by [MC-06](../../mechanisms/recurrence/action-conditioned-recurrence.md): with positive integer $d_e$ and a nonempty finite interpreted action domain, tanh is fixed for the initial supported profile and one learned $W_a\in\mathbb R^{d_e\times d_e}$ per action is supplied by composition. The mechanism performs no sensory correction and writes no experiential memory; TEM-t owns the bank and decoder.

**TEM-t objective configuration:** The two predictive/corrected categorical terms and positional terms above retain their scientific meanings. Coefficients $\lambda_e,\lambda_s,\lambda_W$ are explicitly supplied finite nonnegative dimensionless effective settings, with zero disabling the respective term and no implicit numerical default. Within one sequence/window the categorical and positional losses sum over actual transition destinations; squared norms sum over their components. For $b$ actual sequences with equal effective window length, the selected EHP objective is

$$
L_{\mathrm{batch}}=\frac1b\sum_{i=1}^{b}\sum_{t\in I_i}\ell_{i,t}+\lambda_W\|\theta\|^2,
$$

where $\ell_{i,t}$ contains the selected two categorical losses and positional regularizers, and $I_i$ contains exactly the actual transition destinations in that window. The parameter regularizer applies once per batch objective, not per time position or sequence. Do not divide temporal sums by window length: shorter final windows have fewer temporal contributions. Batch normalization uses actual $b$, not configured maximum $B$. Ordinary Adam's coupled weight decay is separately identifiable from this explicit objective regularizer; neither is silently substituted for the other. Adam, defaults, constant rate and optional global clipping follow the [learning procedure](../../learning/procedure.md); their selection is EHP-defined, not recovered original TEM-t behavior.

**Initial-observation applicability:** $O_0$ initializes/assimilates the learned positional prior and empty bank before any movement prediction. It is not a transition destination and contributes neither a scored next-observation prediction nor an invented initial PI-consistency/corrected loss. Temporal terms apply to $O_1,\ldots,O_N$ after each actual transition. The first transition's graph may differentiate back through permitted initialization/prior and admitted values within its window; initialization is not a separate optimizer step or target occurrence. Explicit parameter regularization applies once to each nonempty training batch as above. An initialization-only history has no movement learning example and cannot justify an optimizer commit by this profile; acquisition of such a history remains distinct. Additional initialization objectives require separately identified scientific definition, not an implicit auxiliary loss.

**Acceptance:** Distinguish prediction-before-assimilation from corrected reconstruction; test zero, one and several admitted memories; duplicate versus aliased-but-distinct conjunctions; causal reads; logarithmic scale changes; paired key/value preservation; reset versus truncation; and gradients through reads versus fixed admission gates. Exact source thresholds and initialization remain blocked for a stronger author-code-reproduction claim.

## Reference fidelity boundary

This member shall be identified as the EHP-defined TEM-t operational member derived from the published formulation. Its computation and attributed published principles require verification; exact original author-code correspondence and original experimental-result reproduction are outside initial acceptance, and no exact published-results reproduction is claimed for this member. A later recovered author implementation can be compared without silently changing retained EHP results.

The fidelity boundary is bounded on both sides: the unavailable publication-run provenance and source conventions are a declared limitation rather than an invitation to invent them; and the EHP completions (additive normalization epsilon, the specific admission predicate, the bootstrap and empty-bank conventions) are disclosed as completions, not attributed to the authors. Publication alternatives — sensory-only landmark retrieval, other temperature laws, alternative gate architectures — do not become supported configuration merely by being described. The equations define the configurable scientific family without asking logical designers to reconstruct the paper; the operational member is selected; exact author-code correspondence remains outside initial acceptance. Verification intentions are in [TEM-t verification](verification.md).

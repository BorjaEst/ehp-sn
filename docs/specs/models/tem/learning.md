# Learning

**Specification ID:** `models.tem.learning`  
**Depth:** D2 logical and scientific definition.

TEM learning combines predictive parameter learning with associative acquisition. The predictive objective and its gradient pathways are model-owned; optimizer, batching and budget execution belong to the [learning procedure](../../learning/procedure.md) and the experiment. The defining distributions and retrieval laws are in [TEM scientific formulation](formulation.md); state effects are in [TEM state and lifecycle](state-lifecycle.md); parameter domains and presence are in [TEM configuration](configuration.md).

## Predictive learning

**MCFG-01f — Proposed objective configuration:** Retain the equations, masking and reductions below. Ordinary TF1 enables `lx_p`, `lx_g`, `lx_gt` (the three sensory losses), `lp` (conjunctive consistency), `lg` (structural consistency), `lg_reg` (structural L2) and `lp_reg` (conjunctive L1), plus `lp_x` (sensory-cued consistency) only with correction. `weight_reg` is disabled in the ordinary spatial reference; its existing explicitly enabled variant remains separate.

At arrival $t$, three sensory distributions are distinguished: reconstruction from inferred $p_t$, retrieval from inferred $g_t$, and retrieval from $g_t^{PI}$ predicted before seeing $x_t$. Only the last is a next-observation prediction for Arena. Computing all three in one function does not authorize exposing $x_t$ to the predictive path through a current-step write or shared correction state.

The general variational training objective minimizes negative ELBO:

$$
\sum_t\mathbb E_q[-\log p_\theta(x_t\mid p_t)
+\log q_\phi(p_t\mid x_{\le t},g_t)-\log p_\theta(p_t\mid M_{t-1},g_t)
+\log q_\phi(g_t\mid x_{\le t},M_{t-1},g_{t-1},a_t)-\log p_\theta(g_t\mid g_{t-1},a_t)].
$$

The deterministic reference instead combines sensory cross-entropies for the three paths, $\|p_t-\hat p_t\|^2$, $\|g_t-g_t^{PI}\|^2$, optional $\|p_t-p_t^x\|^2$, structural L2 and conjunctive L1 penalties; enabled weight regularization is additional. Squared-error reduction, coefficients and enabled terms are declared, not inferred from the word TEM. A deterministic squared-error surrogate is not an exact stochastic ELBO optimization.

## Model learning objectives

For the inspected TF2 account, let $v_{bt}$ be its visited-state training mask, $Z_t=\sum_bv_{bt}+\epsilon$, window length $B$ and update index $u$. Its objective is

$$
\sum_{t,b}\frac{v_{bt}}{BZ_t}\left[\sum_{j\in\{p,g,gt\}}\operatorname{CE}(x_{bt},\hat x_{bt}^{j})
+\tfrac12a_u(\|p-\hat p\|^2+\|g-g^{PI}\|^2+c_u\|p-p^x\|^2)
+\rho_g(u)\|g\|_2^2+\rho_p(u)\|p\|_1\right]+\mathcal R_W,
$$

restricted to enabled terms. Here $a_u=\min((u+1)/2000,1)$, $c_u=\operatorname{sigmoid}(u/200)$, $\rho_g(u)=0.01[1-\min((u+1)/40000000,1)]$ and $\rho_p(u)=0.02[1-\min((u+1)/4000,1)]$ in that ordinary default. Remembering and forgetting multipliers ramp as $\min((u+1)/16000,1)$ and $\min((u+1)/200,1)$. Optional $\mathcal R_W$ is $0.001/B$ times the sum of half squared non-bias weights. The inspected helper defines squared error as half the sum of componentwise squares, as written above; any task-specific reward multiplier must also be retained for code-fidelity comparison. Training masks are learner/evaluator permissions, not model inputs.

In a modified profile, term activation is explicit; active penalty coefficients are finite nonnegative reals and active ramp/decay lengths positive integers, with inactive coefficients and schedules omitted. The existing schedule forms and source-counter semantics are preserved, including correction's conditional multiplier; term activity is never inferred from a nonzero coefficient.

## Associative learning

Associative acquisition is a scientific memory write, not an optimizer step: it changes environmental knowledge even when the update consists only of forgetting. TEM owns the following selections and their invocation; generic coefficient domains, masks and consolidation profiles remain at the [oriented associative update](../../mechanisms/memory/associative/oriented-update.md).

| Logical setting              | Domain / units                                                                                                                | Presence and default                                                                 | Owner / meaning                                                                                            |
| ---------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------- |
| Base coefficients            | Corresponding retention/remembering domains; dimensionless                                                                    | Required; no universal default                                                       | Model supplies constant values or ramp targets.                                                            |
| Coefficient policy           | Constant or linear ramp                                                                                                       | Required explicit selection; no default                                              | Model computes effective coefficients; the mechanism neither owns nor advances a training counter.         |
| Ramp lengths                 | Positive integers; declared training-progression units (source windows for TF1, optimizer updates for the stated TF2 profile) | Required separately for each coefficient under linear ramp; omit for constant policy | Model declares counter identity, origin and advancement.                                                   |
| Consolidation window $B$     | Positive integer; environmental steps                                                                                         | Required for window-based execution; no default                                      | Model declares when accumulated contributions enter carried memory, including any partial-window boundary. |
| Gradient detachment boundary | Declared reference-compatible boundary                                                                                        | Required where applicable                                                            | Model and learning procedure preserve within-window derivatives and scoped carry detachment.               |

**Model-owned coefficient selection:** Constant selection uses the supplied base coefficients. Linear ramps use $c(u)=c_{\mathrm{base}}\min((u+1)/R_c,1)$ for each coefficient $c\in\{\lambda,\eta\}$, with declared nonnegative integer training-update index $u$ and positive ramp length $R_c$. This is not the environmental movement counter. The inspected ordinary TF2 profile supplies $\lambda_{\mathrm{base}}=0.9999$, $\eta_{\mathrm{base}}=0.5$, $R_\lambda=200$ and $R_\eta=16000$; these values are not generic mechanism defaults.

The source-reconciled TF1 profile also identifies linear memory ramps with targets 0.9999/0.5, lengths 200/16,000 source windows and matrix bound 1. These values are not TF2-exclusive; matching numerical values do not erase counter, window or execution differences. TF1's ordinary 25-step blocks and source-window progression are preserved separately from the TF2 75-step, update-indexed profile.

## Memory consolidation

Consolidation here means incorporating accumulated associative contributions into carried memory, not biological hippocampal–cortical consolidation, which remains outside initial scope. Within a truncated window the fast-memory factor banks implement the same oriented outer products; consolidation applies forgetting powers and clipping at the truncation boundary. Clipping is nonlinear, so consolidation timing changes the formulation: stepwise clipping and boundary clipping are not interchangeable.

A preservation phase prohibits acquisition, forgetting and any consolidation operation that would modify retained content, including pending factors or clipping. Setting $\eta=0$ alone is insufficient, and even $\lambda=1,\eta=0$ does not authorize content-changing boundary clipping. The model coordinates new-environment reset, same-environment carry and truncation ([TEM state and lifecycle](state-lifecycle.md)); truncation is not erasure.

## Credit assignment

Gradient flows through recurrent inference, attractor computations and within-window memory writes into learned parameters. Fast-memory entries are forward state, not independent optimizer parameters. Nonoverlapping truncated-BPTT windows carry the actual structural, sensory and memory values but detach their gradients at the boundary.

Attributable signals are restricted by construction:

- Only the pre-observation predictive path supplies the next-observation prediction loss; corrected reconstruction is not relabeled as withheld-target prediction.
- Correction diagnostics (retrieved structural magnitude and reconstruction error) are stop-gradient inputs to the uncertainty networks; the networks' parameters remain trainable.
- Generative uncertainty is computed but, in the ordinary deterministic path, unused for prediction, so it need not receive the inference uncertainty network's learning signal. The two uncertainty networks are not automatically tied.
- Training masks restrict which positions and lanes contribute; they are permissions, not model inputs, and do not become labels.

A deterministic squared-error surrogate does not reproduce the stochastic ELBO's variational credit assignment, and no numerical equivalence follows from a plausible loss curve.

## Parameter-update coordination

LP-01 is the selected procedure for TEM predictive learning: stateful predictive learning and associative acquisition with nonoverlapping truncated BPTT over the objectives above. Required inputs are an identified reference formulation, a positive batch size and a finite training budget; fixed windows, coefficients, optimizer epsilon convention, source rate counter, clipping and reductions resolve to the selected profile rather than to cross-reference fallback.

**Reference execution conditions (TF1 ordinary released-code conditions, source preset selections, not universal TEM/EHP defaults):**

| Setting                          | TF1 supported reference meaning / conditions                                                                                                                                                                                                                                                                   |
| -------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Window and batch                 | Fixed full 25-transition windows, ordinary batch preset 16. Another positive batch size is a disclosed run condition only with compatible lane/state/reference reduction semantics. No automatic short window, padding or tail dropping.                                                                       |
| Optimizer                        | TensorFlow-style Adam with explicit first moment 0.9 and API-default second moment/epsilon; no optimizer weight decay. Objective weight regularization is separate.                                                                                                                                            |
| Schedule                         | At nonnegative source window index $r$, $\ell(r)=\max((9.4\cdot10^{-4}-8\cdot10^{-5})0.5^{r/4000}+8\cdot10^{-5},8\cdot10^{-5})$. The initial source index is 0.                                                                                                                                                |
| Clipping                         | Each non-None variable gradient independently clipped to L2 norm 2 before applying gradients; not global clipping.                                                                                                                                                                                             |
| Commit mapping                   | One optimizer application per complete training window batch. Source save/link-inference windows carry forward model state without applying an optimizer update.                                                                                                                                               |
| Reduction                        | For each time position, sum each applicable visited-lane loss and divide by visited-lane count plus $10^{-8}$; then divide the accumulated window objective by 25. No visited lanes means zero contribution for that position, not a fabricated label or arbitrary batch mean.                                 |
| Temporal and latent coefficients | Temporal multiplier $\min((r+1)/2000,1)$; optional positional-correction multiplier $\operatorname{sigmoid}((r-400)/200)$; structural L2 coefficient $0.01[1-\min((r+1)/40000000,1)]$; conjunctive L1 coefficient $0.02[1-\min((r+1)/4000,1)]$. Squared-error helper is half the sum of componentwise squares. |
| Optional weight penalty          | Explicit enabled/disabled model objective selection; enabled source penalty is $0.001$ times the sum of half squared non-bias weights, once before window division. Inactive terms have no active coefficient.                                                                                                 |

The reference execution loop generates histories as complete windows. Its index $r$ advances for every processed window, including non-training save/link-inference windows; Adam's internal moment/update count advances only on optimizer applications. Both counters and their declared correspondence are preserved on continuation; re-indexing the source schedule solely by committed updates changes conditions if those non-training windows occur. The exact source run's selected window types and order are experiment inputs, not an automatically invented periodic learning phase.

**Adam fidelity qualification:** The source supplies only `beta1=0.9`; its omitted second moment and epsilon resolve through the identified TensorFlow API, which uses $\beta_2=0.999$, $\epsilon=10^{-8}$ and applies epsilon to the uncorrected second-moment denominator, with a bias-corrected effective rate. The reference-compatible logical member identifies that API convention explicitly; it is not the common ordinary-Adam epsilon placement. A native PyTorch optimizer may substitute only if it preserves the selected law or is disclosed as an adaptation; no new native TensorFlow dependency is introduced. The original complete dependency lock and run artifacts remain unavailable, so these documented API semantics do not prove historical numerical equivalence — a reproduction-evidence limitation, not permission to leave the epsilon convention unspecified.

**Acceptance obligations (specified checks, not executed results):** Independently assess causal predictive-pathness; normalized precision fusion; five-stream influence and stopping; oriented outer-product equivalence; no write before prediction; through-memory gradients inside a window and detached carry across windows; visited-state loss masking; and separate environment, memory and parameter resets. The published stochastic model and deterministic surrogate, TF1/TF2 settings, hierarchy variants and paper/code objectives remain identified. This supplies the logical computations; numerical tolerances, concrete parameter layouts and executable comparisons are detailed-design work. Neither reference implementation was trained or executed here.

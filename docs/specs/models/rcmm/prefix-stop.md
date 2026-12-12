# Prefix/STOP baseline

**Specification ID:** `models.rcmm.prefix-stop`  
**Depth:** D2 logical and scientific definition.

This document retains the pre-controller TEM-t/GRU prefix/STOP completion of RCMM as a **historical comparison only**. It is not the corrected initial scientific contract, and its restrictions do not govern the integrated formulation ([scientific formulation](formulation.md#selected-scientific-scope)).

## Scientific formulation

The baseline composes TEM-t-derived representation, positional prediction and correction and experiential-memory computations from the selected EHP TEM-t operational member with GRU-based recurrence and movement and completion readouts. TEM-t-derived computations and GRU recurrence are selected mechanisms within RCMM, not its scientific identity. Structural computation represents and predicts spatial relationships, associative memory acquires and retrieves environmental knowledge, and recurrent reasoning is investigated for learning dependencies, maintaining relevant context and constructing solutions. These are scientific responsibilities, not claims that separate latent coordinates or modules implement separate cognitive functions. Use of these computations within RCMM goes beyond the TEM-t reference formulation; it is not a capability established by the TEM-t paper and does not make RCMM a TEM-t variant.

## Computational architecture

Acquisition replays only actual $O_0,A_0,O_1,\ldots,O_T$ through TEM-t prediction, correction and admission, retaining the compatible bank $\mathcal B_T$, corrected endpoint $e_T$ and actual endpoint sensory encoding $x_T$. Learned parameters are frozen during this bounded acquisition. Query initialization restores that endpoint set, sets hypothetical position $u_0=e_T$, learned reasoning carry $w_0=0$ and an empty movement prefix. Endpoint category information is a permitted observation, not an externally supplied semantic-progress state; no physical-position identifier, semantic graph or external goal vector is supplied, and fixed-goal completion is learned in the parameters.

With fixed parameters $\Theta=(\theta,\psi)$ and the acquired bank,

$$
r_k=\operatorname{Read}_x(u_k,\mathcal B_T),\qquad
\ell_k=f_\psi([u_k,w_k,r_k,x_T])\in\mathbb R^5,\qquad
\pi_\psi(\cdot\mid u_k,w_k,r_k,x_T)=\operatorname{softmax}(\ell_k).
$$

The model-owned affine readout supplies four movement logits and one completion/stop logit. Its completion estimate is $C_\psi=\operatorname{sigmoid}(\ell_{k,stop})$; the five-action policy supplies the relative stop probability. These quantities need not be equal and neither is oracle completion. For a selected movement $\hat a_k$,

$$
u_{k+1}=\tanh(u_kW_{\hat a_k}),\qquad
r_{k+1}=\operatorname{Read}_x(u_{k+1},\mathcal B_T),\qquad
v_{k+1}=[u_{k+1},r_{k+1},x_T,\operatorname{onehot}(\hat a_k)].
$$

The movement encoding has four interpreted coordinates; GRU vectors are columns and row-valued positional and retrieval features are transposed consistently when concatenating. Input dimension is derived as $d_v=d_e+d_r+d_x+4$. No true or externally computed semantic-progress state enters these features; learned recurrence, retrieval and readouts must discover useful context and no advancement rule is inserted. Stop has no movement transition. Reasoning position and working state are transient: $\mathcal B_k=\mathcal B_T$ and $\Theta_k=\Theta_T$ throughout a query. Retrieved predictions are estimates, not actual observations: no actual-observation correction, imagined admission, replacement, decay, query-driven re-embedding or parameter update is permitted.

## Prefix construction

The prefix is an append-only movement sequence built from the policy's selected movements, interpreted by the task from the acquired endpoint. It is not a history of committed environmental movements, and no physical movement is executed. The retained endpoint set, bank and parameter context are fixed for the whole rollout.

## Movement and STOP prediction

The policy is a five-action categorical distribution: four interpreted hypothetical movements and STOP. Greedy action selection was selected for initial independent evaluation, with categorical sampling supported for declared stochastic investigations and future separately defined policy-gradient learning. Equal greedy logits use the first action in a fixed declared total ordering of all five interpreted actions. Beam search, oracle-assisted selection, externally imposed semantic action masks and completion-threshold termination overrides are unsupported in this baseline.

## Execution contract

The historical execution contract (S7-04a–d) is retained as baseline provenance:

- **Action selection.** Greedy or categorical sampling under the declared profile; neither moves in the environment.
- **Learned STOP semantics.** STOP participates in the same categorical distribution as movements; the completion sigmoid remains a supervised prediction and never independently triggers termination. STOP submits the current plan without another movement or recurrent transition; task completion is determined independently by the evaluator.
- **Reasoning budget.** A required positive integer $B$ counts policy decisions including both movements and STOP, not movements alone. Query initialization consumes zero decisions; retrieval and recurrent computation associated with a decision are included, not separately counted; independent evaluation consumes zero. With $K$ consumed decisions and $N$ movements, policy STOP has $K=N+1\le B$ and budget exhaustion has $K=N=B$. At most $B-1$ movements can precede learned STOP, or $B$ movements can be submitted without it.
- **Termination precedence and output.** Initialize $K=0$. While $K<B$, select one action and increment $K$ once. Process the decision completely: STOP terminates as learned stop, including at $K=B$; otherwise append the movement and complete its hypothetical transition before another decision is allowed. A final movement at $K=B$ terminates as budget exhausted. Never synthesize STOP beyond the budget or repair, replace or select a better prefix. Submit the complete uncorrected movement prefix with its termination context; interruptions and errors are separate outcomes.
- **Independent output evaluation.** The task interprets the submitted route from the actual endpoint under its validity, first-full-completion and optimality definitions. Predicted completion, selected STOP, budget exhaustion and actual task completion remain distinct. A valid complete plan can end by learned STOP or budget exhaustion; the latter lacks learned termination. Prospective solution competence and learned termination competence are assessed separately.

| Policy decisions with $B=4$ | $K$ | $N$ | Termination       | Budget attained |
| --------------------------- | --- | --- | ----------------- | --------------- |
| STOP                        | 1   | 0   | Policy stop       | No              |
| R, U, STOP                  | 3   | 2   | Policy stop       | No              |
| R, U, R, STOP               | 4   | 3   | Policy stop       | Yes             |
| R, U, R, L                  | 4   | 4   | Budget exhaustion | Yes             |

## Learning objectives

The baseline uses whole-route likelihood including termination and task-owned completion targets. For reference movements $a_0^*,\ldots,a_{n-1}^*$ and $a_n^*=\mathrm{stop}$,

$$
\pi_\psi(\tau^*\mid\mathcal B_T,e_T,x_T)=\prod_{k=0}^{n}\pi_\psi(a_k^*\mid u_k^*,w_k^*,r_k^*,x_T),\qquad
L=-\log\pi_\psi(\tau^*\mid\mathcal B_T,e_T,x_T)+\lambda_CL_C+\sum_{j\in\mathcal D}\lambda_jL_j.
$$

Starred states are model-computed recurrence along the reference movement prefix, not task-truth states or oracle sensory inputs. For $n=0$ the likelihood is the initial stop probability. $L_C$ is binary cross-entropy for the completion sigmoid: prefixes before the reference's first full completion have target 0 and its completed endpoint target 1. Coefficients are finite nonnegative effective settings; enabled objectives require positive weight and disabled terms are absent. $\mathcal D$ identifies explicitly selected auxiliary prediction objectives; the supported binary semantic diagnostics use a model-owned affine scalar readout and binary cross-entropy against authorized task labels. Admissibility and chosen advancement are different target meanings and must not collapse into one label.

For each complete reference query $i$, route loss sums negative log likelihood over its $n_i$ movements and final stop, including $n_i=0$. Completion targets occur at its $n_i+1$ reference prefixes. The batch objective is the mean over actual complete queries of route loss plus weighted completion and diagnostic means; route loss is not normalized by token count. A batch missing mandatory route, stop or completion supervision is invalid, and an entirely empty authorized learning population cannot create an update. An investigation requiring an entire $n$-movement reference and STOP within the inference budget requires $B\ge n+1$; an incompatible condition is rejected rather than silently truncated.

## Comparison boundary

The baseline's append-only restrictions, decision counts, STOP loss and scoped closure do not govern the corrected integrated formulation. It executes no environmental movement, admits no predicted experience and supplies no controller contract. Its trained parameters are not a cognitive controller, and its movement and completion head does not define a complete revisable decoder. Complete-model substitutions, frontopolar integration and the optional categorical-state mechanism remain outside the selected initial composition. TEM can separately replace acquisition and retrieval only with declared attractor, forgetting and retained-state controls; HRM alone supplies no acquired environmental bank and requires a separately defined adaptation as a reasoning controller.

# Learning

**Specification ID:** `models.hrm-act.learning`  
**Depth:** D2 logical and scientific definition.

HRM-ACT learning combines reference supervised segment learning with reference adaptive-computation learning. Optimizer execution, batching and budget accounting belong to the [learning execution](../../learning/execution.md); this document owns the model's objectives and update meaning.

## Reference learning procedure

Each segment produces a supervised loss over its decoded cells and a halt/continue loss over its control decision. Segment losses cause optimizer steps as execution proceeds. The released training configuration uses Stablemax for the supervised loss, exact-label correctness as the halt reward signal, a no-gradient lookahead target and one half-weighted halt/continue loss; it uses the authors' Adam-atan2 for network parameters and sparse SignSGD for the shared puzzle embedding. These are the reference procedure, not general HRM defaults.

## Solution prediction objective

The released configuration uses Stablemax rather than softmax. With $s(z)=z+1$ for $z\ge0$ and $s(z)=1/(1-z)$ otherwise, $P_j(c)=s(z_{jc})/\sum_a s(z_{ja})$. The code adds a tiny epsilon in the negative branch. Argmax is unchanged because $s$ is increasing. For nonignored label indices $I_b$, the per-segment sequence loss is

$$
\sum_b|I_b|^{-1}\sum_{j\in I_b}-\log P_{bj}(y_{bj}).
$$

All 900 MazeHard cells are scored in the unpadded source problem; blank floor and wall correctness is not omitted merely because only the route is scientifically interesting. Softmax cross-entropy is a supported configured alternative, not the released MazeHard default.

## Adaptive computation objective

The released combined loss for segment $k$ is

$$
L_k=L_{seq,k}+\tfrac12\left[\operatorname{BCEWithLogits}(u_k^h,C_k^{ref})+\operatorname{BCEWithLogits}(u_k^c,G_k^c)\right],\qquad
C_k^{ref}=\mathbb 1[\forall j\in I:\arg\max_a z_{ja}=y_j].
$$

The Q terms are summed over samples and the training loop divides the combined loss by global batch size before distributed gradient reduction. The fixed $\tfrac12$ weighting is a source-specific detail not supplied by the paper's generic combined-loss expression. Reward on halt is reference exact-label correctness; continue has zero immediate reward. A no-gradient extra next-segment computation supplies

$$
G_k^c=\begin{cases}Q_{k+1}^h,&k\ge M_{\max},\\ \max(Q_{k+1}^h,Q_{k+1}^c),&k<M_{\max}.\end{cases}
$$

The lookahead is a target computation, not an extra committed reasoning segment. There is no replay buffer and no separate target network. The paper's $N_{max}$ notation in this target corresponds to the segment-limit condition; it does not change $N$, the number of cycles inside a segment. For $M_{\max}=1$ the continue-target loss is omitted.

## Credit assignment

Within each segment, all but the final low update and the final high update run without gradient recording. The differentiable path is output head → final high state → final low state → input embedding, with direct local parameter derivatives. Carried high and low states are detached before the next segment; no gradient flows through earlier segments and there is no full recurrent backpropagation through time. An implicit fixed-point derivation motivates the approximation but establishes neither convergence of a finite run nor equality to the full gradient. Replacing this by full backpropagation through time is an explicit scientific modification.

## Iterative deep supervision

Each committed segment is supervised by its own sequence loss and its own halt/continue loss, so refinement across segments is learned from segment-local supervision rather than from a single terminal loss. Intermediate segment predictions assess refinement; they do not guarantee monotonic improvement, and no monotonicity is claimed.

## Parameter-update coordination

Network parameters and puzzle embeddings form disjoint parameter sets with separate optimizers. For network gradient $g_u$ the inspected Adam-atan2 applies

$$
\theta_u=(1-\ell_u w)\theta_{u-1}-\frac{\ell_u}{1-\beta_1^u}\operatorname{atan2}\!\left(m_u,\sqrt{v_u}/\sqrt{1-\beta_2^u}\right),
$$

with its bias correction outside the arctangent for the first moment; substituting another Adam-atan2 formula need not be equivalent, and the optimizer has no ordinary Adam epsilon. The shared puzzle embedding uses sparse SignSGD on the aggregated gradient with decoupled weight decay: only addressed rows receive decay and the sign update, and absence of a sparse entry is not an invented zero-gradient dense update. The released MazeHard configuration uses $\beta_1=0.9$, $\beta_2=0.95$, learning rates $10^{-4}$, weight decay 1, 2000-step warmup and a constant post-warmup rate. At update index $u=1,2,\ldots$ the rate is the base rate times $u/W$ while $u<W$ and the base rate thereafter; $W=0$ disables warmup, resumption restores the counter rather than warming up again, and the reference adds no clipping.

Maximum update workload is derived from configured epochs, metadata total groups and mean examples per group divided by global batch size. The source epoch setting is a workload conversion, not proof that each active-slot segment is an independent problem or a conventional complete traversal; the metadata, counter origin and conversion remain identifiable and a positive resulting workload is required. New slot admissions, continued segments and lookahead remain separately countable. An explicit EHP update budget may cap this workload without silently changing reference exposure or relabelling it as epochs of independent problems ([learning execution](../../learning/execution.md#training-budgets)).

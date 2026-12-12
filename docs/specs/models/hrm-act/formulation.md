# Scientific formulation

**Specification ID:** `models.hrm-act.formulation`  
**Depth:** D2 logical and scientific definition.

HRM-ACT is EHP's hierarchical recurrent reasoning model with learned halt/continue control. It is the reference ACT baseline for adaptive computation and the reference comparator for the HRM-RL controller investigation.

## Scientific definition

HRM-ACT computes a solution iteratively: a finite segment performs coupled low- and high-level recurrent updates, a categorical head decodes a native solution after each segment, and a halt/continue head decides whether another segment executes. Inner hierarchical computation, outer segment coordination and adaptive stopping are distinct responsibilities and are kept distinct in specification, state and learning.

The selected EHP realization objective is to independently realize hierarchical recurrence, iterative refinement, deep supervision and adaptive computation using the common PyTorch foundation. The released computation is the initial scientific reference, not a required software architecture; justified reuse follows the [mechanism contract](../../mechanisms/contract.md), and consequential changes follow the [model contract](../contract.md#reference-fidelity-and-adaptation).

## Scientific foundations

The model is based on Wang et al. (2025), _Hierarchical Reasoning Model_, with the official implementation at inspected revision `ac15626f8db096a63c775b84c9dc868776a6feda`. The inspected revision is a precise inspection basis, not evidence of the original training run's complete dependency lock.

The released computation is the selected initial scientific reference with current-cycle low-state precedence: the high-level update consumes the low state produced in the current cycle, not the preceding cycle's low state as the paper's displayed index suggests. This operational precedence is selected over the publication's index discrepancy ([reference fidelity boundary](#reference-fidelity-boundary)).

The model's scientific position within EHP follows the claim categories of the [model contract](../contract.md#scientific-identity-and-formulation): formulation fidelity, reference computational correspondence, reproduction of findings and benchmark reproduction remain distinct, and no claim of original-run equivalence is made by this formulation.

## Reference formulation

Input tokens $x\in\{0,\ldots,V-1\}^{\ell}$ represent the supplied problem; targets are withheld from input. Learning the problem tokens and a shared puzzle prefix $\tilde x=f_I(x)$ uses token and prefix embeddings with a selected positional encoding. Recurrent states $H,L\in\mathbb R^{(\ell+\ell_{prefix})\times d}$ constitute the working computation; segment count $k$, halt flags and the retained current problem constitute the carry. Learned parameters include embeddings, recurrent modules and output and control heads. The initial high and low vectors are persistent randomly initialized buffers, not learned parameters in this release.

With $L_{c,0}=L_{c-1,T}$, a segment performs $N$ cycles:

$$
L_{c,j}=\mathcal F_L(L_{c,j-1}+H_{c-1}+\tilde x),\quad j=1,\ldots,T;\qquad
H_c=\mathcal F_H(H_{c-1}+L_{c,T}),
$$

and each grid-cell output is $\arg\max_c z_{j,c}$ from the final high state through the categorical head. Each $\mathcal F$ is a stack of noncausal attention and SwiGLU blocks with post-residual RMS normalization; the block architecture, positional profiles and fixed attention, feedforward, normalization and recurrence conventions are owned by [MC-10](../../mechanisms/recurrence/hierarchical-recurrence.md). The low state is not zeroed between cycles, so a changed high state changes the low computation's context. Output is an annotated mask, not a trajectory of physical actions; its scientific interpretation belongs to the task ([MazeHard](../../tasks/mazehard.md)).

Adaptive computation compares halt/continue logits subject to an exploratory minimum during training and a maximum segment budget, following [MC-11](../../mechanisms/control/bounded-halting.md). Training exploration, the configured maximum and evaluation-mode behaviour are owned there; the model owns the logits, the segment coordination and the reference stopping semantics.

## Reference fidelity boundary

The reference MazeHard composition uses $d=512$, $N=T=2$, $B_H=B_L=4$, $h=8$, expansion $r=4$, rotary encoding with base 10,000, RMS epsilon $10^{-5}$, a shared 512-dimensional blank puzzle prefix, $M_{\max}=16$, exploration 0.1 and Stablemax supervision. These values identify a reference profile; they are not structural defaults and a changed architecture is recorded as a modified investigation rather than unchanged reproduction.

The released configuration defaults to BF16 forward computation with higher-precision internals, while the EHP selected execution baseline is single-process FP32 ([HRM-RL formulation](../hrm-rl/formulation.md#scientific-definition)). FP32 execution is not numerical reproduction of the BF16 source pathway; a reference-precision execution requires the procedure-specific qualification, and any alternative must disclose its precision difference and substantiate equivalence claims ([configuration](configuration.md#configuration-compatibility)).

Exact initialization equivalence, RNG correspondence, numerical precision, kernel behaviour and checkpoint conformance remain detailed-design and verification obligations. The paper's displayed previous-low index and informal "reset" language cannot silently overwrite the selected operational recurrence ([verification](verification.md)).

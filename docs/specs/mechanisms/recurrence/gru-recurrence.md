# GRU recurrence

**Specification ID:** `mechanisms.recurrence.gru-recurrence`  
**Depth:** D2 logical and scientific definition.

MC-12 owns a declared gated recurrent cell with a fixed gate convention. It is the selected recurrent reasoning mechanism of RCMM ([RCMM formulation](../../models/rcmm/formulation.md#selected-recurrent-mechanism)) and is not a fidelity claim about HRM, PBWM or a native library cell.

## Scientific formulation

For compatible input $v$ and working carry $w$,

$$
z=\operatorname{sigmoid}(W_zv+U_zw+b_z),\qquad
d=\operatorname{sigmoid}(W_dv+U_dw+b_d),\qquad
\tilde w=\tanh(W_vv+U_v(d\odot w)+b_v),
$$

with successor carry $w'=(1-z)\odot w+z\odot\tilde w$. The reset gate multiplies the working carry **before** the recurrent matrix multiplication $U_v$, the gates are sigmoid, the candidate activation is tanh, and the carry is interpolated as a convex combination.

The reset-before-recurrent-matrix convention is motivated by Cho et al. (2014) and is not an HRM or PBWM fidelity claim.

## Information inputs and outputs

Inputs are a compatible feature vector and working carry of required positive integer dimensions, and the learned matrices and biases. The output is the successor working carry in the working-state dimension. The mechanism owns no feature construction, working-state initialization or invocation schedule: the consuming model constructs features, supplies the initial carry and determines when the cell is applied.

## Gated recurrent computation

The cell writes no acquired memory and performs no retrieval, correction or admission. Its coordinates carry no prescribed semantic-state interpretation or simplex constraint; the consuming model defines what the working representation means. Learned recurrence and readouts must discover useful context; no advancement or semantic rule is inserted into the cell.

## State and differentiation

The working carry is transient reasoning state. Gates and the candidate are differentiable, the cell is fully differentiable in its inputs, carry and parameters, and no gradient is applied to any acquired memory through this mechanism. A historical model used $w_0=0$; that initialization is not a universal MC-12 rule. Credit assignment, truncation and update authorization belong to the learning procedures.

## Native implementation equivalence

A native GRU may substitute only with established mathematical equivalence. The native PyTorch documentation places reset after the recurrent affine transform, unlike this selected reset-before formulation. For a coordinate-swap matrix $U$, $d=(1/4,3/4)$ and $w=(1,2)$,

$$
U(d\odot w)=(3/2,1/4),\qquad d\odot(Uw)=(1/2,3/4),
$$

so reset placement is not generally equivalent: this is a constructive algebraic check, not an executed kernel test. Gate complement conventions also differ between libraries. The word "GRU" proves nothing; equivalence requires equation and gradient correspondence, including reset placement and gate complement, established before substitution. Fused substitutions require independent equation and gradient correspondence at detailed design.

## Configuration contract

| Setting                                            | Domain and presence                                                            |
| -------------------------------------------------- | ------------------------------------------------------------------------------ |
| Input dimension $d_v$                              | Required positive integer, or uniquely derived through composition; no default |
| Working-state dimension $d_w$                      | Required positive integer; no default                                          |
| Input matrices $W_z,W_d,W_v$                       | Derived shape $d_w\times d_v$; learned parameters                              |
| Recurrent matrices $U_z,U_d,U_v$                   | Derived shape $d_w\times d_w$; learned parameters                              |
| Biases $b_z,b_d,b_v$                               | Derived dimension $d_w$; learned parameters                                    |
| Gates, activations, reset placement, interpolation | Fixed by the equations above; no alternatives                                  |

Missing required dimensions, incompatible inputs or parameters and unsupported gate or activation alternatives prevent dependent execution. D2 acceptance checks dimensions, reset placement, update convention, differentiability and absence of acquired-memory writes; executable equation and gradient verification are detailed-design obligations ([engineering verification](../../foundations/verification.md)).

## Verification

Discriminating cases: reset-before versus reset-after correspondence; carry interpolation at $z=0$ and $z=1$; dimension and parameter-shape rejection; absence of memory writes; and documented non-equivalence of a native cell until equation-level correspondence is established.

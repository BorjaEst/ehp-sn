# TEM structural propagation

**Specification ID:** `mechanisms.recurrence.tem-structural-propagation`  
**Depth:** D2 logical and scientific definition.

MC-01 owns action-conditioned multiscale structural path integration: a corrected structural state and an arriving movement yield a path-integrated mean and a positive diagonal uncertainty. The law is fixed; its representational dimensions, connectivity and uncertainty profile are configuration ([contract](../contract.md#configuration-responsibilities)).

## Scientific formulation

For stream structural state $g_{t-1}\in\mathbb R^{D_g}$ and arriving movement $a_t$, the path-integrated mean is

$$
\mu_t^{PI}=f_g(g_{t-1}+W_{a_t}g_{t-1}),\qquad
p_\theta(g_t\mid g_{t-1},a_t)=\mathcal N\!\left(\mu_t^{PI},\operatorname{diag}\bigl[(\sigma_t^{PI})^2\bigr]\right),
$$

where $f_g$ clips each component to $[-1,1]$ in the inspected implementations. The residual connection and componentwise clipping are fixed scientific properties, not configuration. The mechanism returns distribution parameters; it does not require latent sampling, and a deterministic realization propagates means.

## Information inputs and outputs

Inputs are a corrected structural state with declared stream interpretation, an interpreted movement from a finite nonempty action domain, and the supplied parameters. Outputs are the path-integrated mean and the positive diagonal standard deviation in the same coordinate domain. The initial prior of a model is a separate boundary supplied by the model, not an invented movement through this mechanism. The movement's identities, not merely its cardinality, determine transition compatibility; physical movement admissibility is task-owned and the action-to-matrix correspondence is binding- or model-owned.

## Multiscale structural representation

Structural state is organized into $F\ge1$ streams with positive integer dimensions $d_g^f$ and total $D_g=\sum_f d_g^f$. Streams are interpreted relatively to the model's learned prior; their coordinates are not physical positions. Connectivity is selected as hierarchical, independent or an explicit Boolean $F\times F$ relation: rows are receiving streams and columns source streams, and allowed blocks expand to a coordinate mask $C_g$. With fine-to-coarse indexing, hierarchical connectivity permits source $f'\ge f$ and independent connectivity permits only $f'=f$. Ordinary spatial reproduction selects hierarchical connectivity; other declarations are identified architectural controls. Connectivity remains fixed within an execution condition and does not change as learned parameters evolve, and it does not silently change a memory mechanism's separately declared retrieval masks.

## Action-conditioned transformation

Exactly two transition parameterizations are supported:

| Profile                  | Fixed defining law                                               | Required configuration and derived dimensions                                                                                                                                                      |
| ------------------------ | ---------------------------------------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Direct action projection | $W_a=C_g\odot\operatorname{reshape}(Uq(a))$                      | Structural dimensions, interpreted action domain, compatible categorical encoding $q$, connectivity; each matrix is $D_g\times D_g$. No action-mixing dimension or hidden bias setting is active.  |
| Mixed-action projection  | $h_a=\tanh(Bq(a)+b)$; $W_a=C_g\odot\operatorname{reshape}(Uh_a)$ | The same declarations plus positive integer action-mixing dimension $d_a$ and a declared hidden-bias convention; output dimension $D_g^2$ is derived. The final projection is linear without bias. |

Both retain the residual connection and clipping. Independently learned action matrices are equivalent only for the corresponding one-hot encoding; direct projection is not the ordinary mixed-action reference setting. Arbitrary transition MLPs, GRU or LSTM replacements and full covariance are not admitted by this contract.

## Residual structural propagation

The update applies the action-conditioned transform to the carried state and adds the carried state before clipping. The inspectable reference supplies the final projection with zero initialization; that is a parameter-initialization profile, not a mechanism guarantee. The structural carry is model-coordinated: the mechanism returns the new mean and uncertainty, and the model decides whether the result is corrected environmental carry or a hypothetical rollout state.

## Structural uncertainty

Two profiles are supported, exactly one per composed invocation.

**State-dependent diagonal.** For each stream with detached input,

$$
h_f=\operatorname{ELU}(B_f\operatorname{sg}(g_{t-1}^f)+b_f),\qquad
\sigma_t^{PI,f}=\exp\{r_\sigma\tanh(U_fh_f+c_f)+o_\sigma\}.
$$

| Setting                         | Domain and presence                                                                                                                    |
| ------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------- |
| Hidden dimension per stream     | Required positive integer $d_\sigma^f$; no integer-multiple restriction                                                                |
| Log-scale multiplier $r_\sigma$ | Required positive finite real                                                                                                          |
| Log-scale offset $o_\sigma$     | Required finite real                                                                                                                   |
| Input and output widths         | Derived as $d_g^f$ each                                                                                                                |
| Architecture and gradients      | Fixed ELU hidden, tanh output, exponential transformation, diagonal covariance and detached input; network parameters remain trainable |

For finite inputs and parameters the exponential law is strictly positive; the transformation's theoretical limiting bounds are $e^{-8}<\sigma<e^{4}$ before correction-specific additions, which are mathematical limits, not floating-point tolerances. Underflow and overflow handling remain numerical-fidelity obligations.

**Fixed diagonal.** A required positive finite scalar standard deviation or a compatible positive finite diagonal vector of length $D_g$. Network-only settings are inactive for this profile; the fixed standard deviation is inactive for the state-dependent profile. Positive diagonal uncertainty is mandatory in both profiles; deterministic means do not authorize omitting uncertainty.

Separately parameterized generative and inference uncertainty networks are not automatically tied; that distinction belongs to the consuming model profile.

## State and differentiation

The mechanism owns no persistent acquired-memory write. Its structural carry is model-coordinated, its uncertainty networks receive detached structural input, and differentiation follows the selected realization and enabled parameters. The initial prior is supplied by the model on new-environment initialization and is not a fictional movement. Memory writes, correction and model-specific loss composition belong to the consuming model.

## Configuration contract

Every active value is required unless uniquely derived or established by a selected reference profile. Missing, unknown, inactive, unsupported, nonfinite or incompatible settings prevent dependent execution and identify the violated condition ([configuration](../../foundations/config.md)). Required values may be supplied by the model composition; derived dimensions are not independently adjustable. Learned matrix and network values are parameters, not static configuration. No mechanism-level default is supplied.

## Verification

D2 acceptance checks: action-to-matrix correspondence; connectivity direction and stream interpretation; the mixed-action bias convention; state-dependent versus fixed uncertainty profile exclusivity; rejection of inactive settings; positive uncertainty under valid inputs; componentwise clipping; no fabricated movement at initialization; and the absence of memory writes. Numerical conformance, gradient behavior and floating-point stability are detailed-design and verification obligations ([engineering verification](../../foundations/verification.md)).

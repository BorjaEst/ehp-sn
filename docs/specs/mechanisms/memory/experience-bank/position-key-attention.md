# Position-key sensory attention

**Specification ID:** `mechanisms.memory.experience-bank.position-key-attention`  
**Depth:** D2 logical and scientific definition.

MC-08 retrieves sensory values from a [paired experiential bank](paired-bank.md) by attention over shared positional keys. It is a read: it preserves the bank and its parameters.

## Scientific formulation

For a compatible positional query $e$, bank $(E,V)$ of $n$ admitted conjunctions and shared positional projection $W_e$,

$$
\operatorname{Read}_x(e,\mathcal B)=\operatorname{softmax}(\beta(n)k(e)K^{\mathsf T})V,\qquad k(e)=\operatorname{LN}_0(e)W_e,\qquad \beta(n)=\beta_0\log n,
$$

with the conventional $1/\sqrt{d_k}$ absorbed into $\beta_0$. Only already admitted sensory values enter $V$; future observations and withheld targets are absent. A fixed temperature in place of $\log n$ changes memory-count dependence and is a different law.

## Information inputs and outputs

Inputs are a positional query with declared interpretation, a bank whose entries share that positional interpretation and a compatible key projection, and the normalization and scale settings. The output is the retrieved sensory vector in the value representation. Query and key share the positional projection; sensory values use a distinct projection when a projection is used at all.

## Query and key transformation

The selected EHP member uses identity sensory values for the controlled categorical regime, so $V$ contains the present one-hot categorical vectors; the mechanism does not introduce a trainable value projection. The key transformation is the shared positional projection $W_e$ applied after positional normalization. The sensory decoder that interprets a retrieved vector remains separately identified and is not part of this mechanism.

## Positional normalization

The member uses fixed identity-affine positional z-score normalization over the features of each positional vector, with population variance,

$$
\mu(e)=\frac1{d_e}\sum_{j=1}^{d_e}e_j,\qquad v(e)=\frac1{d_e}\sum_{j=1}^{d_e}(e_j-\mu(e))^2,\qquad
\operatorname{LN}_0(e)=\frac{e-\mu(e)\mathbf 1}{\sqrt{v(e)+\epsilon_{\mathrm{norm}}}}.
$$

There are no trainable affine scaling or bias terms. Positive finite $\epsilon_{\mathrm{norm}}$ is required with no implicit default, and it is the same effective quantity used by [MC-09](joint-cue-landmark-retrieval.md). Constant vectors produce zero normalized features. Additive epsilon inside the square root is a selected EHP operational completion, not a recovered TEM-t author-code convention; admission stabilization $\epsilon_{\mathrm{cos}}$ and retrieval normalization $\epsilon_{\mathrm{norm}}$ are independently identifiable quantities.

## Memory-count attention scaling

The base scale $\beta_0=1/\sqrt{d_k}$ is derived from the key dimension and is not independently configurable. The logarithmic memory-count multiplier $\beta(n)=\beta_0\log n$ gives uniform attention for $n=1$, which correctly reads the sole value, and preserves the paper's declared memory-count dependence.

## Sensory retrieval

The read is one softmax retrieval iteration over the existing bank. Generative and corrected reads may both use this mechanism, but their banks, parameters and invocation points must correspond. Retrieval must not read a value admitted from the current target before the corresponding prediction is submitted.

## Empty-bank behavior

An empty bank returns a zero retrieved vector without evaluating $\log 0$, leaving any sensory prediction to the decoder's learned prior. A bank with a single entry returns that entry's sensory value. These conventions make the zero- and one-memory cases mathematically total; they are EHP completions of underreported source conditions and are disclosed as such.

## State and differentiation

The bank and parameters are preserved; attention scores are transient. Differentiation flows through the query, permitted keys and values and the projections; the member introduces no admission decision here. Memory writes belong to [admission](bank-admission.md).

## Configuration contract

| Parameter or setting                             | Admissible domain                 | Presence and default                        |
| ------------------------------------------------ | --------------------------------- | ------------------------------------------- |
| Positional dimension $d_e$                       | Positive integer                  | Required or composition-derived; no default |
| Key dimension $d_k$                              | Positive integer                  | Required; no default                        |
| Sensory value dimension $d_v$                    | Identified vocabulary cardinality | Derived; not independently configurable     |
| Normalization epsilon $\epsilon_{\mathrm{norm}}$ | Positive finite real              | Required; no default                        |
| Base attention scale $\beta_0$                   | $1/\sqrt{d_k}$                    | Derived; not independently configurable     |

Reject missing, nonpositive or nonfinite epsilons; missing or invalid dimensions or vocabulary; incompatible positional and key dimensions or categorical identities; and independent overrides of derived values.

## Verification

Review cases: empty, sole-entry and multiple-entry reads; constant vectors including $d_e=1$; derived logarithmic scale for $n=1$, $n>1$ and large $n$; incompatible normalization or key mappings; and uniform attention at $n=1$. Numerical stabilization and executable conformance remain detailed-design obligations; these are specified assessment obligations, not executed numerical or gradient evidence ([engineering verification](../../../foundations/verification.md)).

# Experiential bank admission

**Specification ID:** `mechanisms.memory.experience-bank.bank-admission`  
**Depth:** D2 logical and scientific definition.

MC-07's admission operation decides whether an actual corrected position and actual category enter a [paired experiential bank](paired-bank.md). Admission suppresses repeated position–sensory conjunctions rather than storing every visit.

## Scientific formulation

In a fully specified member of this family, define

$$
\operatorname{Duplicate}(e,x;\mathcal B)=\exists(e_i,x_i)\in\mathcal B:\ \operatorname{sim}(e,e_i)\ge\tau_e\ \land\ x=x_i,
$$

and append the actual corrected pair only when this predicate is false. The EHP operational member uses the stabilized cosine similarity

$$
\operatorname{sim}(e,e_i)=\frac{e\cdot e_i}{\max(\lVert e\rVert\lVert e_i\rVert,\epsilon_{\mathrm{cos}})},
$$

with categorical identity equality on the sensory side.

Dot-product similarity is the paper's basis; normalization, thresholds, tie treatment and whether existing entries are replaced determine the precise member and are not determined by a generic attention API. The selected member preserves existing entries and performs no replacement. Original-publication exact thresholds and bootstrap behavior were not recoverable from the accessible paper, which promises code; no author TEM-t implementation was located. This is an explicit reference-reproduction limitation, not permission to label a third-party implementation authoritative.

## Information inputs and outputs

Inputs are the actual corrected positional representation, the actual category, the existing bank and the effective threshold and stabilization settings. The output is the existing bank when the predicate holds, or the bank with one appended paired entry otherwise. The mechanism consumes actual experience; predicted observations and query-derived states are not admissible inputs.

## Admission predicate

The predicate requires both conditions: positional similarity at or above the threshold and categorical identity. Threshold equality satisfies the similarity condition. Zero positional vectors have similarity zero. Different categories at similar positions and the same category at distinguishable positions are not automatically duplicates. The threshold and stabilization values are required effective settings with no implicit defaults; neither 0.9 nor 0.99 is a framework-wide default or a claim of publication reproduction.

The threshold is scientifically meaningful: lowering it increases duplicate suppression and can reduce memory growth while increasing positional aliasing; raising it can increase memory growth and positional discrimination. The angular interpretation applies only to nonzero vectors when denominator stabilization is inactive. Investigations select and record the threshold and assess sensitivity where relevant.

## Duplicate handling

A duplicate visit preserves the existing entry rather than replacing it. Entry identity and order are retained on both paired sides. Because the admission decision is discrete, it is a fixed gate for the backward pass: gradients pass through the read of admitted values but not through the accept/reject decision, unless an explicit modification supplies another estimator.

Query-time admission is unsupported under the Prospect permission regime: a prospective rollout may read the bank but may not admit predicted observations ([Prospect controlled knowledge use](../../../models/rcmm/retained-state.md#prospect-controlled-knowledge-use)).

## Bank update and retention

The only supported update is appending an admitted actual pair. No capacity, eviction or decay policy is supported by this member. New independent environments clear the bank. Truncation preserves the bank while detaching declared gradient history. The bank remains forward state when gradients flow through reads.

## State and differentiation

Admission reads and may extend retained knowledge. The decision is not differentiable; admitted values retain their declared differentiable history. The mechanism owns neither the model's acquisition phase boundary nor its parameter freeze, which are model and task responsibilities.

## Configuration contract

| Parameter or setting                         | Admissible domain                    | Presence and default                        |
| -------------------------------------------- | ------------------------------------ | ------------------------------------------- |
| Positional dimension $d_e$                   | Positive integer                     | Required or composition-derived; no default |
| Sensory vocabulary                           | Identified finite categorical domain | Required; no default                        |
| Positional similarity threshold $\tau_e$     | Finite real in $(0,1]$               | Required; no default                        |
| Cosine denominator $\epsilon_{\mathrm{cos}}$ | Positive finite real                 | Required; no default                        |

Missing thresholds, nonfinite thresholds, thresholds outside $(0,1]$, missing, nonpositive or nonfinite applicable epsilons, invalid dimensions or vocabulary, incompatible categorical identities, and unsupported capacity, eviction or decay policies are rejected before dependent execution. Invalid settings are never silently clamped, substituted by defaults or applied by modifying retained memory. The admission stabilization $\epsilon_{\mathrm{cos}}$ and the retrieval normalization $\epsilon_{\mathrm{norm}}$ are independently identifiable quantities, not a generic shared epsilon.

## Verification

Review cases: missing or invalid settings; threshold equality and zero vectors; constant vectors including $d_e=1$; empty, sole-entry and multiple-entry banks; duplicate preservation versus distinct categorical identities; independent-environment reset versus truncation; threshold changes without retrospective readmission; and gradients through reads versus a fixed admission gate. These are specified assessment obligations, not executed numerical or gradient conformance evidence ([engineering verification](../../../foundations/verification.md)).

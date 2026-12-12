# Learning

**Specification ID:** `models.tem-t.learning`  
**Depth:** D2 logical and scientific definition.

TEM-t learning combines predictive parameter learning over two sensory paths with experiential acquisition. The objective form and the selected operational member belong to [TEM-t scientific formulation](formulation.md); optimizer, batching and budget execution belong to the [learning procedure](../../learning/procedure.md); coefficient domains are in [TEM-t configuration](configuration.md).

## Predictive learning

Two categorical losses are distinguished. The path-integration loss scores the next-observation prediction made from the predicted position using the existing bank, before the actual observation is exposed. The corrected loss scores the reconstruction made after the observation has corrected the position against the same bank-plus-new-entry history. They share a decoder but not evidence: the corrected path necessarily uses $O_{t+1}$, and the corrected reconstruction must not be relabeled as a withheld-target prediction.

The positional terms regularize the corrected position against the path-integrated position and the corrected position's magnitude. Coefficients $\lambda_e,\lambda_s,\lambda_W$ are explicitly supplied finite nonnegative dimensionless settings, with zero disabling the respective term and no implicit numerical default. Within one sequence or window the categorical and positional losses sum over actual transition destinations; squared norms sum over their components.

## Model learning objectives

The published learning family is the sum over time of the two categorical cross-entropies, the positional consistency term, the positional state L2 term and a parameter L2 term, with declared coefficients. Its derivative includes the action recurrence, reads, correction and retained differentiable memory representations within the declared BPTT window.

The selected EHP objective aggregates over $b$ actual sequences of equal effective window length: the temporal and within-sequence losses are summed, the parameter regularizer applies once per batch objective, and the batch term divides by the actual $b$. The temporal sums are not divided by window length, because a shorter final window has fewer temporal contributions. Ordinary Adam's coupled weight decay is separately identifiable from this explicit objective regularizer; neither is silently substituted for the other.

Initial-observation applicability: $O_0$ initializes or assimilates the prior and empty bank, is not a transition destination, and contributes no scored prediction or invented initial consistency loss. Temporal terms apply after each actual transition. An initialization-only history has no movement learning example and cannot justify an optimizer commit under this profile; additional initialization objectives would require separately identified scientific definition.

## Experiential acquisition

Admission suppresses repeated position–sensory conjunctions rather than storing every visit. It is a scientific memory write, not an optimizer step: the bank can change without any parameter update, and an optimizer step does not by itself authorize a bank write. The model supplies the threshold and stabilization, the categorical identity comparison and the duplicate disposition (preserve an existing entry, append otherwise). The threshold is a scientifically meaningful hyperparameter: lowering it increases duplicate suppression and can reduce memory growth while increasing positional aliasing; raising it can increase memory growth and positional discrimination. Changing the threshold establishes a new acquisition condition and does not retroactively alter admitted entries.

Acquisition and evaluation are distinct permission regimes. During a read-only query the bank is retained and reads are permitted, while admission, decay and correction from predicted (not actual) observations are not. Truncating gradients does not clear experience.

## Credit assignment

Gradients flow through the action-conditioned recurrence, the shared key projection, the reads, the correction gate and the retained differentiable memory representations within the declared window. The discrete admission decision is a fixed gate for that backward pass unless an explicit modification supplies another estimator; no gradient is fabricated through the admission comparison.

The two categorical paths assign credit to distinct evidence: the path-integration path trains prediction from prior knowledge only, while the corrected path trains reconstruction from corrected state. Collapsing them into one loss changes the credit structure and is a formulation change, not a reduction choice. The parameter L2 term receives one signal per nonempty training batch.

## Parameter-update coordination

LP-02 is the selected procedure for TEM-t predictive learning: the selected operational objective, truncated BPTT and ordinary Adam, with associative acquisition treated as a distinct effect.

Required inputs are a positive truncation window in environmental steps, a positive batch size, the objective configuration, the Adam settings, an optional clipping policy and a finite budget. Constant rate is the fully specified initial rate path; any additional schedule requires its own supported definition and qualification, not an arbitrary schedule name. The procedure preserves the reduction: one backward pass and optimizer commit per actual window batch, including a shorter final window, with the loss scaling of the formulation.

For a positive-length history and configured maximum concurrent sequences $B$, windows of length $W_i=\min(W,N-iW)$ may occur, including a shorter final window; every authorized transition is processed exactly once per completed traversal, and only streams with equal effective length are batched together. The configured $B$ is a maximum; the actual $1\le b\le B$ is used in the batch mean. No padding or silent tail or sample dropping is selected. Each stateful stream has independent positional carry, bank and data cursor preserving environmental order; continuing episodes preserve compatible preceding state, and independent environments reset model-defined environmental state. Detachment preserves forward values and acquired knowledge but ends the preceding window's gradient history; no extra memory consolidation rule is invented for the unbounded paired bank ([learning coordination](../../learning/procedure.md)).

**Evidence boundary:** ordinary Adam is the selected initial EHP optimizer, not a recovered original implementation setting. The original publication's exact coefficient values, thresholds and bootstrap behavior were not recoverable, so the selected member's operational completions are disclosed as EHP decisions. Exact author-code correspondence and published-result reproduction are outside initial acceptance; numerical and gradient conformance remain detailed-design work ([TEM-t verification](verification.md)).

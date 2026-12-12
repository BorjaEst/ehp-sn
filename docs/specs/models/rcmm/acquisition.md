# Environmental acquisition

**Specification ID:** `models.rcmm.acquisition`  
**Depth:** D2 logical and scientific definition.

Acquisition grounds RCMM in one environment using actual experience under fixed parameters. It retains the compatible knowledge set that later reasoning reads.

## Structural and positional computation

Acquisition replays the actual sequence $O_0,A_0,O_1,\ldots,O_T$ through the selected TEM-t operational member's prediction, correction and admission computations. Position is inferred rather than supplied: no physical-position identifier is an input, and the learned positional prior initializes the environment. The selected member is the EHP-defined operational completion, with its empty-bank, normalization and admission conventions ([TEM-t formulation](../tem-t/formulation.md)).

## Sensory representation

Sensory categories are encoded and filtered by the selected TEM-t representation mechanisms. Endpoint category information is a permitted observation, not an externally supplied semantic-progress state. The endpoint sensory encoding $x_T$ is retained together with the corrected endpoint, because reasoning conditions on permitted endpoint evidence.

## Experiential memory acquisition

Admission follows the paired-bank predicate and duplicate handling of [MC-07](../../mechanisms/memory/experience-bank/bank-admission.md) under the interpretation of the selected member: actual corrected position and actual category are compared against the existing bank, duplicates preserve the existing entry, and a new conjunction appends. Admission occurs before the first movement prediction after the initial observation. Acquisition changes knowledge only from actual experience; predicted observations, simulated routes and query-derived states are never admitted.

The bank's meaning depends on the interpreting parameters that produced it ([memory compatibility](../../mechanisms/memory/foundations.md#memory-compatibility)); retaining the bank together with that context is part of acquisition.

## Positional correction

After the actual observation arrives, joint-cue landmark retrieval and the gated correction of [MC-09](../../mechanisms/memory/experience-bank/joint-cue-landmark-retrieval.md) correct the path-integrated position. Correction uses the actual category and the existing bank; it never reads the withheld target of a prior prediction. Retrieved predictions during acquisition are estimates, not actual observations, and only actual experience is admitted.

## Fixed-parameter acquisition

Learned parameters are frozen throughout the bounded acquisition of one environment. The model-defined effects permitted during acquisition are positional correction, admission, retention or replacement under the mechanism's declared semantics, and bank evolution; no optimizer, learning rate or gradient credit is configured for this phase. Completion is consumption of the identified complete ordered history; its length and structure are task- and experiment-owned, not a new learner length control. The endpoint freezes the compatible acquired context, and an interrupted acquisition cannot masquerade as a completed one. Reuse after a parameter change requires reacquisition, restoration of the compatible old context or an explicit compatibility guarantee ([retained state](retained-state.md#memoryparameter-compatibility)).

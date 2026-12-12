# Grid-mask routing

**Specification ID:** `execution.task-model.profiles.grid-mask`  
**Depth:** D2 logical and scientific definition.

The MazeHard–HRM profile binds cell-indexed categorical prediction to the task's path-mask interpretation. MazeHard owns validity, optimality and correctness; HRM owns the reasoning computation and stopping protocol ([binding foundations](../foundations.md)).

## Scientific definition

MazeHard supplies an identified problem instance and its authorized labels; HRM supplies hierarchical recurrent computation, the categorical head and the reference stopping protocol. The binding maps problem tokens and cell indices, preserves the spatial indexing frame, and interprets the submitted mask under the task's selected induced-path conditions without repair.

## Applicability and compatibility

The profile applies to the compatible HRM reference variant and the authorized MazeHard partitions. Input and output category correspondences are required and are derived or explicitly supplied. The shared blank puzzle identifier is preserved; the prefix is not a per-test-maze identity. A modified HRM architecture, decoder or mask interpretation is a separate investigation.

## Information projection

Projection supplies the permitted problem tokens, the declared category correspondence and the model's initialization. Targets, the evaluator's reference route, the hidden provenance of the dataset and any truth-conditioned stopping signal are withheld. The model receives no individual-maze identifier beyond the shared blank identity.

## Scientific correspondence

Spatial-index mapping preserves cell identity and neighbourhood structure in the model's sequence representation; start and goal positions map into that frame without exposing a privileged identity. Categorical correspondence preserves the output vocabulary and the label meaning. The mapping is part of the binding; it is not a model redefinition.

## Input adaptation

Grid representation maps the two-dimensional problem to the model's token sequence, preserving cell identity and the neighbourhood relations the model requires. Adaptation may reshape and encode; it may not insert, remove or reorder cells in a way that changes the represented problem, and padding is not a problem cell.

## Prediction correspondence

Each decoded cell is a cell-indexed categorical prediction for its problem position. Reference stopping, or the released maximum-budget evaluation, determines when the submitted prediction is final; the binding does not extend or shorten the model's stopping protocol, and a halt does not establish route validity.

## Output interpretation

Categorical decoding and reshaping may map a mask that satisfies the task's selected induced-path conditions to its unique represented route. Adding missing segments, removing incorrectly predicted branches or using a shortest-path solver to repair output changes the prediction and shall not be reported as representation adaptation. A branched or otherwise invalid mask is retained for invalid-mask assessment, not pruned; invalid-mask judgments remain distinct from ordered-route evaluability and validity. No decoder may silently choose a successful route through an ambiguous mask, and no configurable repair or forced-valid-path policy is supported.

## Lifecycle correspondence

- **Problem initialization.** Each new problem resets the high and low carries and counters to their persistent initialization and resets segment accounting; learned parameters and initialization buffers are not reset.
- **Computation-segment continuation.** Continuing segments retain the same problem, input and carries; the same problem is not substituted.
- **Final prediction submission.** Submission occurs under the model's stopping protocol; the task then interprets the mask independently. No privileged maze identifier, route repair or truth-conditioned halt is available.

## Configuration contract

The profile requires a compatible HRM reference variant, derived or supplied input and output category correspondences, and spatial indexing fixed by the selected representation. Reasoning budgets and halting coefficients belong to the model or learning procedure, not to the binding. No additional independent scientific binding hyperparameters are required.

## Verification

Verification shall check cell identity and neighbourhood preservation, the selected mask interpretation, rejection of repaired outputs, problem-specific carry and counter initialization, preservation of persistent buffers, and conformance to the declared stopping protocol. Training and evaluation projections are audited separately for leakage ([MazeHard review](../../../tasks/mazehard.md#dataset-audit-and-reproduction-boundary)).

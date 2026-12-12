# Solution

**Specification ID:** `contracts.task.solution`  
**Depth:** D2 logical and scientific definition.

A Solution is an answer linked to a problem and interpreted in a declared context. It records what was submitted, not whether it is correct: representation does not guarantee validity. Validity, progression, optimality and quality are owned by [routing](../../tasks/routing.md).

## Scientific definition

An answer is linked to a problem and its interpretation context. Predictions resolve vocabulary and prediction instant; routes resolve ordered positions and topology. A representation is a solution only when it can be unambiguously interpreted as the answer form the problem requires. The task judges completeness, validity and optimality ([complete-route solution](../../tasks/routing.md#complete-route-solution)).

## Logical information model

| Concept               | Meaning                                                                                                                              |
| --------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| Problem reference     | The identified problem against which the answer is interpreted.                                                                      |
| Answer interpretation | The declarations needed to read the answer: vocabulary, prediction instant, domain, topology, direction, costs and endpoint meaning. |

The candidate-answer space and correspondence across admissible interpretations are established rather than assumed ([common-optimum evidence](../../tasks/routing.md#common-optimum-evidence)).

## Categorical prediction

A categorical prediction identifies a category in the problem's declared vocabulary at the declared prediction instant. Prediction correctness first resolves the vocabulary and the prediction and target timing ([Arena](../../tasks/arena.md)). Probability-distribution outputs may carry predictive losses and additional metrics according to the model formulation and learning procedure; they do not by themselves establish a correct category.

## Spatial trajectory

The native ordered position sequence provides the shared spatial-route representation. Domain, topology, direction, edge costs and endpoint meaning remain explicit references.

| Concept                   | Meaning                                                                              |
| ------------------------- | ------------------------------------------------------------------------------------ |
| Ordered position sequence | An ordered sequence of identified domain positions proposed as the route.            |
| Movement correspondence   | The relation between consecutive positions and the declared movement interpretation. |

A movement sequence is an answer only when it can be unambiguously interpreted as the required route under the same correspondence. Tensor and token encodings are binding projections with preserved scientific correspondence, not independent route definitions. Marked-cell answers require task-owned path interpretation before shared route checks; ambiguous cells cannot be silently ordered into an accepted route ([MazeHard](../../tasks/mazehard.md)). A representation adaptation shall preserve the prediction rather than repair an invalid or ambiguous output.

## Scientific guarantees

Representation does not guarantee validity. An interpretable route submitted as complete but failing the declared goal is an invalid complete answer; a malformed, incomplete or uninterpretable output remains unevaluable as a complete route ([route evaluation domain](../../tasks/routing.md#route-quality-and-optimality)). A complete candidate available at budget exhaustion may be evaluated; interruption or exhaustion alone determines no route score.

## Representation and interchange

Ordered position sequences, movement actions and categorical labels are native representations; tensor and token encodings are projections that must preserve scientific correspondence. Concrete encodings and decoders remain detailed-design work.

## Conformance assessment

Inspection covers a missing problem reference, a category outside the declared vocabulary, an ambiguous movement mapping, an unordered marked-cell set and an invalid shortcut. Unevaluable, invalid, suboptimal and optimal outcomes remain distinguishable and are judged by the routing semantics, not by the solution representation alone.

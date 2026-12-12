# Learning

**Specification ID:** `models.rcmm.learning`  
**Depth:** D2 logical and scientific definition.

RCMM learning separates representation, acquisition, prospective reasoning and cognitive-control learning. Only the pre-controller baseline's reasoning learning is fully specified; the integrated reasoning and controller contracts remain open and gated.

## Learning phases and coordination

| Phase                          | Parameters                                  | Retained knowledge                     | Permitted effect                                         |
| ------------------------------ | ------------------------------------------- | -------------------------------------- | -------------------------------------------------------- |
| Prior representation training  | Declared trainable set                      | None required                          | Authorized updates under the declared objective          |
| Environmental acquisition      | Frozen                                      | Actual experience admits and corrects  | Bank and endpoint evolve; no optimizer                   |
| Prospective reasoning training | Authorized reasoning and decoder parameters | Preserved values; differentiable reads | Updates at declared commit boundaries; no admission      |
| Controller training            | Authorized controller parameters            | Preserved                              | Quality–effort credit; controller-only arm recommended   |
| Independent evaluation         | Frozen                                      | Restored compatible set                | Transient reasoning, candidate and controller state only |

Retain representation learning, frozen-parameter acquisition, declared reasoning learning and no-update independent evaluation as distinct responsibilities without imposing one exclusive training sequence. An optimizer step is committed only for the declared update set; attempts at forbidden effects invalidate the affected condition rather than broadening its permissions.

## Environmental acquisition coordination

Acquisition uses the identified complete ordered task history, a compatible model, binding and resources, and a declared acquisition initial state under frozen parameters. Completion is consumption of that history; no optimizer, rate or gradient credit is configured. Interruption before the endpoint cannot masquerade as completed acquisition. The bank and endpoint may evolve only from actual experience.

## Prospective reasoning learning

Reference-prefix movement-only likelihood is not a selected objective for complete revisable candidates. Supervised candidate learning, where selected, requires its own coherent complete-route and termination target and reduction contract; internal segment counts must not be equated with reference-route token counts. The integrated formulation must define reasoning and decoder credit separately from cognitive-control credit, including authorized parameter sets, sharing and freezes, gradient paths, reductions and update timing.

The historical baseline's supervised route likelihood and its completion objective remain baseline-only ([prefix/STOP baseline](prefix-stop.md#learning-objectives)). Its ordinary-Adam reasoning profile with structural and memory-interpreting parameters frozen is the initial control for a reasoning-specific investigation, not a universal prohibition on separately declared representation or retrieval learning. A frozen forward bank may remain a differentiable input: freezing stored values does not require disabling all through-read gradients.

## Computation-controller learning

Controller learning improves the quality–effort trade-off through declared BG parameters. It uses candidate [MC-14](../../mechanisms/control/reinforcement-control.md) and is gated by MCFG-04 resolution and computation-control qualification; the controller algorithm, critic, estimator, optimizer and update profile remain unselected. A controller-only arm with reasoning, decoder and memory interpretation frozen is preserved as a controlled condition, not as the exclusive learning regime. The same task-derived reward may contribute to reasoning and control, but credit assignment, authorized parameter sets and update timing must be declared separately.

## Reward and computation cost

A candidate Prospect training reward is the task's scientific $J$ on valid routes, including 1 for a valid optimal empty route, with explicitly proposed zero reward for invalid or unevaluable submissions. This extension must not create scientific $J$ for unevaluable outputs or erase coverage and admissibility failures. The proposed objective is

$$
\max_\phi\;\mathbb E_{\pi_\phi}\left[R_{\mathrm{task}}(\hat\tau_K)-cK\right],\qquad c\ge0,
$$

with finite explicitly declared $c\ge0$ and $K$ the number of executed internal reasoning segments, not route movements or control decisions. Zero and positive cost are explicit experimental conditions, not defaults. Reasoning effort and candidate length are independently accounted: more reasoning may find a shorter route, and a long optimal route may require little reasoning. No structural identity between $K$ and $N$ is permitted. Task reward, $cK$, quality, $K$, $N$ and measured computation are reported separately. The displayed objective does not define the reasoning learner's credit assignment or prohibit joint learning; the final reward mapping and MCFG-04 compatibility remain pending.

## Credit assignment

Credit for prospective reasoning concerns hypothetical construction decisions, not actual environmental execution. Supervised reasoning credit follows the declared complete-route objective; controller credit follows the declared quality–effort objective; shared tensors take the stricter permission. Truncation of a supervised reference likelihood is distinct from the inference budget and must not silently truncate reference supervision. No oracle prefix selection, prediction repair or test feedback may contribute to credit.

## Parameter groups and sharing

The model supplies an exhaustive parameter-group membership and sharing declaration. Structural encoders and dynamics, learned priors and every parameter interpreting retained bank or endpoint information are frozen in the historical baseline; compatible recurrence, readouts and explicitly selected auxiliary heads are trainable only outside that preserved set. An empty effective trainable set or a missing sharing declaration prevents parameter learning. For the integrated formulation the groups remain open but must be declared before execution, with shared-parameter dependencies accounted.

## Authorized parameter updates

Updates commit only after the declared rollout and backward operation, for the declared update set. Any update that changes memory-interpreting parameters triggers the compatibility rule ([retained state](retained-state.md#memoryparameter-compatibility)). No optimizer is active during acquisition or independent evaluation, and no residual gradient, momentum or cached state may introduce unauthorized carryover between conditions.

## Independent evaluation protocol

Independent evaluation restores compatible immutable knowledge, freezes all parameters and permits only transient reasoning, candidate and controller state. The baseline explicitly selects greedy action selection; categorical sampling is supported for declared stochastic investigations with recorded randomness. Evaluation submits the current complete candidate on learned HALT or budget exit and records termination reason, $K$ and $N$ separately. No optimizer, target feedback, memory admission, decay, replacement or evaluator feedback occurs; assessment occurs only after submission. Curriculum selection and tuning use authorized learning and development conditions only, and independent evaluation is held out from training, tuning and selection.

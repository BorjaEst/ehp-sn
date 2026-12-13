"""TEM LP-01 predictive learning procedure (``models.tem.learning``).

LP-01 is the selected reference-compatible procedure for TEM predictive
learning: stateful predictive learning and associative acquisition with
nonoverlapping truncated backpropagation through time
(``models.tem.learning`` "Parameter-update coordination"). The model owns the
objective and its gradient pathways; this module owns window partitioning,
sequence execution, the optimizer convention, clipping, budget accounting and
the two progress counters. It redefines no scientific mechanism.

Realized rules and their clauses:

* Window partitioning uses :func:`ehp_sn.learning.execution.window_lengths` and
  :func:`ehp_sn.learning.execution.batch_groups`: a shorter final window is
  admissible and processed separately, streams are never padded or duplicated,
  and the configured batch size is a maximum whose actual cardinality drives
  aggregation (``learning.execution`` "Stateful sequence learning").
* Every arrival runs the model's two-phase step: ``predict``, then the actual
  next observation is exposed, then ``assimilate``; each step's
  :class:`~ehp_research.models.tem.objective.TemStepTerms` is accumulated
  (``models.tem.learning`` "Credit assignment"; ``models.tem.verification``
  "Temporal correspondence").
* One optimizer application per complete training window batch: the window
  objective from :meth:`ehp_research.models.tem.objective.TemObjective.window_loss`
  is reduced over the batch's actual streams, differentiated once and committed
  once. A window that is not dispatched commits nothing and says so
  (``models.tem.learning`` "Parameter-update coordination", commit mapping).
* ``source_window`` advances for every processed window, including
  non-training windows; ``optimizer_updates`` advances only on a commit. The
  rate schedule is indexed by ``source_window`` with the initial index
  ``initial_source_window`` (``models.tem.learning`` "Parameter-update
  coordination", schedule and counter correspondence).
* :func:`clip_per_variable_l2` retains the reference source behaviour of
  clipping each non-``None`` gradient to L2 norm 2 independently. It is *not* an
  EHP foundation default; per-variable clipping is not an EHP profile option
  (``learning.optimization.foundations`` "Gradient processing").
* The boundary detaches carry through
  :func:`ehp_sn.learning.execution.detach_carry`, so forward values and acquired
  knowledge persist while the preceding window's gradient history ends; the
  boundary is not an environment reset (``learning.execution`` "Truncated
  backpropagation through time"; ``models.tem.state-lifecycle`` "Gradient
  history").
* Hard budgets are consulted before dispatch through
  :class:`ehp_sn.learning.execution.BudgetLedger`; a known remaining allowance is
  never exceeded, committed, failed and attempted work are recorded separately
  and no counter resets on retry (``learning.execution`` "Training budgets").
  LP-01 has no dataset-traversal boundary, so a dataset-pass budget is rejected
  instead of leaving an ineffective, effectively unbounded bound.
* A commit must reach the declared required gradient paths; a disconnected
  required path is a contract violation and an explicit zero gradient is never
  invented (``learning.optimization.foundations`` "Gradient processing"). An
  optimizer update advances only when a parameter was actually updated.
* Associative acquisition and optimization are separate effects: a memory write
  occurs during assimilation with no optimizer step, and an optimizer step
  authorizes no memory write (``models.tem.learning`` "Associative learning";
  ``learning.execution`` "Information and phase coordination").
* Termination is reported through
  :func:`ehp_sn.learning.execution.resolve_termination` with every simultaneous
  cause: contract violation, numerical failure, interruption, a reached hard
  bound and met early stopping. The primary reason follows the specified
  precedence (``learning.execution`` "Training completion and stopping").

Counter correspondence is preserved within a live instance: both counters live
in :class:`TemLP01State`, advance across successive
:meth:`TemLP01.process_window` calls and never restart, and the rate schedule is
indexed by ``source_window``. Faithful continuation is not supported: lane
carry, data cursor, patience progress and randomness are not persisted, every
call starts each lane from its supplied initial observation, and
:meth:`TemLP01.load_state_dict` refuses a restoration rather than replaying or
skipping a committed window (``learning.execution`` "Continuation").

Numerical equivalence to a historical TensorFlow training run is not claimed;
only the documented law and execution conditions are realized
(``models.tem.learning`` "Adam fidelity qualification").
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from numbers import Integral, Real

import torch
from torch import Tensor

from ehp_research.models.tem import TemModel, TemObjective, TemState, TemStepTerms
from ehp_sn.learning.execution import (
    BudgetLedger,
    EarlyStopping,
    HardBudgets,
    TerminationReason,
    batch_groups,
    detach_carry,
    resolve_termination,
    window_lengths,
)
from ehp_sn.learning.optimization import AdamTF1Config, adam_tf1_update

__all__ = [
    "TemLP01",
    "TemLP01Config",
    "TemLP01Error",
    "TemLP01NumericalFailure",
    "TemLP01OptimizerState",
    "TemLP01State",
    "builtin_tem_lp01",
    "clip_per_variable_l2",
    "required_gradient_paths",
    "tem_lp01_rate",
]

# Reference schedule constants, fixed by the selected profile (not EHP defaults):
# rate(r) = max((9.4e-4 - 8e-5) * 0.5 ** (r / 4000) + 8e-5, 8e-5).
REFERENCE_MAXIMUM_RATE = 9.4e-4
REFERENCE_MINIMUM_RATE = 8e-5
REFERENCE_HALVING_WINDOWS = 4000


class TemLP01Error(ValueError):
    """Raised when an LP-01 execution contract is violated."""


class TemLP01NumericalFailure(TemLP01Error):
    """Raised when a computed LP-01 quantity is nonfinite.

    A numerical failure is recorded as failed, never as interruption
    (``learning.execution`` "Interruption and failure").
    """


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------


def _require_positive_int(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise TemLP01Error(f"{label} must be a positive integer")
    parsed = int(value)
    if parsed <= 0:
        raise TemLP01Error(f"{label} must be a positive integer")
    return parsed


def _require_nonnegative_int(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise TemLP01Error(f"{label} must be a nonnegative integer")
    parsed = int(value)
    if parsed < 0:
        raise TemLP01Error(f"{label} must be a nonnegative integer")
    return parsed


def _require_positive_real(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise TemLP01Error(f"{label} must be a real number")
    parsed = float(value)
    if not math.isfinite(parsed) or parsed <= 0.0:
        raise TemLP01Error(f"{label} must be positive and finite")
    return parsed


# ---------------------------------------------------------------------------
# Rate schedule
# ---------------------------------------------------------------------------


def tem_lp01_rate(source_window: int) -> float:
    """Return the reference rate at nonnegative source-window index ``r``.

    ``rate(r) = max((9.4e-4 - 8e-5) * 0.5 ** (r / 4000) + 8e-5, 8e-5)`` with the
    initial source index 0 (``models.tem.learning`` "Parameter-update
    coordination", schedule row). The index is the source-window counter, not
    the committed-update counter.
    """
    index = _require_nonnegative_int(source_window, "source window index")
    span = REFERENCE_MAXIMUM_RATE - REFERENCE_MINIMUM_RATE
    decayed = span * 0.5 ** (index / REFERENCE_HALVING_WINDOWS) + REFERENCE_MINIMUM_RATE
    return max(decayed, REFERENCE_MINIMUM_RATE)


# ---------------------------------------------------------------------------
# Required gradient paths
# ---------------------------------------------------------------------------

_GENERATIVE_UNCERTAINTY_PREFIX = "generative_uncertainty_networks."
_PRIOR_PREFIX = "prior_"


def required_gradient_paths(model: TemModel) -> tuple[str, ...]:
    """Return the parameter names a committed LP-01 update must reach.

    The deterministic reference objective reaches every predictive-path
    parameter on each committed window. Three declared exemptions carry no
    signal on every commit: the generative-uncertainty networks are computed but
    unused for prediction in the ordinary deterministic path, and the prior
    parameters enter only through the initial state, whose gradient history the
    window boundary detaches (``models.tem.learning`` "Credit assignment";
    ``learning.execution`` "Truncated backpropagation through time"). A
    required path that receives no gradient is a contract violation, never an
    invented zero (``learning.optimization.foundations`` "Gradient
    processing").
    """
    return tuple(
        name
        for name, _ in model.named_parameters()
        if not name.startswith(_GENERATIVE_UNCERTAINTY_PREFIX)
        and not name.startswith(_PRIOR_PREFIX)
    )


# ---------------------------------------------------------------------------
# Gradient processing
# ---------------------------------------------------------------------------


def clip_per_variable_l2(gradients: Mapping[str, Tensor], threshold: float) -> dict[str, Tensor]:
    """Clip each gradient by its own L2 norm; retained reference source behaviour.

    Each supplied tensor with norm above ``threshold`` is scaled to that norm;
    tensors at or below it are returned unchanged. This differs from the EHP
    global-norm policy and is emphatically not an EHP profile option; it is
    retained only because the TF1 reference profile declares per-variable
    clipping at 2 (``learning.optimization.foundations`` "Gradient processing";
    ``models.tem.learning`` "Parameter-update coordination", clipping row).

    A nonfinite gradient is a numerical failure and is rejected before any
    update rather than clipped (``learning.optimization.foundations``).
    """
    limit = _require_positive_real(threshold, "clipping threshold")
    if not isinstance(gradients, Mapping):
        raise TemLP01Error("gradients must be a mapping")

    clipped: dict[str, Tensor] = {}
    for name, gradient in gradients.items():
        if not isinstance(name, str):
            raise TemLP01Error("gradient names must be strings")
        if not isinstance(gradient, Tensor):
            raise TemLP01Error(f"gradient {name!r} must be a torch.Tensor")
        if not bool(torch.isfinite(gradient).all()):
            raise TemLP01Error(f"gradient {name!r} is not finite")
        squared = float(torch.sum(gradient.detach().to(torch.float64) ** 2).item())
        norm = math.sqrt(squared)
        clipped[name] = gradient.clone() if norm <= limit else gradient * (limit / norm)
    return clipped


# ---------------------------------------------------------------------------
# Configuration and state
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class TemLP01Config:
    """LP-01 execution settings (``models.tem.learning`` "Parameter-update coordination").

    ``window`` is the fixed full truncation window, ``batch_size`` the positive
    maximum number of stateful streams per optimizer application, ``clip_norm``
    the per-variable L2 threshold, and ``initial_source_window`` the origin of
    the source-window counter. The rate schedule constants are fixed by the
    reference profile and are not settings.
    """

    window: int = 25
    batch_size: int = 16
    clip_norm: float = 2.0
    initial_source_window: int = 0

    def __post_init__(self) -> None:
        object.__setattr__(self, "window", _require_positive_int(self.window, "window"))
        object.__setattr__(self, "batch_size", _require_positive_int(self.batch_size, "batch size"))
        object.__setattr__(self, "clip_norm", _require_positive_real(self.clip_norm, "clip norm"))
        object.__setattr__(
            self,
            "initial_source_window",
            _require_nonnegative_int(self.initial_source_window, "initial source window"),
        )


@dataclass
class TemLP01OptimizerState:
    """AdamTF1 moment and update state over the model parameters.

    ``updates`` is the optimizer's internal update counter ``u``; it advances
    only on a committed application (``learning.optimization.adam`` "Optimizer
    state").
    """

    updates: int = 0
    first: dict[str, Tensor] = field(default_factory=dict)
    second: dict[str, Tensor] = field(default_factory=dict)


@dataclass
class TemLP01State:
    """Procedure progress: counters, moments and the recorded termination.

    ``termination`` and ``termination_causes`` record the resolved primary
    reason and every simultaneous cause of the last termination; both remain
    unset while the run continues (``learning.execution`` "Training completion
    and stopping").
    """

    source_window: int
    optimizer_updates: int
    optimizer: TemLP01OptimizerState
    termination: TerminationReason | None = None
    termination_causes: dict[str, bool] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Procedure
# ---------------------------------------------------------------------------


def _validate_histories(
    histories: object,
) -> tuple[tuple[tuple[int, int], ...], ...]:
    """Validate and normalise per-stream arrival histories.

    A stream is a nonempty sequence of ``(observation, action)`` arrival pairs:
    the first pair supplies the initial observation ``O_0`` and the movement
    ``A_0``, and every following pair is one transition destination. A history
    therefore needs a first observation and at least one transition; a
    zero-transition stream is rejected instead of being padded
    (``learning.execution`` "Stateful sequence learning").
    """
    if not isinstance(histories, Sequence) or isinstance(histories, (str, bytes)):
        raise TemLP01Error("histories must be a sequence of stateful environment streams")
    lanes: list[tuple[tuple[int, int], ...]] = []
    for lane, history in enumerate(histories):
        if not isinstance(history, Sequence) or isinstance(history, (str, bytes)):
            raise TemLP01Error(f"lane {lane} history must be a sequence of arrival pairs")
        pairs: list[tuple[int, int]] = []
        for position, pair in enumerate(history):
            if not isinstance(pair, Sequence) or isinstance(pair, (str, bytes)) or len(pair) != 2:
                raise TemLP01Error(
                    f"lane {lane} position {position} must be an (observation, action) pair"
                )
            observation, action = pair
            pairs.append(
                (
                    _require_nonnegative_int(observation, "observation category"),
                    _require_nonnegative_int(action, "action index"),
                )
            )
        if len(pairs) < 2:
            raise TemLP01Error(
                f"lane {lane} has no transition: a history needs an initial observation "
                "and at least one transition (learning.execution 'Stateful sequence learning')"
            )
        lanes.append(tuple(pairs))
    if not lanes:
        raise TemLP01Error("at least one stateful environment stream is required")
    return tuple(lanes)


class TemLP01:
    """Stateful TEM predictive learning with truncated BPTT and TF1 Adam.

    One instance owns the per-run progress counters and the optimizer moments;
    the model owns the objective and its gradient pathways. Model-internal
    associative writes, gradient-based parameter updates and the recurrent
    evolution remain separate effects even when one step coordinates them
    (``learning.execution`` "Information and phase coordination").

    ``required_gradients`` declares the parameter names a commit must reach and
    defaults to :func:`required_gradient_paths`; an explicitly empty declaration
    states that no path is required, in which case a gradient-free window
    commits nothing. Faithful continuation is not supported beyond the live
    instance: its counters and moments persist across calls, but no lane carry,
    cursor or randomness is serialized (:meth:`load_state_dict`).
    """

    def __init__(
        self,
        model: TemModel,
        config: TemLP01Config,
        objective: TemObjective,
        budgets: HardBudgets,
        *,
        required_gradients: Sequence[str] | None = None,
        early_stopping: EarlyStopping | None = None,
    ) -> None:
        if not isinstance(model, TemModel):
            raise TemLP01Error("model must be a TemModel (models.tem.architecture)")
        if not isinstance(config, TemLP01Config):
            raise TemLP01Error("config must be a TemLP01Config")
        if not isinstance(objective, TemObjective):
            raise TemLP01Error("objective must be a TemObjective (models.tem.learning)")
        if not isinstance(budgets, HardBudgets):
            raise TemLP01Error("budgets must be a HardBudgets instance")
        if early_stopping is not None and not isinstance(early_stopping, EarlyStopping):
            raise TemLP01Error("early_stopping must be an EarlyStopping instance")
        if budgets.max_dataset_passes is not None:
            raise TemLP01Error(
                "LP-01 does not implement a dataset-traversal boundary, so a dataset-pass "
                "budget could never fire and would leave the run unbounded; a pass budget "
                "requires an explicit traversal boundary. Declare max_optimizer_updates or "
                "max_processed_examples instead (learning.execution 'Training budgets')"
            )
        if objective.config != model.config:
            raise TemLP01Error(
                "the objective must be built from the model configuration; mixed presets are "
                "rejected (models.tem.learning 'Parameter-update coordination')"
            )
        if config.window != model.config.consolidation_window:
            raise TemLP01Error(
                "the fixed LP-01 window must equal the model's consolidation window; the window "
                "objective is divided by that consolidation window "
                "(models.tem.learning 'Parameter-update coordination', reduction row)"
            )
        self._model = model
        self._config = config
        self._objective = objective
        self._ledger = BudgetLedger(budgets)
        self._parameters = dict(model.named_parameters())
        self._required_gradients = self._resolve_required_gradients(model, required_gradients)
        self._early_stopping = early_stopping
        self._refused_dispatch: str | None = None
        self._state = TemLP01State(
            source_window=config.initial_source_window,
            optimizer_updates=0,
            optimizer=TemLP01OptimizerState(),
        )

    def _resolve_required_gradients(
        self, model: TemModel, declared: Sequence[str] | None
    ) -> tuple[str, ...]:
        """Validate the declared required gradient paths of a commit."""
        if declared is None:
            return required_gradient_paths(model)
        if isinstance(declared, (str, bytes)) or not isinstance(declared, Sequence):
            raise TemLP01Error("required_gradients must be a sequence of parameter names")
        names = tuple(declared)
        for name in names:
            if not isinstance(name, str):
                raise TemLP01Error("required gradient paths must be parameter names")
            if name not in self._parameters:
                raise TemLP01Error(
                    f"declared required gradient path {name!r} does not name a model parameter"
                )
        return names

    @property
    def state(self) -> TemLP01State:
        """Current progress; both counters are preserved on continuation."""
        return self._state

    @property
    def required_gradients(self) -> tuple[str, ...]:
        """Parameter names a committed update must receive a gradient for."""
        return self._required_gradients

    @property
    def ledger(self) -> BudgetLedger:
        """Hard-budget ledger of this run."""
        return self._ledger

    def process_window(
        self,
        histories: Sequence[Sequence[tuple[int, int]]],
        *,
        training: bool,
        interrupted: bool = False,
        assessment: float | None = None,
    ) -> dict[str, object]:
        """Partition, execute and (when training) commit the supplied streams.

        Each lane history is the complete stream for this call; it is
        partitioned into the fixed full windows of :class:`TemLP01Config`, with
        an admissible shorter final window. Windows are processed stage by
        stage; within a stage, lanes are grouped by equal effective window
        length. A training group performs exactly one optimizer application; a
        group that is not dispatched commits nothing and records why.

        ``training=False`` runs the same sequence under ``torch.no_grad()``,
        advancing only ``source_window``: the streams still assimilate and write
        associative memory, but no gradient path is taken and no optimizer step
        is authorized (``models.tem.learning`` "Associative learning").

        ``interrupted`` records an external interruption and ``assessment`` an
        authorized development value observed at the current committed-update
        count for declared early stopping. The returned ``termination`` is the
        primary cause resolved from every simultaneous cause, or ``None`` while
        the run continues (``learning.execution`` "Training completion and
        stopping").
        """
        if not isinstance(training, bool):
            raise TemLP01Error("training must be a boolean")
        if not isinstance(interrupted, bool):
            raise TemLP01Error("interrupted must be a boolean")
        lanes = _validate_histories(histories)
        window = self._config.window
        lengths = [window_lengths(len(history) - 1, window) for history in lanes]
        stages = max(len(item) for item in lengths)

        lane_states: list[TemState] = []
        for history in lanes:
            lane_state, _ = self._model.initialise(history[0][0])
            lane_state.source_window_index = self._state.source_window
            lane_states.append(lane_state)

        batches: list[dict[str, object]] = []
        commits = 0
        stopped = False
        processed = 0
        for stage in range(stages):
            if stopped:
                break
            active = [lane for lane, item in enumerate(lengths) if stage < len(item)]
            stage_lengths = [lengths[lane][stage] for lane in active]
            dispatched = False
            for group in batch_groups(stage_lengths, self._config.batch_size):
                members = [active[position] for position in group]
                record, refused = self._process_batch(
                    lanes, lane_states, lengths, stage, members, training
                )
                batches.append(record)
                if refused:
                    stopped = True
                    break
                dispatched = True
                commits += 1 if record["committed"] else 0
            if dispatched:
                processed += 1
                self._state.source_window += 1

        early_stopping_met = self._observe_assessment(assessment)
        termination = self._termination(
            interrupted=interrupted, early_stopping_met=early_stopping_met
        )

        return {
            "training": training,
            "windows": tuple(lengths),
            "source_windows_processed": processed,
            "source_window": self._state.source_window,
            "optimizer_updates": self._state.optimizer_updates,
            "commits": commits,
            "batches": tuple(batches),
            "stopped": stopped,
            "limiting_condition": (self._ledger.limiting_condition() or self._refused_dispatch),
            "termination": termination,
            "termination_causes": dict(self._state.termination_causes),
        }

    # execution internals

    def _observe_assessment(self, assessment: float | None) -> bool:
        """Record a declared development assessment and report met patience."""
        if assessment is None:
            return False
        if self._early_stopping is None:
            raise TemLP01Error(
                "an assessment requires declared early stopping; the development partition, "
                "metric and conditions are experiment-owned "
                "(learning.execution 'Training completion and stopping')"
            )
        if self._state.optimizer_updates < 1:
            raise TemLP01Error(
                "an assessment requires at least one committed optimizer update "
                "(learning.execution 'Training completion and stopping')"
            )
        return self._early_stopping.observe(update=self._state.optimizer_updates, value=assessment)

    def _termination(
        self,
        *,
        contract_violation: bool = False,
        numerical_failure: bool = False,
        interrupted: bool = False,
        early_stopping_met: bool = False,
    ) -> TerminationReason | None:
        """Record every simultaneous termination cause and resolve the primary one."""
        causes = {
            "contract_violation": contract_violation,
            "numerical_failure": numerical_failure,
            "interrupted": interrupted,
            "hard_bound_reached": (
                self._ledger.limiting_condition() is not None or self._refused_dispatch is not None
            ),
            "early_stopping_met": early_stopping_met,
        }
        reason = resolve_termination(**causes) if any(causes.values()) else None
        self._state.termination = reason
        self._state.termination_causes = causes
        return reason

    def load_state_dict(self, state: Mapping[str, object]) -> None:
        """Refuse an unsupported faithful continuation.

        LP-01 rebuilds each lane from its supplied history on every call and
        persists no lane carry, data cursor, patience progress or randomness, so
        restoring a serialized procedure could replay or skip a committed
        transition. Only a live instance preserves its counters across
        successive calls (``learning.execution`` "Continuation": an
        incompatible restoration is refused).
        """
        del state  # the unsupported continuation payload is not inspected
        raise TemLP01Error(
            "LP-01 does not support faithful continuation: lane carry, data cursor, patience "
            "progress and randomness are not persisted, so a restored procedure could replay or "
            "skip committed transitions. Continue the same live instance across calls or start "
            "a new procedure under a declared new condition "
            "(learning.execution 'Continuation')"
        )

    def _process_batch(
        self,
        lanes: Sequence[tuple[tuple[int, int], ...]],
        lane_states: Sequence[TemState],
        lengths: Sequence[tuple[int, ...]],
        stage: int,
        members: Sequence[int],
        training: bool,
    ) -> tuple[dict[str, object], bool]:
        window = lengths[members[0]][stage]
        transitions = window * len(members)
        record: dict[str, object] = {
            "stage": stage,
            "window": window,
            "lanes": len(members),
            "transitions": transitions,
            "committed": False,
            "reason": None,
            "rate": None,
            "loss": None,
        }

        if training and not self._ledger.permits(updates=1, examples=transitions):
            condition = self._ledger.blocking_dimension(updates=1, examples=transitions)
            self._refused_dispatch = condition
            record["reason"] = f"inadmissible next operation: {condition}"
            return record, True

        if training:
            self._ledger.record_attempt(examples=transitions)
        try:
            steps = self._run_steps(lanes, lane_states, stage, members, window, training)
            if training:
                rate = tem_lp01_rate(self._state.source_window)
                loss, updated = self._commit(steps, rate=rate)
                record["rate"] = rate
                record["loss"] = float(loss)
                record["committed"] = updated
                if not updated:
                    record["reason"] = "no parameter received a gradient: no optimizer update"
            else:
                with torch.no_grad():
                    loss = torch.stack(
                        [
                            self._objective.window_loss(lane_steps, self._model)
                            for lane_steps in steps
                        ]
                    ).mean()
                record["loss"] = float(loss)
                record["reason"] = "non-training window: no optimizer application"
        except TemLP01NumericalFailure:
            if training:
                self._ledger.record_failure(examples=transitions)
            self._termination(numerical_failure=True)
            raise
        except Exception:
            if training:
                self._ledger.record_failure(examples=transitions)
            self._termination(contract_violation=True)
            raise
        finally:
            self._model.zero_grad(set_to_none=True)

        for lane in members:
            self._truncate(lane_states[lane])
        if record["committed"]:
            self._ledger.record_commit(examples=transitions, updates=1)
        return record, False

    def _run_steps(
        self,
        lanes: Sequence[tuple[tuple[int, int], ...]],
        lane_states: Sequence[TemState],
        stage: int,
        members: Sequence[int],
        window: int,
        training: bool,
    ) -> list[list[TemStepTerms]]:
        """Run every arrival of the group: predict, expose, assimilate."""
        offset = stage * self._config.window
        streams: list[list[TemStepTerms]] = []
        context = torch.enable_grad() if training else torch.no_grad()
        with context:
            for lane in members:
                history = lanes[lane]
                lane_state = lane_states[lane]
                steps: list[TemStepTerms] = []
                for position in range(offset, offset + window):
                    _, assimilation = self._model.step(
                        history[position + 1][0], history[position][1], lane_state
                    )
                    if assimilation.terms is None:  # pragma: no cover - step always scores
                        raise TemLP01Error("a scored TEM step must supply objective terms")
                    steps.append(assimilation.terms)
                streams.append(steps)
        return streams

    def _commit(
        self, steps: Sequence[Sequence[TemStepTerms]], *, rate: float
    ) -> tuple[Tensor, bool]:
        """Differentiate once and apply at most one optimizer application.

        Returns the window loss and whether a parameter was actually updated. A
        required gradient path that is disconnected is a contract violation; no
        zero gradient is invented to fill it
        (``learning.optimization.foundations`` "Gradient processing").
        """
        self._model.zero_grad(set_to_none=True)
        losses = [self._objective.window_loss(lane_steps, self._model) for lane_steps in steps]
        loss = torch.stack(losses).mean()
        loss.backward()

        disconnected = [
            name for name in self._required_gradients if self._parameters[name].grad is None
        ]
        if disconnected:
            raise TemLP01Error(
                f"required gradient path is disconnected for {sorted(disconnected)}; a required "
                "gradient path must be present rather than silently skipped or replaced by an "
                "invented zero gradient "
                "(learning.optimization.foundations 'Gradient processing')"
            )

        gradients = {
            name: parameter.grad
            for name, parameter in self._parameters.items()
            if parameter.grad is not None
        }
        if not gradients:
            return loss.detach(), False
        clipped = clip_per_variable_l2(gradients, self._config.clip_norm)
        return loss.detach(), self._apply(clipped, rate=rate)

    def _apply(self, gradients: Mapping[str, Tensor], *, rate: float) -> bool:
        """Apply the TF1 Adam law to every clipped, non-``None`` gradient once.

        Returns whether a parameter was updated; the optimizer counter advances
        only on an actual update (``learning.optimization.adam`` "Optimizer
        state").
        """
        if not gradients:
            return False
        optimizer = self._state.optimizer
        update_index = optimizer.updates + 1
        config = AdamTF1Config(rate=rate)
        new_values: dict[str, Tensor] = {}
        new_first = dict(optimizer.first)
        new_second = dict(optimizer.second)
        with torch.no_grad():
            for name, parameter in self._parameters.items():
                gradient = gradients.get(name)
                if gradient is None:
                    continue
                first = optimizer.first.get(name)
                second = optimizer.second.get(name)
                first = torch.zeros_like(parameter) if first is None else first
                second = torch.zeros_like(parameter) if second is None else second
                value, moment1, moment2 = adam_tf1_update(
                    parameter.detach(),
                    gradient.detach(),
                    first,
                    second,
                    config=config,
                    update_index=update_index,
                )
                if not bool(torch.isfinite(value).all()):
                    raise TemLP01NumericalFailure(
                        f"nonfinite parameter computed for {name!r}; a numerical failure is "
                        "recorded, not committed (learning.execution 'Interruption and failure')"
                    )
                new_values[name] = value
                new_first[name] = moment1
                new_second[name] = moment2
            for name, value in new_values.items():
                self._parameters[name].data.copy_(value)
        optimizer.first = new_first
        optimizer.second = new_second
        optimizer.updates = update_index
        self._state.optimizer_updates = update_index
        return True

    @staticmethod
    def _truncate(lane_state: TemState) -> None:
        """End the window's gradient history while preserving forward values.

        ``detach_carry`` ends the preceding window's gradient history without
        touching the carried values, and the state's own truncation then applies
        the model-owned boundary consolidation (clipping placement) and advances
        the source-window index. Truncation is not an environment reset and
        consolidates no unbounded pending factor
        (``learning.execution`` "Truncated backpropagation through time";
        ``models.tem.learning`` "Memory consolidation").
        """
        carry: dict[str, Tensor] = {
            "generative_memory": lane_state.generative_memory,
            "filtered_history": lane_state.filtered_history,
        }
        if lane_state.inference_memory is not None:
            carry["inference_memory"] = lane_state.inference_memory
        for index, tensor in enumerate(lane_state.structural):
            carry[f"structural[{index}]"] = tensor
        for index, tensor in enumerate(lane_state.conjunctive):
            carry[f"conjunctive[{index}]"] = tensor

        detached = detach_carry(carry)
        lane_state.generative_memory = detached["generative_memory"]
        lane_state.filtered_history = detached["filtered_history"]
        if lane_state.inference_memory is not None:
            lane_state.inference_memory = detached["inference_memory"]
        lane_state.structural = tuple(
            detached[f"structural[{index}]"] for index in range(len(lane_state.structural))
        )
        lane_state.conjunctive = tuple(
            detached[f"conjunctive[{index}]"] for index in range(len(lane_state.conjunctive))
        )
        lane_state.truncate()


def builtin_tem_lp01(
    model: TemModel,
    config: TemLP01Config | None = None,
    budgets: HardBudgets | None = None,
) -> TemLP01:
    """Return an LP-01 procedure with the TF1 reference Adam convention.

    The objective is built from the model's own configuration, so no mixed
    preset is introduced, and an omitted procedure configuration resolves its
    fixed window to the model's declared consolidation window (25 in the
    reference profile). ``budgets`` is required: every parameter-learning run
    has at least one effective finite hard budget and an omitted budget is
    invalid rather than defaulted (``learning.execution`` "Training budgets").
    A dataset-pass budget is rejected because LP-01 has no traversal boundary
    to count, and the required gradient paths resolve to
    :func:`required_gradient_paths` of the supplied model.
    """
    if budgets is None:
        raise TemLP01Error(
            "LP-01 requires a finite hard budget; omission is invalid "
            "(learning.execution 'Training budgets')"
        )
    procedure_config = (
        TemLP01Config(window=model.config.consolidation_window) if config is None else config
    )
    return TemLP01(model, procedure_config, TemObjective(model.config), budgets)

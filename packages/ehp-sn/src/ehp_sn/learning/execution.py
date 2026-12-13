"""EHP learning-execution coordination.

This module realizes the coordination rules of ``docs/specs/learning/execution.md``
without redefining the science it coordinates: sequence-window coverage,
equal-window batching, hard-budget accounting, early-stopping assessments,
termination precedence and recurrent-carry detachment. It contains no model- or
task-specific logic and performs no training loop or scheduling itself.

Coordination rules realized here:

- Admissible windows ``W_i = min(W, N - iW)`` for ``i = 0 .. ceil(N/W) - 1``
  cover every authorized transition exactly once, including a shorter final
  window ("Stateful sequence learning").
- Only streams of equal effective window length batch together; an unmatched
  shorter group stands alone and is never padded or duplicated ("Stateful
  sequence learning").
- Hard budgets combine by logical OR over active dimensions, never exceed a
  known remaining allowance, and track attempted, completed and failed work
  separately without resetting on retry ("Training budgets").
- Early stopping requires interval-aligned, strictly increasing, finite
  assessments with every consecutive pair exactly one assessment interval
  apart; ties are not improvements and a skipped interval, a missing
  assessment or a nonfinite value fails execution
  ("Training completion and stopping").
- Termination records the primary precedence failed > interrupted >
  completed-within-budget > completed-by-early-stopping ("Training completion
  and stopping").
- Detachment preserves forward values while ending gradient history at the
  window boundary ("Recurrent differentiation",
  ``docs/specs/learning/credit/backpropagation.md``).
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from enum import StrEnum
from numbers import Integral, Real

from torch import Tensor

__all__ = [
    "BudgetLedger",
    "EarlyStopping",
    "EarlyStoppingConfig",
    "ExecutionError",
    "HardBudgets",
    "TerminationReason",
    "batch_groups",
    "detach_carry",
    "resolve_termination",
    "window_lengths",
]


class ExecutionError(ValueError):
    """Raised when a learning-execution contract is violated."""


def _require_positive_int(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise ExecutionError(f"{label} must be a positive integer")
    parsed = int(value)
    if parsed <= 0:
        raise ExecutionError(f"{label} must be a positive integer")
    return parsed


def _require_nonnegative_int(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, Integral):
        raise ExecutionError(f"{label} must be a nonnegative integer")
    parsed = int(value)
    if parsed < 0:
        raise ExecutionError(f"{label} must be a nonnegative integer")
    return parsed


def _require_finite_real(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, Real):
        raise ExecutionError(f"{label} must be a real number")
    parsed = float(value)
    if not math.isfinite(parsed):
        raise ExecutionError(f"{label} must be finite")
    return parsed


# ---------------------------------------------------------------------------
# Termination
# ---------------------------------------------------------------------------


class TerminationReason(StrEnum):
    """Primary termination cause of a learning run."""

    FAILED = "failed"
    INTERRUPTED = "interrupted"
    COMPLETED_WITHIN_BUDGET = "completed-within-budget"
    COMPLETED_BY_EARLY_STOPPING = "completed-by-early-stopping"


def resolve_termination(
    *,
    contract_violation: bool,
    numerical_failure: bool,
    interrupted: bool,
    hard_bound_reached: bool,
    early_stopping_met: bool,
) -> TerminationReason:
    """Return the primary termination cause under the specified precedence.

    All simultaneous causes are recorded by the caller; this function selects
    only the primary one ("Training completion and stopping", ``execution.md``).
    """
    if contract_violation or numerical_failure:
        return TerminationReason.FAILED
    if interrupted:
        return TerminationReason.INTERRUPTED
    if hard_bound_reached:
        return TerminationReason.COMPLETED_WITHIN_BUDGET
    if early_stopping_met:
        return TerminationReason.COMPLETED_BY_EARLY_STOPPING
    raise ExecutionError("termination requires a declared cause")


# ---------------------------------------------------------------------------
# Sequence windows and batching
# ---------------------------------------------------------------------------


def window_lengths(history_length: int, window: int) -> tuple[int, ...]:
    """Return the admissible nonoverlapping window lengths of a history.

    ``W_i = min(W, N - iW)`` for ``i = 0 .. ceil(N/W) - 1``; the lengths sum to
    ``N``, so every authorized transition is covered exactly once ("Stateful
    sequence learning").
    """
    n = _require_positive_int(history_length, "history length")
    w = _require_positive_int(window, "window length")
    count = math.ceil(n / w)
    return tuple(min(w, n - index * w) for index in range(count))


def batch_groups(stream_lengths: Sequence[int], max_batch: int) -> tuple[tuple[int, ...], ...]:
    """Group stream indices by equal effective window length.

    Groups preserve the first-appearance order of each length and are at most
    ``max_batch`` wide. Streams are never padded or duplicated; an unmatched
    shorter group forms its own group ("Stateful sequence learning").
    """
    limit = _require_positive_int(max_batch, "maximum batch size")
    lengths = tuple(
        _require_positive_int(length, "stream window length") for length in stream_lengths
    )
    if not lengths:
        raise ExecutionError("at least one stateful stream is required")
    order: list[int] = []
    buckets: dict[int, list[int]] = {}
    for index, length in enumerate(lengths):
        if length not in buckets:
            buckets[length] = []
            order.append(length)
        buckets[length].append(index)
    groups: list[tuple[int, ...]] = []
    for length in order:
        indices = buckets[length]
        for start in range(0, len(indices), limit):
            groups.append(tuple(indices[start : start + limit]))
    return tuple(groups)


# ---------------------------------------------------------------------------
# Hard budgets
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class HardBudgets:
    """Active hard budgets of a parameter-learning run.

    Omitted dimensions impose no additional bound; at least one effective
    finite bound is validated by the ledger ("Training budgets", ``execution.md``).
    """

    max_optimizer_updates: int | None = None
    max_dataset_passes: int | None = None
    max_processed_examples: int | None = None

    def __post_init__(self) -> None:
        for name in ("max_optimizer_updates", "max_dataset_passes", "max_processed_examples"):
            value = getattr(self, name)
            if value is None:
                continue
            _require_positive_int(value, name)


_EMPTY_BUDGETS = HardBudgets()


class BudgetLedger:
    """Count attempted, completed and failed work against active hard budgets.

    Counters never reset on retry ("Training budgets", ``execution.md``).
    """

    def __init__(self, budgets: HardBudgets = _EMPTY_BUDGETS) -> None:
        if not isinstance(budgets, HardBudgets):
            raise ExecutionError("budgets must be a HardBudgets instance")
        if (
            budgets.max_optimizer_updates is None
            and budgets.max_dataset_passes is None
            and budgets.max_processed_examples is None
        ):
            raise ExecutionError(
                "every parameter-learning run has at least one effective finite hard budget"
            )
        self._budgets = budgets
        self._updates = 0
        self._examples = 0
        self._passes = 0
        self._attempted = 0
        self._completed = 0
        self._failed = 0

    @property
    def budgets(self) -> HardBudgets:
        return self._budgets

    @property
    def updates(self) -> int:
        """Committed optimizer updates."""
        return self._updates

    @property
    def examples(self) -> int:
        """Committed processed examples, counting repeated occurrences again."""
        return self._examples

    @property
    def passes(self) -> int:
        """Committed complete dataset traversals."""
        return self._passes

    @property
    def attempted(self) -> int:
        """Number of dispatched operations, completed or failed."""
        return self._attempted

    @property
    def completed(self) -> int:
        """Number of committed operations."""
        return self._completed

    @property
    def failed(self) -> int:
        """Number of failed operations."""
        return self._failed

    def _remaining_updates(self) -> int | None:
        limit = self._budgets.max_optimizer_updates
        return None if limit is None else max(0, limit - self._updates)

    def _remaining_passes(self) -> int | None:
        limit = self._budgets.max_dataset_passes
        return None if limit is None else max(0, limit - self._passes)

    def _remaining_examples(self) -> int | None:
        limit = self._budgets.max_processed_examples
        return None if limit is None else max(0, limit - self._examples)

    def remaining_examples(self) -> int | None:
        """Unused example allowance, or ``None`` when no example budget is active."""
        return self._remaining_examples()

    def permits(self, *, examples: int = 0, updates: int = 0, passes: int = 0) -> bool:
        """Return whether an operation of this size may be dispatched now.

        A reached bound stops execution regardless of the requested size, and
        no request may exceed a known remaining allowance; active dimensions
        combine by logical OR ("Training budgets", ``execution.md``).
        """
        requested_examples = _require_nonnegative_int(examples, "requested examples")
        requested_updates = _require_nonnegative_int(updates, "requested updates")
        requested_passes = _require_nonnegative_int(passes, "requested passes")
        for remaining, requested in (
            (self._remaining_updates(), requested_updates),
            (self._remaining_passes(), requested_passes),
            (self._remaining_examples(), requested_examples),
        ):
            if remaining is None:
                continue
            if remaining == 0 or requested > remaining:
                return False
        return True

    def record_attempt(self, examples: int = 0) -> None:
        """Record a dispatched operation that has not completed yet."""
        _require_nonnegative_int(examples, "attempted examples")
        self._attempted += 1

    def record_failure(self, examples: int = 0) -> None:
        """Record a failed operation; completed counters do not advance."""
        _require_nonnegative_int(examples, "failed examples")
        self._failed += 1

    def record_commit(self, *, examples: int = 0, updates: int = 1, passes: int = 0) -> None:
        """Record a committed operation and advance completed work exactly."""
        committed_examples = _require_nonnegative_int(examples, "committed examples")
        committed_updates = _require_nonnegative_int(updates, "committed updates")
        committed_passes = _require_nonnegative_int(passes, "committed passes")
        self._examples += committed_examples
        self._updates += committed_updates
        self._passes += committed_passes
        self._completed += 1

    def limiting_condition(self) -> str | None:
        """Name the first exhausted budget in declared order, else ``None``."""
        if self._remaining_updates() == 0:
            return "max_optimizer_updates"
        if self._remaining_passes() == 0:
            return "max_dataset_passes"
        if self._remaining_examples() == 0:
            return "max_processed_examples"
        return None

    def blocking_dimension(
        self, *, examples: int = 0, updates: int = 0, passes: int = 0
    ) -> str | None:
        """Name the first active budget that cannot admit the requested work.

        Unlike :meth:`limiting_condition`, this reports a budget that is not yet
        exhausted but is too small for the next operation, so a refused dispatch
        still records which bound made it inadmissible (``execution.md``
        "Training completion and stopping": "a hard bound or an inadmissible
        next operation").
        """
        requested = (
            ("max_optimizer_updates", self._remaining_updates(), updates),
            ("max_dataset_passes", self._remaining_passes(), passes),
            ("max_processed_examples", self._remaining_examples(), examples),
        )
        for name, remaining, amount in requested:
            if remaining is not None and remaining < amount:
                return name
        return None

    def finish_operation(self) -> dict[str, object]:
        """Return the budget record of the finished operation.

        The record lists every active budget and its value, attempted,
        completed and failed counts, the unused allowance of each active
        dimension and the limiting condition ("Training budgets").
        """
        record: dict[str, object] = {}
        for name, allowance, limit, unused in (
            (
                "max_optimizer_updates",
                "unused_updates",
                self._budgets.max_optimizer_updates,
                self._remaining_updates(),
            ),
            (
                "max_dataset_passes",
                "unused_passes",
                self._budgets.max_dataset_passes,
                self._remaining_passes(),
            ),
            (
                "max_processed_examples",
                "unused_examples",
                self._budgets.max_processed_examples,
                self._remaining_examples(),
            ),
        ):
            if limit is None:
                continue
            record[name] = limit
            record[allowance] = unused
        record["attempted"] = self._attempted
        record["completed"] = self._completed
        record["failed"] = self._failed
        record["limiting_condition"] = self.limiting_condition()
        return record


# ---------------------------------------------------------------------------
# Early stopping
# ---------------------------------------------------------------------------


@dataclass(frozen=True, slots=True)
class EarlyStoppingConfig:
    """Development-based early-stopping conditions ("Training completion and stopping")."""

    direction: str
    assessment_interval: int
    patience: int
    min_improvement: float = 0.0

    def __post_init__(self) -> None:
        if self.direction not in ("min", "max"):
            raise ExecutionError('early-stopping direction must be "min" or "max"')
        _require_positive_int(self.assessment_interval, "assessment interval")
        _require_positive_int(self.patience, "patience")
        improvement = _require_finite_real(self.min_improvement, "minimum improvement")
        if improvement < 0.0:
            raise ExecutionError("minimum improvement must be nonnegative")


class EarlyStopping:
    """Track development assessments without ever restoring weights.

    Assessments occur only at committed-update multiples of the declared
    interval and must be strictly increasing. Once an assessment exists, the
    next one must lie exactly one interval later: a skipped interval fails
    execution instead of being silently ignored. Ties are not improvements and
    undefined or nonfinite assessments fail execution rather than being
    skipped ("Training completion and stopping", ``execution.md``).
    """

    def __init__(self, config: EarlyStoppingConfig) -> None:
        if not isinstance(config, EarlyStoppingConfig):
            raise ExecutionError("config must be an EarlyStoppingConfig instance")
        self._config = config
        self._best: float | None = None
        self._last_update: int | None = None
        self._non_improving = 0

    @property
    def config(self) -> EarlyStoppingConfig:
        return self._config

    @property
    def best(self) -> float | None:
        """Best assessed value so far, or ``None`` before the first assessment."""
        return self._best

    def observe(self, *, update: int, value: float) -> bool:
        """Record a development assessment and report whether patience is met.

        Consecutive assessments must be exactly ``assessment_interval``
        committed updates apart; an unaligned, repeated, decreasing or skipped
        assessment raises :class:`ExecutionError` and records nothing.
        """
        aligned_update = _require_positive_int(update, "assessment update")
        if aligned_update % self._config.assessment_interval != 0:
            raise ExecutionError(
                f"assessment at update {aligned_update} is not a multiple of the "
                f"assessment interval {self._config.assessment_interval}"
            )
        if self._last_update is not None:
            if aligned_update <= self._last_update:
                raise ExecutionError("assessment updates must be strictly increasing")
            interval = aligned_update - self._last_update
            if interval != self._config.assessment_interval:
                raise ExecutionError(
                    f"assessment at update {aligned_update} skips the assessment interval: "
                    f"consecutive assessments must be exactly "
                    f"{self._config.assessment_interval} committed updates apart, got {interval}"
                )
        assessed = _require_finite_real(value, "assessment value")
        self._last_update = aligned_update

        best = self._best
        if best is None:
            self._best = assessed
            return False

        margin = float(self._config.min_improvement)
        improved = (
            assessed < best - margin
            if self._config.direction == "min"
            else assessed > best + margin
        )
        if improved:
            self._best = assessed
            self._non_improving = 0
            return False

        self._non_improving += 1
        return self._non_improving >= self._config.patience


# ---------------------------------------------------------------------------
# Recurrent carry detachment
# ---------------------------------------------------------------------------


def detach_carry(state: Mapping[str, Tensor]) -> dict[str, Tensor]:
    """Detach each carried value, preserving forward values.

    Gradient history ends at the truncation boundary while within-window
    recurrence stays differentiable ("Recurrent differentiation",
    ``docs/specs/learning/credit/backpropagation.md``).
    """
    detached: dict[str, Tensor] = {}
    for name, value in state.items():
        if not isinstance(value, Tensor):
            raise ExecutionError(f"carry entry {name!r} is not a tensor")
        detached[name] = value.detach()
    return detached

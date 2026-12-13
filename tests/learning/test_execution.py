"""Specification-based checks for EHP learning-execution coordination.

References:
- ``docs/specs/learning/execution.md`` ("Stateful sequence learning",
  "Training budgets", "Training completion and stopping")
- ``docs/specs/learning/procedure.md`` ("Learning contract",
  "Configuration responsibilities")
- ``docs/specs/learning/credit/backpropagation.md`` ("Recurrent differentiation")
"""

from __future__ import annotations

import math

import pytest
import torch
from hypothesis import assume, given
from hypothesis import strategies as st

import ehp_sn.learning as learning
from ehp_sn.learning.execution import (
    BudgetLedger,
    EarlyStopping,
    EarlyStoppingConfig,
    ExecutionError,
    HardBudgets,
    TerminationReason,
    batch_groups,
    detach_carry,
    resolve_termination,
    window_lengths,
)

POSITIVE_INT = st.integers(min_value=1, max_value=40)


def _stopper(
    *,
    direction: str = "min",
    assessment_interval: int = 2,
    patience: int = 2,
    min_improvement: float = 0.0,
) -> EarlyStopping:
    config = EarlyStoppingConfig(
        direction=direction,
        assessment_interval=assessment_interval,
        patience=patience,
        min_improvement=min_improvement,
    )
    return EarlyStopping(config)


def _reference_groups(
    stream_lengths: tuple[int, ...], max_batch: int
) -> tuple[tuple[int, ...], ...]:
    order: list[int] = []
    buckets: dict[int, list[int]] = {}
    for index, length in enumerate(stream_lengths):
        if length not in buckets:
            buckets[length] = []
            order.append(length)
        buckets[length].append(index)
    groups: list[tuple[int, ...]] = []
    for length in order:
        indices = buckets[length]
        for start in range(0, len(indices), max_batch):
            groups.append(tuple(indices[start : start + max_batch]))
    return tuple(groups)


# ---------------------------------------------------------------------------
# Sequence windows
# ---------------------------------------------------------------------------


def test_window_lengths_reference_example_is_five_five_two() -> None:
    assert window_lengths(12, 5) == (5, 5, 2)


def test_window_lengths_exact_multiple_yields_single_full_window() -> None:
    assert window_lengths(5, 5) == (5,)


def test_window_lengths_single_transition() -> None:
    assert window_lengths(1, 1) == (1,)


def test_window_lengths_truncation_longer_than_history_covers_history_once() -> None:
    assert window_lengths(3, 5) == (3,)


@given(st.integers(min_value=1, max_value=40), st.integers(min_value=1, max_value=40))
def test_window_lengths_always_partition_the_history(n: int, w: int) -> None:
    assume(w <= n)
    lengths = window_lengths(n, w)
    assert sum(lengths) == n
    assert len(lengths) == math.ceil(n / w)
    assert all(0 < length <= w for length in lengths)
    assert lengths[:-1] == (w,) * (len(lengths) - 1)


@pytest.mark.parametrize("n, w", [(0, 1), (-1, 2), (4, 0), (4, -3)])
def test_window_lengths_reject_nonpositive_parameters(n: int, w: int) -> None:
    with pytest.raises(ExecutionError):
        window_lengths(n, w)


@pytest.mark.parametrize("n, w", [(2.5, 1), (4, 2.5), (True, 1), (4, True)])
def test_window_lengths_reject_non_integer_parameters(n: object, w: object) -> None:
    with pytest.raises(ExecutionError):
        window_lengths(n, w)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Batch grouping by equal effective window length
# ---------------------------------------------------------------------------


def test_batch_groups_split_by_length_and_respect_max_batch() -> None:
    groups = batch_groups((5, 5, 2, 5, 3), 2)
    assert groups == ((0, 1), (3,), (2,), (4,))


def test_batch_groups_keep_first_appearance_order_and_never_pad() -> None:
    groups = batch_groups((2, 5, 2, 9, 5, 2), 10)
    assert groups == ((0, 2, 5), (1, 4), (3,))


@given(st.lists(POSITIVE_INT, min_size=1, max_size=12), st.integers(min_value=1, max_value=4))
def test_batch_groups_cover_every_stream_exactly_once(lengths: list[int], max_batch: int) -> None:
    groups = batch_groups(tuple(lengths), max_batch)
    assert groups == _reference_groups(tuple(lengths), max_batch)
    flattened = [index for group in groups for index in group]
    assert sorted(flattened) == list(range(len(lengths)))
    for group in groups:
        assert 0 < len(group) <= max_batch
        assert len({lengths[index] for index in group}) == 1


def test_batch_groups_never_duplicate_a_stream_to_fill_a_group() -> None:
    groups = batch_groups((4, 4, 4, 4, 4), 7)
    assert groups == ((0, 1, 2, 3, 4),)


def test_batch_groups_reject_empty_input() -> None:
    with pytest.raises(ExecutionError):
        batch_groups((), 4)


@pytest.mark.parametrize("max_batch", [0, -2])
def test_batch_groups_reject_nonpositive_max_batch(max_batch: int) -> None:
    with pytest.raises(ExecutionError):
        batch_groups((3, 3), max_batch)


@pytest.mark.parametrize("lengths", [(0, 2), (3, -1)])
def test_batch_groups_reject_nonpositive_stream_length(lengths: tuple[int, ...]) -> None:
    with pytest.raises(ExecutionError):
        batch_groups(lengths, 2)


@pytest.mark.parametrize("lengths, max_batch", [((3.0, 2), 2), ((3, 2), 1.5)])
def test_batch_groups_reject_non_integer_parameters(
    lengths: tuple[object, ...], max_batch: object
) -> None:
    with pytest.raises(ExecutionError):
        batch_groups(lengths, max_batch)  # type: ignore[arg-type]


# ---------------------------------------------------------------------------
# Hard budgets and the ledger
# ---------------------------------------------------------------------------


def test_ledger_requires_at_least_one_effective_finite_hard_budget() -> None:
    with pytest.raises(ExecutionError, match="at least one effective finite hard budget"):
        BudgetLedger(HardBudgets())


@pytest.mark.parametrize(
    "kwargs",
    [
        {"max_optimizer_updates": 0},
        {"max_dataset_passes": -1},
        {"max_processed_examples": 0},
    ],
)
def test_ledger_rejects_nonpositive_configured_budgets(kwargs: dict[str, int]) -> None:
    with pytest.raises(ExecutionError):
        BudgetLedger(HardBudgets(**kwargs))


@pytest.mark.parametrize(
    "kwargs",
    [
        {"max_optimizer_updates": 2.5},
        {"max_dataset_passes": True},
        {"max_processed_examples": "3"},
    ],
)
def test_hard_budgets_reject_non_integer_values(kwargs: dict[str, object]) -> None:
    with pytest.raises(ExecutionError):
        HardBudgets(**kwargs)  # type: ignore[arg-type]


@pytest.mark.parametrize(
    "budgets, commit",
    [
        (HardBudgets(max_optimizer_updates=1), {"updates": 1}),
        (HardBudgets(max_dataset_passes=1), {"passes": 1}),
        (HardBudgets(max_processed_examples=2), {"examples": 2}),
    ],
)
def test_any_reached_budget_blocks_further_dispatch(
    budgets: HardBudgets, commit: dict[str, int]
) -> None:
    ledger = BudgetLedger(budgets)
    assert ledger.permits(**commit)
    ledger.record_commit(**commit)
    assert not ledger.permits(**commit)
    assert not ledger.permits()


def test_permits_rejects_a_request_larger_than_the_remaining_examples() -> None:
    ledger = BudgetLedger(HardBudgets(max_processed_examples=10))
    ledger.record_commit(examples=7)
    assert ledger.remaining_examples() == 3
    assert ledger.permits(examples=3)
    assert not ledger.permits(examples=4)


def test_remaining_examples_is_none_when_the_example_budget_is_inactive() -> None:
    ledger = BudgetLedger(HardBudgets(max_optimizer_updates=5))
    assert ledger.remaining_examples() is None
    assert ledger.permits(examples=1000)


def test_record_commit_advances_every_completed_counter_by_the_supplied_amount() -> None:
    ledger = BudgetLedger(HardBudgets(max_optimizer_updates=10))
    ledger.record_commit(examples=4, updates=2, passes=1)
    assert ledger.updates == 2
    assert ledger.examples == 4
    assert ledger.passes == 1
    ledger.record_commit()
    assert ledger.updates == 3
    assert ledger.examples == 4
    assert ledger.passes == 1


def test_attempt_failure_and_commit_counters_stay_separate() -> None:
    ledger = BudgetLedger(HardBudgets(max_optimizer_updates=10))
    ledger.record_attempt(examples=3)
    ledger.record_failure(examples=3)
    assert ledger.attempted == 1
    assert ledger.failed == 1
    assert ledger.updates == 0
    assert ledger.examples == 0
    assert ledger.passes == 0


def test_failure_never_advances_completed_work_and_retry_does_not_reset() -> None:
    ledger = BudgetLedger(HardBudgets(max_processed_examples=8))
    ledger.record_commit(examples=2, updates=0)
    ledger.record_attempt(examples=2)
    ledger.record_failure(examples=2)
    assert (ledger.examples, ledger.updates, ledger.passes) == (2, 0, 0)
    assert (ledger.attempted, ledger.failed) == (1, 1)
    ledger.record_attempt(examples=2)
    ledger.record_commit(examples=2, updates=0)
    assert (ledger.attempted, ledger.failed) == (2, 1)
    assert ledger.examples == 4
    assert ledger.remaining_examples() == 4


@pytest.mark.parametrize(
    "method, kwargs",
    [
        ("record_attempt", {"examples": -1}),
        ("record_failure", {"examples": -1}),
        ("record_commit", {"examples": -1}),
        ("record_commit", {"updates": -1}),
        ("record_commit", {"passes": -1}),
    ],
)
def test_ledger_rejects_negative_work_amounts(method: str, kwargs: dict[str, int]) -> None:
    ledger = BudgetLedger(HardBudgets(max_optimizer_updates=1))
    with pytest.raises(ExecutionError):
        getattr(ledger, method)(**kwargs)


def test_permits_rejects_negative_requests() -> None:
    ledger = BudgetLedger(HardBudgets(max_optimizer_updates=1))
    with pytest.raises(ExecutionError):
        ledger.permits(updates=-1)


def test_finish_operation_records_budgets_counts_allowance_and_limiting_condition() -> None:
    ledger = BudgetLedger(HardBudgets(max_optimizer_updates=3, max_processed_examples=5))
    ledger.record_commit(updates=1, examples=4)
    ledger.record_attempt(examples=1)
    ledger.record_failure(examples=1)

    record = ledger.finish_operation()

    assert record["max_optimizer_updates"] == 3
    assert record["max_processed_examples"] == 5
    assert "max_dataset_passes" not in record
    assert record["unused_updates"] == 2
    assert record["unused_examples"] == 1
    assert record["attempted"] == 1
    assert record["completed"] == 1
    assert record["failed"] == 1
    assert record["limiting_condition"] is None


def test_limiting_condition_names_the_exhausted_dimension_and_records_zero_allowance() -> None:
    ledger = BudgetLedger(HardBudgets(max_dataset_passes=2, max_processed_examples=5))
    ledger.record_commit(passes=2, examples=1)

    record = ledger.finish_operation()

    assert ledger.limiting_condition() == "max_dataset_passes"
    assert record["limiting_condition"] == "max_dataset_passes"
    assert record["unused_passes"] == 0
    assert record["unused_examples"] == 4


def test_limiting_condition_reports_the_declared_dimension_order() -> None:
    ledger = BudgetLedger(HardBudgets(max_optimizer_updates=1, max_dataset_passes=1))
    ledger.record_commit(updates=1, passes=1)
    assert ledger.limiting_condition() == "max_optimizer_updates"


# ---------------------------------------------------------------------------
# Early stopping
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "kwargs",
    [
        {"direction": "up"},
        {"assessment_interval": 0},
        {"assessment_interval": -1},
        {"assessment_interval": 1.5},
        {"patience": 0},
        {"patience": 2.5},
        {"min_improvement": -0.1},
        {"min_improvement": math.inf},
        {"min_improvement": math.nan},
        {"min_improvement": True},
    ],
)
def test_early_stopping_config_rejects_invalid_fields(kwargs: dict[str, object]) -> None:
    base: dict[str, object] = {
        "direction": "min",
        "assessment_interval": 2,
        "patience": 2,
    }
    with pytest.raises(ExecutionError):
        EarlyStoppingConfig(**(base | kwargs))  # type: ignore[arg-type]


def test_early_stopping_rejects_unaligned_assessment_updates() -> None:
    stopper = _stopper(assessment_interval=2)
    with pytest.raises(ExecutionError, match="assessment interval"):
        stopper.observe(update=1, value=1.0)


def test_early_stopping_min_direction_treats_ties_as_non_improvements() -> None:
    stopper = _stopper(direction="min", patience=2)
    assert stopper.best is None
    assert stopper.observe(update=2, value=1.0) is False
    assert stopper.best == 1.0
    assert stopper.observe(update=4, value=0.5) is False
    assert stopper.best == 0.5
    assert stopper.observe(update=6, value=0.5) is False
    assert stopper.observe(update=8, value=0.6) is True
    assert stopper.best == 0.5


def test_early_stopping_max_direction_treats_ties_as_non_improvements() -> None:
    stopper = _stopper(direction="max", patience=2)
    assert stopper.observe(update=2, value=1.0) is False
    assert stopper.observe(update=4, value=0.9) is False
    assert stopper.observe(update=6, value=1.2) is False
    assert stopper.best == 1.2
    assert stopper.observe(update=8, value=1.2) is False
    assert stopper.observe(update=10, value=0.1) is True


def test_early_stopping_improvement_must_exceed_the_minimum() -> None:
    stopper = _stopper(direction="min", patience=2, min_improvement=0.5)
    assert stopper.observe(update=2, value=1.0) is False
    assert stopper.observe(update=4, value=0.6) is False
    assert stopper.best == 1.0
    assert stopper.observe(update=6, value=0.4) is False
    assert stopper.best == 0.4
    assert stopper.observe(update=8, value=0.4) is False
    assert stopper.observe(update=10, value=0.4) is True


def test_early_stopping_patience_counts_consecutive_non_improvements() -> None:
    stopper = _stopper(direction="min", patience=3)
    stopper.observe(update=2, value=1.0)
    assert stopper.observe(update=4, value=1.0) is False
    assert stopper.observe(update=6, value=0.5) is False
    assert stopper.observe(update=8, value=0.5) is False
    assert stopper.observe(update=10, value=0.5) is False
    assert stopper.observe(update=12, value=0.5) is True


@pytest.mark.parametrize("value", [math.nan, math.inf, -math.inf, None])
def test_early_stopping_rejects_undefined_or_nonfinite_assessments(
    value: float | None,
) -> None:
    stopper = _stopper()
    with pytest.raises(ExecutionError):
        stopper.observe(update=2, value=value)  # type: ignore[arg-type]


def test_early_stopping_rejects_non_increasing_updates() -> None:
    stopper = _stopper()
    stopper.observe(update=2, value=1.0)
    with pytest.raises(ExecutionError):
        stopper.observe(update=2, value=0.5)
    with pytest.raises(ExecutionError):
        stopper.observe(update=0, value=0.5)


def test_early_stopping_rejects_a_skipped_assessment_interval() -> None:
    stopper = _stopper(assessment_interval=2)
    stopper.observe(update=2, value=1.0)

    with pytest.raises(ExecutionError, match="assessment interval"):
        stopper.observe(update=6, value=0.9)
    assert stopper.best == 1.0

    # The skipped attempt recorded nothing: the next admissible assessment is
    # still the one exactly one interval after the last committed one.
    assert stopper.observe(update=4, value=0.9) is False
    assert stopper.best == 0.9


def test_early_stopping_tracks_best_without_restoring_earlier_values() -> None:
    stopper = _stopper(direction="min", patience=1)
    stopper.observe(update=2, value=0.2)
    assert stopper.observe(update=4, value=0.9) is True
    assert stopper.best == 0.2


# ---------------------------------------------------------------------------
# Termination precedence
# ---------------------------------------------------------------------------


def test_termination_reason_values_match_the_specification() -> None:
    assert TerminationReason.FAILED == "failed"
    assert TerminationReason.INTERRUPTED == "interrupted"
    assert TerminationReason.COMPLETED_WITHIN_BUDGET == "completed-within-budget"
    assert TerminationReason.COMPLETED_BY_EARLY_STOPPING == "completed-by-early-stopping"
    assert isinstance(TerminationReason.FAILED, str)


@pytest.mark.parametrize(
    "flags, expected",
    [
        (
            {
                "contract_violation": True,
                "numerical_failure": True,
                "interrupted": True,
                "hard_bound_reached": True,
                "early_stopping_met": True,
            },
            TerminationReason.FAILED,
        ),
        (
            {"numerical_failure": True, "interrupted": True, "hard_bound_reached": True},
            TerminationReason.FAILED,
        ),
        (
            {"contract_violation": False, "early_stopping_met": True},
            TerminationReason.COMPLETED_BY_EARLY_STOPPING,
        ),
        (
            {"interrupted": True, "hard_bound_reached": True, "early_stopping_met": True},
            TerminationReason.INTERRUPTED,
        ),
        (
            {"hard_bound_reached": True, "early_stopping_met": True},
            TerminationReason.COMPLETED_WITHIN_BUDGET,
        ),
    ],
)
def test_resolve_termination_applies_primary_precedence(
    flags: dict[str, bool], expected: TerminationReason
) -> None:
    base = {
        "contract_violation": False,
        "numerical_failure": False,
        "interrupted": False,
        "hard_bound_reached": False,
        "early_stopping_met": False,
    }
    assert resolve_termination(**(base | flags)) is expected


def test_resolve_termination_without_a_cause_raises() -> None:
    with pytest.raises(ExecutionError):
        resolve_termination(
            contract_violation=False,
            numerical_failure=False,
            interrupted=False,
            hard_bound_reached=False,
            early_stopping_met=False,
        )


# ---------------------------------------------------------------------------
# Carry detachment
# ---------------------------------------------------------------------------


def test_detach_carry_preserves_values_and_severs_the_graph() -> None:
    source = torch.tensor([1.0, 2.0], requires_grad=True)
    carry = {"h": source * 2.0, "m": source + 1.0}

    detached = detach_carry(carry)

    assert set(detached) == {"h", "m"}
    assert torch.equal(detached["h"], carry["h"])
    assert torch.equal(detached["m"], carry["m"])
    assert detached["h"].requires_grad is False
    assert detached["h"].grad_fn is None

    sink = torch.tensor(1.0, requires_grad=True)
    (detached["h"] * sink).sum().backward()
    assert source.grad is None
    assert sink.grad is not None


def test_detach_carry_keeps_within_window_derivatives() -> None:
    source = torch.tensor([1.0], requires_grad=True)
    boundary = detach_carry({"h": source * 2.0})["h"]
    gain = torch.tensor([3.0], requires_grad=True)

    second_window = boundary * gain
    second_window.sum().backward()

    assert source.grad is None
    assert gain.grad is not None
    assert torch.equal(gain.grad, torch.tensor([2.0]))


def test_detach_carry_accepts_an_empty_mapping() -> None:
    assert detach_carry({}) == {}


# ---------------------------------------------------------------------------
# Package exports
# ---------------------------------------------------------------------------


def test_execution_api_is_exported_from_the_learning_package() -> None:
    expected = {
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
    }
    assert expected <= set(learning.__all__)
    for name in expected:
        assert getattr(learning, name) is getattr(learning.execution, name)


def test_optimization_exports_are_preserved() -> None:
    preserved = {
        "Adam",
        "AdamAtan2",
        "AdamAtan2Config",
        "AdamConfig",
        "AddressedGradient",
        "JointOptimizers",
        "OptimizationError",
        "SharedCommitCounter",
        "SparseSignSGD",
        "SparseSignSGDConfig",
        "adam_atan2_update",
        "adam_update",
        "clip_global_l2",
        "validate_parameter_groups",
    }
    assert preserved <= set(learning.__all__)
    for name in preserved:
        assert getattr(learning, name) is getattr(learning.optimization, name)

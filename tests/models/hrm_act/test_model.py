"""Model composition tests for HRM-ACT (``models.hrm-act.architecture``)."""

from __future__ import annotations

import inspect

import numpy as np
import pytest
import torch

from ehp_research.models import HrmActModel as ExportedHrmActModel
from ehp_research.models.hrm_act import (
    HrmActCarry,
    HrmActConfig,
    HrmActConfigurationError,
    HrmActModel,
    HrmActSolveResult,
    stablemax_cross_entropy,
)
from ehp_sn.mechanisms.control import exploratory_minimum


def _tiny_config(**overrides: object) -> HrmActConfig:
    values: dict[str, object] = {
        "vocabulary_size": 5,
        "sequence_length": 3,
        "prefix_length": 1,
        "width": 8,
        "high_cycles": 2,
        "low_cycles": 2,
        "high_blocks": 1,
        "low_blocks": 1,
        "heads": 2,
        "expansion": 2.0,
        "rms_epsilon": 1e-5,
        "positional": "rotary",
        "theta": 10000.0,
        "max_segments": 3,
        "exploration": 0.1,
        "supervision": "stablemax",
        "stablemax_epsilon": 1e-6,
        "halt_loss_weight": 0.5,
        "precision": "fp32",
        "ignore_index": -100,
        "objective_reduction": "sum",
    }
    values.update(overrides)
    return HrmActConfig(**values)


def _model(**overrides: object) -> HrmActModel:
    torch.manual_seed(1729)
    return HrmActModel(_tiny_config(**overrides))


def _inputs(batch: int = 2) -> torch.Tensor:
    return torch.tensor([[0, 1, 2], [3, 4, 0]][:batch], dtype=torch.long)


def _apply(blocks: torch.nn.ModuleList, values: torch.Tensor) -> torch.Tensor:
    for block in blocks:
        values = block(values)
    return values


def _current_cycle(
    recurrence: torch.nn.Module,
    embedded: torch.Tensor,
    high: torch.Tensor,
    low: torch.Tensor,
) -> tuple[torch.Tensor, torch.Tensor]:
    with torch.no_grad():
        for _ in range(recurrence.high_cycles):
            for _ in range(recurrence.low_cycles):
                low = _apply(recurrence.low, low + high + embedded)
            high = _apply(recurrence.high, high + low)
    return high, low


def _previous_cycle(
    recurrence: torch.nn.Module,
    embedded: torch.Tensor,
    high: torch.Tensor,
    low: torch.Tensor,
) -> tuple[torch.Tensor, torch.Tensor]:
    with torch.no_grad():
        for _ in range(recurrence.high_cycles):
            previous_low = low
            for _ in range(recurrence.low_cycles):
                low = _apply(recurrence.low, low + high + embedded)
            high = _apply(recurrence.high, high + previous_low)
    return high, low


def test_public_surface_is_exported() -> None:
    assert ExportedHrmActModel is HrmActModel
    assert set(inspect.signature(HrmActModel.segment).parameters) == {
        "self",
        "input_ids",
        "carry",
        "training",
        "rng",
    }
    assert set(inspect.signature(HrmActModel.solve).parameters) == {
        "self",
        "input_ids",
        "training",
        "rng",
        "max_segments",
    }


def test_initial_buffers_are_buffers_not_parameters() -> None:
    model = _model()
    parameter_ids = {id(parameter) for parameter in model.parameters()}
    assert id(model.high_initial) not in parameter_ids
    assert id(model.low_initial) not in parameter_ids
    buffers = dict(model.named_buffers())
    assert "high_initial" in buffers
    assert "low_initial" in buffers
    assert not torch.equal(model.high_initial, model.low_initial)


def test_reset_carry_restores_persistent_buffers_and_not_parameters() -> None:
    model = _model()
    carry = model.reset_carry(2)
    assert isinstance(carry, HrmActCarry)
    assert carry.segments == 0
    assert carry.high.shape == (2, 4, 8)
    assert carry.low.shape == (2, 4, 8)
    assert torch.allclose(carry.high, model.high_initial.expand(2, 4, 8))
    assert torch.allclose(carry.low, model.low_initial.expand(2, 4, 8))
    repeated = model.reset_carry(2)
    assert torch.equal(carry.high, repeated.high)
    assert torch.equal(carry.low, repeated.low)


def test_one_segment_runs_n_cycles_with_t_current_cycle_low_updates() -> None:
    model = _model()
    inputs = _inputs()
    carry = model.reset_carry(2)
    logits, halt_logit, new_carry = model.segment(inputs, carry, training=False)
    assert logits.shape == (2, 3, 5)
    assert halt_logit.shape == (2,)
    assert new_carry.segments == 1

    embedded = model._embed(inputs)
    expected_high, expected_low = _current_cycle(model.recurrence, embedded, carry.high, carry.low)
    assert torch.allclose(new_carry.high, expected_high)
    assert torch.allclose(new_carry.low, expected_low)

    stale_high, stale_low = _previous_cycle(model.recurrence, embedded, carry.high, carry.low)
    assert not torch.allclose(new_carry.high, stale_high)
    assert not torch.allclose(new_carry.low, stale_low)


def test_halt_decisions_never_exceed_the_segment_budget() -> None:
    model = _model()
    result = model.solve(_inputs(), training=True, rng=np.random.default_rng(0), max_segments=3)
    assert isinstance(result, HrmActSolveResult)
    assert result.segments_executed <= 3
    assert len(result.per_segment_logits) == result.segments_executed
    for segment in result.halt_decisions:
        assert all(decision.segment <= 3 for decision in segment)


def test_training_with_exploration_requires_an_explicit_rng() -> None:
    model = _model()
    with pytest.raises(ValueError, match="rng"):
        model.solve(_inputs(), training=True)


def test_evaluation_executes_the_full_maximum_budget() -> None:
    model = _model()
    result = model.solve(_inputs(), training=False, max_segments=2)
    assert result.segments_executed == 2
    assert len(result.per_segment_logits) == 2
    assert result.final_logits.shape == (2, 3, 5)
    final_decisions = result.halt_decisions[-1]
    assert all(decision.reason == "maximum" for decision in final_decisions)


def test_budget_cannot_exceed_the_configured_maximum() -> None:
    model = _model()
    with pytest.raises(ValueError, match="max_segments"):
        model.solve(_inputs(), training=False, max_segments=4)


def test_targets_cannot_enter_the_input_tokens() -> None:
    model = _model()
    carry = model.reset_carry(2)
    for method in (HrmActModel.segment, HrmActModel.solve):
        parameters = inspect.signature(method).parameters
        assert "targets" not in parameters
        assert "target" not in parameters
    with pytest.raises(TypeError):
        model.segment(_inputs(), carry, training=False, targets=torch.zeros((2, 3)))


def test_stablemax_objective_is_finite_differentiable_and_backpropagates() -> None:
    model = _model()
    carry = model.reset_carry(2)
    logits, halt_logit, _ = model.segment(_inputs(), carry, training=False)
    targets = torch.zeros_like(_inputs())
    halt_targets = torch.tensor([1.0, 0.0])

    model.zero_grad()
    loss = model.objective((logits,), targets, (halt_logit,), (halt_targets,))
    assert torch.isfinite(loss)
    loss.backward()
    gradients = [parameter.grad for parameter in model.parameters()]
    assert any(gradient is not None and torch.count_nonzero(gradient) > 0 for gradient in gradients)


def test_stablemax_objective_rejects_a_missing_epsilon_coefficient() -> None:
    logits = torch.zeros(1, 2, 3)
    targets = torch.zeros(1, 2, dtype=torch.long)
    with pytest.raises(HrmActConfigurationError, match="epsilon"):
        stablemax_cross_entropy(logits, targets, epsilon=None)


def test_objective_accepts_ignored_targets() -> None:
    model = _model()
    carry = model.reset_carry(2)
    logits, halt_logit, _ = model.segment(_inputs(), carry, training=False)
    targets = torch.zeros_like(_inputs())
    targets[0, 0] = model.config.ignore_index
    loss = model.objective((logits,), targets, (halt_logit,), (torch.zeros(2),))
    assert torch.isfinite(loss)


def test_solve_returns_finite_logits_for_every_executed_segment() -> None:
    model = _model()
    result = model.solve(_inputs(), training=True, rng=np.random.default_rng(7))
    assert result.segments_executed >= 1
    assert len(result.per_segment_logits) == result.segments_executed
    for per_segment in result.per_segment_logits:
        assert per_segment.shape == (2, 3, 5)
        assert torch.isfinite(per_segment).all()
    assert torch.isfinite(result.final_logits).all()


def test_non_numpy_rng_is_rejected_with_a_clear_error() -> None:
    """Exploration sampling is owned by the numpy-based bounded-halting mechanism."""
    import torch

    model = HrmActModel(_tiny_config())
    with pytest.raises(TypeError, match=r"numpy\.random\.Generator"):
        model.solve(_inputs(), training=True, rng=torch.Generator().manual_seed(0))


def _set_halt_logit(model: HrmActModel, value: float) -> None:
    with torch.no_grad():
        model.halt_head.weight.zero_()
        model.halt_head.bias.zero_()
        model.halt_head.bias[0] = value / 2.0
        model.halt_head.bias[1] = -value / 2.0


def test_strict_tie_continues_until_the_maximum() -> None:
    """MC-11 compares strictly; a zero tie keeps computing until the budget."""
    model = _model(exploration=0.0, max_segments=3)
    _set_halt_logit(model, 0.0)

    result = model.solve(_inputs(), training=True, max_segments=3)

    assert result.segments_executed == 3
    for decisions in result.halt_decisions[:-1]:
        assert all(decision.reason == "continue" for decision in decisions)
    assert all(decision.reason == "maximum" for decision in result.halt_decisions[-1])


def test_training_exploration_respects_the_sampled_minimum() -> None:
    model = _model(exploration=1.0, max_segments=4)
    _set_halt_logit(model, 20.0)
    seed = 7
    expected_minimum = exploratory_minimum(4, 1.0, np.random.default_rng(seed))

    result = model.solve(_inputs(1), training=True, rng=np.random.default_rng(seed), max_segments=4)

    reasons = [decisions[0].reason for decisions in result.halt_decisions]
    assert expected_minimum >= 2
    assert reasons[: expected_minimum - 1] == ["below-minimum"] * (expected_minimum - 1)
    terminal = "maximum" if expected_minimum == 4 else "learned"
    assert reasons[expected_minimum - 1] == terminal
    assert result.segments_executed == expected_minimum


def test_training_reaches_the_forced_maximum_when_halt_is_not_selected() -> None:
    model = _model(exploration=0.0, max_segments=3)
    _set_halt_logit(model, -20.0)

    result = model.solve(_inputs(), training=True, max_segments=3)

    assert result.segments_executed == 3
    assert [decisions[0].reason for decisions in result.halt_decisions] == [
        "continue",
        "continue",
        "maximum",
    ]


def test_single_segment_budget_terminates_without_exploration() -> None:
    model = _model(exploration=1.0, max_segments=1)
    result = model.solve(_inputs(), training=True, rng=np.random.default_rng(0), max_segments=1)
    assert result.segments_executed == 1
    assert all(decision.reason == "maximum" for decision in result.halt_decisions[0])
    assert exploratory_minimum(1, 1.0, np.random.default_rng(0)) == 1

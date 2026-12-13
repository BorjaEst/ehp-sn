"""Learning-objective tests for TEM (``models.tem.learning``)."""

from __future__ import annotations

import dataclasses
from collections.abc import Sequence

import pytest
import torch
from torch import Tensor, nn

from ehp_research.models import TemObjective as ExportedTemObjective
from ehp_research.models.tem import TemConfig, TemObjective, TemStepTerms, TemStreamSpec


def _tiny_config(**overrides: object) -> TemConfig:
    config = TemConfig(
        streams=(
            TemStreamSpec(d_g=4, d_phase=2, retained_history=0.3),
            TemStreamSpec(d_g=5, d_phase=2, retained_history=0.6),
            TemStreamSpec(d_g=6, d_phase=3, retained_history=0.9),
        ),
        d_c=4,
        vocabulary_size=6,
        actions=("a", "b", "c"),
        transition="direct",
        connectivity=((True, True, True), (False, True, True), (False, False, True)),
        decoding_stream=-1,
        generative_iterations=(2, 2, 2),
        inference_iterations=(2, 2, 2),
        attractor_retention=0.8,
        generative_connectivity=((True, True, True),) * 3,
        inference_connectivity=((True, True, True),) * 3,
        generative_uncertainty="network",
        uncertainty_hidden_multiplier=2,
        uncertainty_log_scale_multiplier=6.0,
        uncertainty_log_scale_offset=-2.0,
        correction_enabled=True,
        correction_midpoint=400.0,
        correction_scale=200.0,
        correction_uncertainty_inflation=10_000.0,
        correction_uncertainty_scale=6.0,
        correction_uncertainty_offset=-2.0,
        correction_hidden_multiplier=2,
        correction_weight_init_scale=0.1,
        consolidation_window=3,
        objective_terms=frozenset({"lx_p", "lx_g", "lx_gt", "lp", "lg", "lp_x"}),
    )
    return dataclasses.replace(config, **overrides) if overrides else config


def _one_hot(config: TemConfig, category: int) -> Tensor:
    return torch.nn.functional.one_hot(
        torch.tensor(category), num_classes=config.vocabulary_size
    ).to(torch.float32)


def _one_hot_batch(config: TemConfig, categories: Sequence[int]) -> Tensor:
    return torch.nn.functional.one_hot(
        torch.tensor(list(categories)), num_classes=config.vocabulary_size
    ).to(torch.float32)


def _step_terms(
    config: TemConfig,
    *,
    target: Tensor,
    logits_p: Tensor | None = None,
    logits_g: Tensor | None = None,
    logits_gt: Tensor | None = None,
    p: Tensor | None = None,
    p_hat: Tensor | None = None,
    g: Tensor | None = None,
    g_pi: Tensor | None = None,
    p_x: Tensor | None = None,
    visited: Tensor | None = None,
    source_window_index: int = 0,
) -> TemStepTerms:
    lanes = tuple(target.shape[:-1])
    zero_logits = torch.zeros(target.shape)
    zero_code = torch.zeros((*lanes, 2))
    return TemStepTerms(
        logits_p=zero_logits if logits_p is None else logits_p,
        logits_g=zero_logits if logits_g is None else logits_g,
        logits_gt=zero_logits if logits_gt is None else logits_gt,
        target=target,
        p=zero_code if p is None else p,
        p_hat=zero_code if p_hat is None else p_hat,
        g=zero_code if g is None else g,
        g_pi=zero_code if g_pi is None else g_pi,
        p_x=p_x,
        visited=visited,
        source_window_index=source_window_index,
    )


def test_public_export_matches_module_attribute() -> None:
    assert ExportedTemObjective is TemObjective


def test_regularization_activation_is_explicit_and_independent_of_coefficient_value() -> None:
    base = _tiny_config()
    zero_schedule = dataclasses.replace(
        base,
        objective_terms=frozenset({"lg_reg"}),
        structural_l2_coefficient=0.0,
        structural_l2_decay=10,
    )
    terms = _step_terms(zero_schedule, target=_one_hot(base, 0), g=torch.tensor([3.0, 4.0]))

    # The term is active even though its coefficient is zero; it contributes zero.
    assert TemObjective(zero_schedule).step_loss(terms).item() == 0.0

    active = dataclasses.replace(zero_schedule, structural_l2_coefficient=0.5)
    scheduled = 0.5 * (1.0 - 1.0 / 10.0)  # source window index 0, decay 10
    assert TemObjective(active).step_loss(terms).item() == pytest.approx(
        scheduled * 25.0 / (1.0 + 1e-8)
    )

    l1 = dataclasses.replace(
        base,
        objective_terms=frozenset({"lp_reg"}),
        conjunctive_l1_coefficient=0.25,
        conjunctive_l1_decay=10,
    )
    l1_terms = _step_terms(l1, target=_one_hot(base, 0), p=torch.tensor([3.0, -4.0]))
    scheduled_l1 = 0.25 * (1.0 - 1.0 / 10.0)
    assert TemObjective(l1).step_loss(l1_terms).item() == pytest.approx(
        scheduled_l1 * 7.0 / (1.0 + 1e-8)
    )


def test_active_terms_are_independent_of_inactive_logits() -> None:
    config = _tiny_config(objective_terms=frozenset({"lx_p"}))
    objective = TemObjective(config)
    target = _one_hot(config, 2)
    quiet = _step_terms(config, target=target, logits_p=torch.zeros(config.vocabulary_size))
    noisy = _step_terms(
        config,
        target=target,
        logits_p=torch.zeros(config.vocabulary_size),
        logits_g=torch.full((config.vocabulary_size,), 100.0),
        logits_gt=torch.full((config.vocabulary_size,), -100.0),
    )

    assert objective.step_loss(quiet).item() == pytest.approx(objective.step_loss(noisy).item())


def test_cross_entropy_and_half_sum_squared_consistency_convention() -> None:
    config = _tiny_config(objective_terms=frozenset({"lx_p", "lp"}))
    objective = TemObjective(config)
    logits = torch.tensor([0.3, -0.7, 1.1, 0.0, 0.2, -0.4])
    target = _one_hot(config, 2)
    p = torch.tensor([3.0, 4.0])
    p_hat = torch.tensor([0.0, 1.0])
    terms = _step_terms(config, target=target, logits_p=logits, p=p, p_hat=p_hat)

    cross_entropy = -(target * torch.log_softmax(logits, dim=-1)).sum()
    squared = 0.5 * ((p - p_hat) ** 2).sum()
    assert objective.step_loss(terms).item() == pytest.approx(
        (cross_entropy + squared).item() / (1.0 + 1e-8)
    )


def test_structural_consistency_is_half_the_sum_of_componentwise_squares() -> None:
    config = _tiny_config(objective_terms=frozenset({"lg"}))
    objective = TemObjective(config)
    terms = _step_terms(
        config,
        target=_one_hot(config, 0),
        g=torch.tensor([3.0, 4.0]),
        g_pi=torch.tensor([0.0, 0.0]),
    )

    assert objective.step_loss(terms).item() == pytest.approx(12.5 / (1.0 + 1e-8))


def test_sensory_cued_consistency_requires_p_x_and_is_inactive_otherwise() -> None:
    config = _tiny_config(objective_terms=frozenset({"lp_x"}))
    objective = TemObjective(config)
    target = _one_hot(config, 0)

    with pytest.raises(ValueError, match="p_x"):
        objective.step_loss(_step_terms(config, target=target))

    terms = _step_terms(
        config,
        target=target,
        p=torch.tensor([1.0, 0.0]),
        p_x=torch.tensor([1.0, 2.0]),
    )
    assert TemObjective(config).step_loss(terms).item() == pytest.approx(2.0 / (1.0 + 1e-8))

    without_term = _tiny_config(objective_terms=frozenset({"lx_p"}))
    ignored = _step_terms(
        without_term,
        target=target,
        p=torch.tensor([1.0, 0.0]),
        p_x=torch.tensor([100.0, -100.0]),
    )
    baseline = _step_terms(without_term, target=target, p=torch.tensor([1.0, 0.0]))
    assert TemObjective(without_term).step_loss(ignored).item() == pytest.approx(
        TemObjective(without_term).step_loss(baseline).item()
    )


def test_visited_lane_reduction_uses_visited_count_plus_epsilon() -> None:
    config = _tiny_config(objective_terms=frozenset({"lx_p"}))
    objective = TemObjective(config)
    target = _one_hot_batch(config, [0, 1])
    logits = torch.zeros(2, config.vocabulary_size)
    visited = torch.tensor([True, False])
    terms = _step_terms(config, target=target, logits_p=logits, visited=visited)

    lane_zero = -(target[0] * torch.log_softmax(logits[0], dim=-1)).sum()
    assert objective.step_loss(terms).item() == pytest.approx(lane_zero.item() / (1.0 + 1e-8))


def test_unvisited_positions_contribute_exactly_zero_without_a_label() -> None:
    config = _tiny_config(objective_terms=frozenset({"lx_p"}))
    objective = TemObjective(config)
    target = _one_hot_batch(config, [0, 1])
    logits = torch.zeros(2, config.vocabulary_size)
    logits[1] = float("nan")  # No label from the unvisited lane may reach the loss.
    visited = torch.tensor([False, False])
    terms = _step_terms(config, target=target, logits_p=logits, visited=visited)

    assert objective.step_loss(terms).item() == 0.0


def test_window_loss_divides_by_the_consolidation_window() -> None:
    config = _tiny_config(objective_terms=frozenset({"lp"}), consolidation_window=4)
    objective = TemObjective(config)
    step = _step_terms(
        config,
        target=_one_hot(config, 0),
        p=torch.tensor([2.0, 0.0]),
        p_hat=torch.tensor([0.0, 0.0]),
    )

    per_step = objective.step_loss(step)
    assert per_step.item() == pytest.approx(2.0 / (1.0 + 1e-8))
    assert objective.window_loss([step, step], []).item() == pytest.approx(
        (2.0 * per_step).item() / 4
    )


def test_weight_regularization_is_applied_once_before_window_division() -> None:
    config = _tiny_config(
        objective_terms=frozenset({"lp"}), weight_regularization=True, consolidation_window=2
    )
    objective = TemObjective(config)
    module = nn.Linear(2, 2)
    with torch.no_grad():
        module.weight.copy_(torch.tensor([[1.0, 2.0], [3.0, 4.0]]))
        module.bias.fill_(100.0)
    step = _step_terms(
        config,
        target=_one_hot(config, 0),
        p=torch.tensor([2.0, 0.0]),
        p_hat=torch.tensor([0.0, 0.0]),
    )

    per_step = objective.step_loss(step)
    penalty = 0.001 * 0.5 * (module.weight**2).sum()
    assert objective.window_loss([step], module).item() == pytest.approx(
        (per_step + penalty).item() / 2
    )


def test_withheld_target_cannot_reach_the_predictive_path() -> None:
    config = _tiny_config(objective_terms=frozenset({"lx_gt"}))
    objective = TemObjective(config)
    target = _one_hot(config, 0).requires_grad_(True)

    leaked = _step_terms(config, target=target, logits_gt=target)
    with pytest.raises(ValueError, match="target"):
        objective.step_loss(leaked)

    isolated = _step_terms(config, target=target, logits_gt=torch.zeros_like(target))
    with pytest.raises(ValueError, match="target"):
        objective.step_loss(isolated, predictive_inputs=[target])
    assert torch.isfinite(objective.step_loss(isolated))


def test_backward_produces_gradients_and_window_loss_does_not_backward() -> None:
    config = _tiny_config(objective_terms=frozenset({"lx_p", "lp"}))
    objective = TemObjective(config)
    target = _one_hot(config, 1)
    logits = torch.zeros(config.vocabulary_size, requires_grad=True)
    p = torch.tensor([1.0, 2.0], requires_grad=True)
    p_hat = torch.tensor([0.0, 0.5], requires_grad=True)
    terms = _step_terms(config, target=target, logits_p=logits, p=p, p_hat=p_hat)

    window = objective.window_loss([terms], [])
    assert logits.grad is None
    assert p.grad is None

    window.backward()

    assert logits.grad is not None
    assert p.grad is not None
    assert p_hat.grad is not None
    assert torch.isfinite(logits.grad).all()
    assert torch.isfinite(p.grad).all()


def test_consistency_and_penalty_coefficients_follow_the_source_window_index() -> None:
    base = _tiny_config()
    config = dataclasses.replace(
        base,
        objective_terms=frozenset({"lp", "lg_reg", "lp_reg"}),
        objective_ramp_length=10,
        structural_l2_coefficient=0.2,
        structural_l2_decay=100,
        conjunctive_l1_coefficient=0.5,
        conjunctive_l1_decay=50,
    )
    objective = TemObjective(config)

    def loss_at(index: int) -> float:
        terms = _step_terms(
            config,
            target=_one_hot(config, 0),
            p=torch.tensor([3.0, 4.0]),
            p_hat=torch.tensor([0.0, 1.0]),
            g=torch.tensor([3.0, 4.0]),
            g_pi=torch.zeros(2),
            source_window_index=index,
        )
        return objective.step_loss(terms).item()

    def expected(index: int) -> float:
        multiplier = min((index + 1) / 10, 1.0)
        structural = 0.2 * (1.0 - min((index + 1) / 100, 1.0))
        conjunctive = 0.5 * (1.0 - min((index + 1) / 50, 1.0))
        return (multiplier * 9.0 + structural * 25.0 + conjunctive * 7.0) / (1.0 + 1e-8)

    for index in (0, 9, 100):
        assert loss_at(index) == pytest.approx(expected(index))


def test_objective_rejects_a_negative_source_window_index() -> None:
    config = _tiny_config(objective_terms=frozenset({"lp"}))
    terms = _step_terms(
        config,
        target=_one_hot(config, 0),
        p=torch.tensor([2.0, 0.0]),
        p_hat=torch.tensor([0.0, 0.0]),
        source_window_index=-1,
    )
    with pytest.raises(ValueError, match="source_window_index"):
        TemObjective(config).step_loss(terms)

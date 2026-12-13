"""State and lifecycle tests for TEM (``models.tem.state-lifecycle``)."""

from __future__ import annotations

import dataclasses

import pytest
import torch
from torch import nn

from ehp_research.models import TemState as ExportedTemState
from ehp_research.models.tem import TemConfig, TemState, TemStreamSpec
from ehp_research.models.tem.state import assert_preserving, effective_memory_coefficients

CORRECTION_SETTINGS = (
    "correction_midpoint",
    "correction_scale",
    "correction_uncertainty_inflation",
    "correction_uncertainty_scale",
    "correction_uncertainty_offset",
    "correction_hidden_multiplier",
    "correction_weight_init_scale",
)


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
        memory_clip_bounds=None,
        objective_terms=frozenset({"lx_p", "lx_g", "lx_gt", "lp", "lg", "lp_x"}),
    )
    return dataclasses.replace(config, **overrides) if overrides else config


def _uncorrected_config() -> TemConfig:
    values: dict[str, object] = {name: None for name in CORRECTION_SETTINGS}
    values.update(
        correction_enabled=False,
        objective_terms=frozenset({"lx_p", "lx_g", "lx_gt", "lp", "lg"}),
    )
    return dataclasses.replace(_tiny_config(), **values)


def _state_tensors(state: TemState) -> list[torch.Tensor]:
    tensors = [state.generative_memory, state.filtered_history, *state.structural]
    if state.inference_memory is not None:
        tensors.append(state.inference_memory)
    tensors.extend(state.conjunctive)
    return tensors


def test_public_export_matches_module_attribute() -> None:
    assert ExportedTemState is TemState


def test_initialisation_uses_prior_zeros_memories_and_does_not_score_prediction() -> None:
    config = _tiny_config()
    prior = torch.arange(config.total_structural, dtype=torch.float32)
    observed: list[int] = []

    def assimilate(state: TemState) -> None:
        observed.append(state.source_window_index)
        state.filtered_history = torch.ones_like(state.filtered_history)

    state = TemState.initialise_environment(config, prior, assimilate)

    assert torch.equal(torch.cat(state.structural), prior)
    assert torch.count_nonzero(state.generative_memory) == 0
    assert state.inference_memory is not None
    assert torch.count_nonzero(state.inference_memory) == 0
    assert torch.equal(
        state.filtered_history, torch.ones(len(config.streams), config.d_c, dtype=torch.float32)
    )
    assert all(torch.count_nonzero(code) == 0 for code in state.conjunctive)
    assert state.source_window_index == 0
    assert state.optimizer_update == 0
    assert observed == [0]


def test_initialisation_rejects_a_callback_that_returns_a_scored_prediction() -> None:
    config = _tiny_config()
    prior = torch.zeros(config.total_structural)

    with pytest.raises(ValueError, match="prediction"):
        TemState.initialise_environment(
            config, prior, lambda state: torch.zeros(config.vocabulary_size)
        )


def test_initialisation_omits_inference_memory_without_correction() -> None:
    config = _uncorrected_config()
    state = TemState.initialise_environment(config, torch.zeros(config.total_structural))
    assert state.inference_memory is None


def test_environment_reset_clears_memories_and_history_but_keeps_learned_prior() -> None:
    config = _tiny_config()
    prior = nn.Parameter(torch.arange(config.total_structural, dtype=torch.float32))
    state = TemState.initialise_environment(config, prior)
    state.generative_memory = torch.ones_like(state.generative_memory)
    assert state.inference_memory is not None
    state.inference_memory = torch.ones_like(state.inference_memory)
    state.filtered_history = torch.ones_like(state.filtered_history)
    state.conjunctive = tuple(torch.ones_like(code) for code in state.conjunctive)
    state.source_window_index = 9
    state.optimizer_update = 4
    previous_prior = prior.detach().clone()
    with torch.no_grad():
        prior.add_(1.0)

    state.reset_environment()

    assert torch.count_nonzero(state.generative_memory) == 0
    assert state.inference_memory is not None
    assert torch.count_nonzero(state.inference_memory) == 0
    assert torch.count_nonzero(state.filtered_history) == 0
    assert all(torch.count_nonzero(code) == 0 for code in state.conjunctive)
    # The current learned prior is re-established, not the value captured at initialisation.
    assert torch.equal(torch.cat(state.structural), prior.detach())
    assert not torch.equal(torch.cat(state.structural), previous_prior)
    # Counters are training-progression state, not environmental state.
    assert state.source_window_index == 9
    assert state.optimizer_update == 4
    assert prior.requires_grad


class _DeclaredResetModule(nn.Module):
    def __init__(self) -> None:
        super().__init__()
        self.weight = nn.Parameter(torch.zeros(2, 2))

    def reset_parameters(self) -> None:
        with torch.no_grad():
            self.weight.fill_(3.0)


def test_parameter_reset_is_distinct_and_touches_only_parameters() -> None:
    config = _tiny_config()
    state = TemState.initialise_environment(config, torch.ones(config.total_structural))
    memory = state.generative_memory.clone()
    module = _DeclaredResetModule()
    parameter = module.weight

    state.reset_parameters(module)

    assert module.weight is parameter
    assert torch.equal(module.weight, torch.full((2, 2), 3.0))
    assert torch.equal(state.generative_memory, memory)

    # A bare parameter iterable has no declared initializer and is reset to zero.
    bare = nn.Parameter(torch.ones(3))
    state.reset_parameters([bare])
    assert torch.count_nonzero(bare) == 0
    assert torch.equal(state.generative_memory, memory)


def test_truncation_detaches_gradients_preserving_values_and_advances_source_window() -> None:
    config = _tiny_config()
    prior = nn.Parameter(torch.randn(config.total_structural))
    state = TemState.initialise_environment(config, prior)
    state.generative_memory = torch.ones_like(state.generative_memory, requires_grad=True) * 2.0
    assert state.inference_memory is not None
    state.inference_memory = torch.ones_like(state.inference_memory, requires_grad=True) * 3.0
    state.filtered_history = torch.ones_like(state.filtered_history, requires_grad=True) * 4.0
    state.structural = tuple(
        tensor.detach().clone().requires_grad_(True) * 5.0 for tensor in state.structural
    )
    state.conjunctive = tuple(
        tensor.detach().clone().requires_grad_(True) * 6.0 for tensor in state.conjunctive
    )
    state.optimizer_update = 2
    before = [tensor.detach().clone() for tensor in _state_tensors(state)]

    assert all(tensor.grad_fn is not None for tensor in _state_tensors(state))

    state.truncate()

    after = _state_tensors(state)
    assert all(tensor.grad_fn is None for tensor in after)
    for previous, current in zip(before, after, strict=True):
        assert torch.equal(previous, current)
    assert state.source_window_index == 1
    assert state.optimizer_update == 2


def test_advance_optimizer_moves_only_the_optimizer_update() -> None:
    config = _tiny_config()
    state = TemState.initialise_environment(config, torch.ones(config.total_structural))
    state.source_window_index = 6
    state.optimizer_update = 2

    state.advance_optimizer()

    assert state.optimizer_update == 3
    assert state.source_window_index == 6


def test_preservation_guard_rejects_acquisition_forgetting_and_content_changes() -> None:
    # Zero remembering alone is insufficient: retention-times-memory remains a write.
    with pytest.raises(ValueError, match="zero remembering alone"):
        assert_preserving(0.9, 0.0)
    with pytest.raises(ValueError, match="acquisition"):
        assert_preserving(1.0, 0.5, None, None)
    # Content-changing boundary clipping is rejected even at unit retention.
    with pytest.raises(ValueError, match="clip"):
        assert_preserving(1.0, 0.0, (-1.0, 1.0), None)
    with pytest.raises(ValueError, match="pending"):
        assert_preserving(1.0, 0.0, None, torch.zeros(2))
    # eta=0 with lambda=1 is still insufficient without explicit boundary declarations.
    with pytest.raises(ValueError, match="zero remembering alone"):
        assert_preserving(1.0, 0.0)

    assert_preserving(1.0, 0.0, None, None)


def test_preserve_returns_memory_and_rejects_pending_factors() -> None:
    config = _tiny_config()
    state = TemState.initialise_environment(config, torch.ones(config.total_structural))

    assert state.preserve() is state.generative_memory
    with pytest.raises(ValueError, match="pending"):
        state.preserve(factors_pending=torch.zeros(2))


def test_effective_memory_coefficients_constant_and_ramped_policies() -> None:
    config = _tiny_config()

    assert effective_memory_coefficients(config, 0) == (
        config.memory_retention_target,
        config.memory_remembering_target,
    )

    retention, remembering = effective_memory_coefficients(
        config, 49, retention_ramp_length=200, remembering_ramp_length=100
    )
    assert retention == pytest.approx(config.memory_retention_target * 50 / 200)
    assert remembering == pytest.approx(config.memory_remembering_target * 50 / 100)

    retention, remembering = effective_memory_coefficients(
        config, 199, retention_ramp_length=200, remembering_ramp_length=100
    )
    assert retention == pytest.approx(config.memory_retention_target)
    assert remembering == pytest.approx(config.memory_remembering_target)

    saturated = effective_memory_coefficients(
        config, 10_000, retention_ramp_length=200, remembering_ramp_length=100
    )
    assert saturated == pytest.approx(
        (config.memory_retention_target, config.memory_remembering_target)
    )


@pytest.mark.parametrize("index", [-1, -5])
def test_effective_memory_coefficients_rejects_negative_index(index: int) -> None:
    with pytest.raises(ValueError):
        effective_memory_coefficients(_tiny_config(), index)


@pytest.mark.parametrize("length", [0, -1, 1.5, True])
def test_effective_memory_coefficients_rejects_invalid_ramp_length(length: object) -> None:
    with pytest.raises(ValueError):
        effective_memory_coefficients(_tiny_config(), 0, retention_ramp_length=length)  # type: ignore[arg-type]


def test_reference_linear_ramp_policy_is_applied_by_source_window_index() -> None:
    config = TemConfig.reference("grid4")
    assert config.memory_coefficient_policy == "linear-ramp"
    retention_ramp, remembering_ramp = config.memory_ramp_lengths
    assert (retention_ramp, remembering_ramp) == (200, 16_000)

    origin = effective_memory_coefficients(config, 0, retention_ramp, remembering_ramp)
    assert origin == pytest.approx((0.9999 / 200, 0.5 / 16_000))

    mid = effective_memory_coefficients(config, 99, retention_ramp, remembering_ramp)
    assert mid == pytest.approx((0.9999 * 100 / 200, 0.5 * 100 / 16_000))

    saturated = effective_memory_coefficients(config, 20_000, retention_ramp, remembering_ramp)
    assert saturated == pytest.approx((0.9999, 0.5))


def test_truncation_applies_the_configured_boundary_clip_once() -> None:
    config = dataclasses.replace(_tiny_config(), memory_clip_bounds=(-1.0, 1.0))
    state = TemState.initialise_environment(config, torch.ones(config.total_structural))
    state.generative_memory = torch.full_like(state.generative_memory, 2.0)
    assert state.inference_memory is not None
    state.inference_memory = torch.full_like(state.inference_memory, -2.0)

    # Intermediate values are not clipped; clipping happens only at the boundary.
    assert state.generative_memory[0, 0].item() == pytest.approx(2.0)
    assert state.inference_memory[0, 0].item() == pytest.approx(-2.0)

    state.truncate()

    assert state.generative_memory[0, 0].item() == pytest.approx(1.0)
    assert state.inference_memory[0, 0].item() == pytest.approx(-1.0)


def test_preserve_covers_both_environmental_memories() -> None:
    config = _tiny_config()
    state = TemState.initialise_environment(config, torch.ones(config.total_structural))
    state.generative_memory = torch.ones_like(state.generative_memory)
    assert state.inference_memory is not None
    state.inference_memory = torch.full_like(state.inference_memory, 0.5)
    generative = state.generative_memory.clone()
    inference = state.inference_memory.clone()

    returned = state.preserve()

    assert returned is state.generative_memory
    assert torch.equal(state.generative_memory, generative)
    assert torch.equal(state.inference_memory, inference)

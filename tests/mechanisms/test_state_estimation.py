from __future__ import annotations

import pytest
import torch

from ehp_sn.mechanisms.state_estimation import gated_categorical_filtering, gaussian_fusion


def test_equal_uncertainty_fusion_returns_arithmetic_mean() -> None:
    mean_pi = torch.tensor([1.0, -3.0])
    mean_x = torch.tensor([3.0, 1.0])
    std = torch.tensor([2.0, 2.0])
    mean, fused_std = gaussian_fusion(mean_pi, std, mean_x, std)
    assert torch.allclose(mean, torch.tensor([2.0, -1.0]))
    assert torch.allclose(fused_std, std / torch.sqrt(torch.tensor(2.0)))


def test_lower_uncertainty_receives_greater_weight_and_uncertainty_decreases() -> None:
    mean_pi = torch.tensor([0.0])
    mean_x = torch.tensor([10.0])
    std_pi = torch.tensor([1.0])
    std_x = torch.tensor([0.1])
    mean, fused_std = gaussian_fusion(mean_pi, std_pi, mean_x, std_x)
    assert mean.item() > 9.0
    assert fused_std.item() < std_x.item()


def test_gaussian_fusion_rejects_bad_shapes_and_nonpositive_scales() -> None:
    with pytest.raises(ValueError):
        gaussian_fusion(torch.zeros(2), torch.ones(2), torch.zeros(3), torch.ones(3))
    with pytest.raises(ValueError):
        gaussian_fusion(torch.zeros(2), torch.zeros(2), torch.zeros(2), torch.ones(2))


def test_gated_filtering_endpoints_and_simplex_preservation() -> None:
    state = torch.tensor([0.5, 0.5])
    transition = torch.eye(2)
    evidence = torch.tensor([1.0, 3.0])
    assert torch.allclose(gated_categorical_filtering(state, transition, evidence, 0.0), state)
    at_one = gated_categorical_filtering(state, transition, evidence, 1.0)
    assert torch.allclose(at_one, torch.tensor([0.25, 0.75]))
    intermediate = gated_categorical_filtering(state, transition, evidence, 0.5)
    assert torch.allclose(intermediate.sum(), torch.tensor(1.0))
    assert (intermediate >= 0).all()


def test_gated_filtering_validates_even_when_gate_is_zero() -> None:
    with pytest.raises(ValueError):
        gated_categorical_filtering(
            torch.tensor([0.5, 0.5]),
            torch.zeros(2, 2),
            torch.tensor([1.0, 1.0]),
            0.0,
        )

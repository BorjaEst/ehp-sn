from __future__ import annotations

import math

import pytest
import torch

from ehp_sn.mechanisms.recurrence import (
    HierarchicalRecurrence,
    SelectedGRUCell,
    action_conditioned_recurrence,
    direct_action_projection,
    rotary_positions,
    tem_structural_propagation,
)


def test_selected_gru_uses_reset_before_recurrent_matrix() -> None:
    cell = SelectedGRUCell(1, 1)
    with torch.no_grad():
        for parameter in (cell.W_z, cell.U_z, cell.b_z):
            parameter.zero_()
        for parameter in (cell.W_d, cell.U_d, cell.b_d):
            parameter.zero_()
        cell.W_v.zero_()
        cell.b_v.zero_()
        cell.U_v.fill_(2.0)
    values = torch.tensor([[1.0]])
    carry = torch.tensor([[1.0]])
    # z = d = 0.5, candidate = tanh((0.5 * 1) * 2) = tanh(1)
    expected = 0.5 * 1.0 + 0.5 * math.tanh(1.0)
    assert torch.allclose(cell(values, carry), torch.tensor([[expected]]))


def test_action_conditioned_recurrence_and_unknown_action_rejection() -> None:
    state = torch.tensor([1.0, 0.0])
    matrices = {"east": torch.eye(2)}
    result = action_conditioned_recurrence(state, "east", matrices)
    assert torch.allclose(result, torch.tanh(state))
    with pytest.raises(ValueError):
        action_conditioned_recurrence(state, "north", matrices)


def test_structural_propagation_clips_componentwise() -> None:
    state = torch.tensor([0.5, -0.5])
    identity = torch.eye(2)
    propagated = tem_structural_propagation(state, identity)
    assert torch.allclose(propagated, torch.tensor([1.0, -1.0]))


def test_direct_action_projection_respects_connectivity_mask() -> None:
    mask = torch.tensor([[1.0, 0.0], [0.0, 1.0]])
    projection = torch.zeros(4, 2)
    projection[0, 0] = 2.0
    projection[3, 0] = 3.0
    matrix = direct_action_projection(projection, 0, 2, mask)
    assert matrix.shape == (2, 2)
    assert torch.allclose(matrix, torch.tensor([[2.0, 0.0], [0.0, 3.0]]))


def test_hierarchical_recurrence_shape_and_rejections() -> None:
    module = HierarchicalRecurrence(
        width=8,
        high_cycles=2,
        low_cycles=2,
        high_blocks=1,
        low_blocks=1,
        heads=2,
        expansion=2.0,
        epsilon=1e-6,
        positional="rotary",
    )
    embedded = torch.zeros(1, 3, 8)
    high, low = module(embedded, embedded, embedded)
    assert high.shape == (1, 3, 8) and low.shape == (1, 3, 8)
    with pytest.raises(ValueError):
        HierarchicalRecurrence(
            width=8,
            high_cycles=1,
            low_cycles=1,
            high_blocks=1,
            low_blocks=1,
            heads=3,
            expansion=2.0,
            epsilon=1e-6,
            positional="rotary",
        )
    with pytest.raises(ValueError):
        HierarchicalRecurrence(
            width=6,
            high_cycles=1,
            low_cycles=1,
            high_blocks=1,
            low_blocks=1,
            heads=2,
            expansion=2.0,
            epsilon=1e-6,
            positional="rotary",
        )


def test_rotary_requires_even_head_dimension() -> None:
    angles = rotary_positions(4, 4, 10000.0)
    assert angles.shape == (4, 2)
    with pytest.raises(ValueError):
        rotary_positions(4, 3, 10000.0)

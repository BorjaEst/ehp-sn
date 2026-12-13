"""TEM sensory filtering and structural-sensory conjunction (MC-02)."""

from __future__ import annotations

import pytest
import torch

from ehp_sn.mechanisms.representation import TEMSensoryFiltering, _normalize_sensory


def _module(**overrides: object) -> TEMSensoryFiltering:
    values: dict[str, object] = {
        "num_categories": 6,
        "code_dim": 4,
        "rho": (0.5, 0.8),
        "phase_dims": (2, 2),
        "structural_dims": (4, 4),
    }
    values.update(overrides)
    return TEMSensoryFiltering(**values)


def test_scalar_sensory_scale_replaces_the_matrix_projection() -> None:
    module = _module()
    assert not hasattr(module, "stream_projection")
    assert module.beta_logit.shape == (2,)

    structural = torch.tensor([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8])
    filtered, conjunctions = module(torch.tensor(0), structural)
    encoded = module.encode(torch.tensor(0))

    for stream in range(2):
        retained = torch.sigmoid(module.gamma_logit[stream])
        history = (1.0 - retained) * encoded
        expected = torch.sigmoid(module.beta_logit[stream]) * _normalize_sensory(history)
        # The learned scalar is nonzero at construction, so the conjunction is
        # not identically zero.
        assert torch.count_nonzero(expected) > 0
        assert torch.allclose(filtered[stream], expected)

        selected = structural[stream * 4 : stream * 4 + 2]
        repeated = selected.repeat_interleave(module.code_dim)
        tiled = filtered[stream].repeat(module.phase_dims[stream])
        expected_conjunction = torch.nn.functional.leaky_relu(
            torch.clamp(repeated * tiled, -1.0, 1.0), negative_slope=0.01
        )
        assert torch.allclose(conjunctions[stream], expected_conjunction)

    assert any(torch.count_nonzero(code) > 0 for code in conjunctions)


def test_sensory_scale_logit_initializes_the_beta_parameter() -> None:
    module = _module(sensory_scale_logit=(0.0, 2.0))
    assert torch.allclose(module.beta_logit, torch.tensor([0.0, 2.0]))
    assert torch.allclose(torch.sigmoid(module.beta_logit), torch.sigmoid(torch.tensor([0.0, 2.0])))


def test_sensory_scale_logit_count_must_match_streams() -> None:
    with pytest.raises(ValueError, match="sensory-scale logit"):
        _module(sensory_scale_logit=(1.0,))

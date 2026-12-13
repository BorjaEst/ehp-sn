"""State-estimation mechanisms: normalized Gaussian fusion (MC-05) and gated filtering (MC-13)."""

from __future__ import annotations

import torch
from torch import Tensor


def _finite_positive(value: Tensor, name: str) -> None:
    if not torch.is_floating_point(value):
        raise ValueError(f"{name} must be a floating-point tensor")
    if not torch.isfinite(value).all():
        raise ValueError(f"{name} contains nonfinite values")
    if not (value > 0).all():
        raise ValueError(f"{name} must be strictly positive")


def gaussian_fusion(
    mean_pi: Tensor,
    std_pi: Tensor,
    mean_x: Tensor,
    std_x: Tensor,
) -> tuple[Tensor, Tensor]:
    """Normalized product of two same-coordinate diagonal Gaussian estimates.

    Equal uncertainties return the arithmetic mean, lower uncertainty receives
    greater precision weight and the fused uncertainty is coordinatewise lower
    than either input. Inputs are unchanged.
    """
    if (
        mean_pi.shape != mean_x.shape
        or std_pi.shape != std_x.shape
        or mean_pi.shape != std_pi.shape
    ):
        raise ValueError("Gaussian fusion requires matching nonempty shapes")
    if mean_pi.numel() == 0:
        raise ValueError("Gaussian fusion requires a nonempty coordinate domain")
    _finite_positive(std_pi, "path-integrated standard deviation")
    _finite_positive(std_x, "sensory standard deviation")
    if not torch.isfinite(mean_pi).all() or not torch.isfinite(mean_x).all():
        raise ValueError("Gaussian fusion means must be finite")
    precision_pi = std_pi.pow(-2)
    precision_x = std_x.pow(-2)
    precision_q = precision_pi + precision_x
    variance_q = precision_q.reciprocal()
    mean_q = variance_q * (mean_pi * precision_pi + mean_x * precision_x)
    return mean_q, variance_q.sqrt()


def gated_categorical_filtering(
    state: Tensor,
    transition: Tensor,
    evidence: Tensor,
    gate: Tensor | float,
) -> Tensor:
    """Convex gated normalized update of a categorical state (MC-13).

    ``c' = (1 - gamma) c + gamma * normalize((T^T c) * rho)``. All preconditions
    apply even at ``gamma == 0``.
    """
    if state.ndim != 1 or transition.ndim != 2 or evidence.ndim != 1:
        raise ValueError(
            "categorical filtering expects a vector state, matrix transition and vector evidence"
        )
    size = state.shape[0]
    if size == 0 or transition.shape != (size, size) or evidence.shape != (size,):
        raise ValueError("incompatible categorical dimensions")
    if (
        not torch.isfinite(state).all()
        or not torch.isfinite(transition).all()
        or not torch.isfinite(evidence).all()
    ):
        raise ValueError("categorical filtering inputs must be finite")
    if not (transition >= 0).all() or not (evidence >= 0).all():
        raise ValueError("transition and evidence must be nonnegative")
    row_sums = transition.sum(dim=1)
    if not torch.allclose(row_sums, torch.ones_like(row_sums), atol=1e-6, rtol=0):
        raise ValueError("transition matrix must be row-stochastic")
    gamma = torch.as_tensor(gate, dtype=state.dtype, device=state.device)
    if gamma.ndim != 0 or not torch.isfinite(gamma) or not (0 <= gamma <= 1):
        raise ValueError("advancement gate must be a finite scalar in [0, 1]")
    candidate = (transition.transpose(0, 1) @ state) * evidence
    normalizer = candidate.sum()
    if not torch.isfinite(normalizer) or normalizer <= 0:
        raise ValueError("normalized candidate has a nonpositive normalizer")
    normalized = candidate / normalizer
    return (1 - gamma) * state + gamma * normalized

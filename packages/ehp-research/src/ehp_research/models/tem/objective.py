"""TEM learning objective (``models.tem.learning``).

:class:`TemObjective` computes the deterministic reference objective from
``models.tem.learning`` "Model learning objectives" and "Predictive learning".
Term activity comes from ``TemConfig.objective_terms`` only; it is never
inferred from a coefficient value, so an active term with a zero coefficient
is still active and contributes zero.

Lane convention: every supplied tensor carries an optional leading lane
dimension and a final feature dimension. All non-final dimensions are
flattened into lanes. ``visited`` is a Boolean mask over those lanes. The
per-position reduction sums each applicable visited-lane loss and divides by
``visited.sum() + 1e-8``; an unvisited position contributes exactly zero and
introduces no label.

Term activity is independent of coefficient values. Active consistency terms
are scaled by the source-window-indexed temporal multiplier
``a_u = min((u + 1) / objective_ramp_length, 1)`` (unit when no ramp length is
declared), and the active ``lg_reg``/``lp_reg`` penalties use the declared
linear decays ``coefficient * (1 - min((u + 1) / decay, 1))``. The index is
carried by :class:`TemStepTerms` and is not the environmental movement counter.
"""

from __future__ import annotations

from collections.abc import Iterable, Sequence
from dataclasses import dataclass

import torch
from torch import Tensor, nn
from torch.nn import functional as F

from .configuration import TemConfig

__all__ = ["TemObjective", "TemStepTerms"]

WEIGHT_REGULARIZATION_COEFFICIENT = 0.001
VISITED_EPSILON = 1e-8


@dataclass(frozen=True, slots=True)
class TemStepTerms:
    """One arrival position's objective inputs.

    ``logits_gt`` is the only next-observation prediction: it comes from
    ``g_PI``, formed before the destination observation is exposed. ``p_x`` is
    the retrieved conjunctive code and is required exactly when ``lp_x`` is
    active. ``target`` is the one-hot destination observation and must never
    share identity with the predictive path's inputs.
    """

    logits_p: Tensor
    logits_g: Tensor
    logits_gt: Tensor
    target: Tensor
    p: Tensor
    p_hat: Tensor
    g: Tensor
    g_pi: Tensor
    p_x: Tensor | None = None
    visited: Tensor | None = None
    source_window_index: int = 0


def _lane_count(shape: torch.Size) -> int:
    count = 1
    for dimension in shape:
        count *= dimension
    return count


def _cross_entropy(logits: Tensor, target: Tensor, lanes: int) -> Tensor:
    flat_logits = logits.reshape(lanes, -1)
    flat_target = target.reshape(lanes, -1)
    return -(flat_target * F.log_softmax(flat_logits, dim=-1)).sum(dim=-1)


def _half_squared(left: Tensor, right: Tensor, lanes: int) -> Tensor:
    difference = left.reshape(lanes, -1) - right.reshape(lanes, -1)
    return 0.5 * (difference**2).sum(dim=-1)


class TemObjective:
    """Per-position and per-window objective for one :class:`TemConfig`."""

    def __init__(self, config: TemConfig) -> None:
        self.config = config
        self._terms = config.objective_terms
        if "lp_x" in self._terms and not config.correction_enabled:
            raise ValueError(
                "lp_x requires correction to be enabled (models.tem.learning 'Predictive learning')"
            )

    def step_loss(
        self,
        terms: TemStepTerms,
        predictive_inputs: Sequence[Tensor] = (),
    ) -> Tensor:
        """Return the visited-lane-reduced loss for one arrival position.

        Term activation follows ``models.tem.learning`` "Predictive learning":
        each sensory cross-entropy contributes only when active; consistency
        terms are half the sum of componentwise squares; ``lg_reg`` adds
        ``structural_l2_coefficient * ||g||_2^2`` and ``lp_reg`` adds
        ``conjunctive_l1_coefficient * ||p||_1``.

        ``predictive_inputs`` names the tensors feeding the pre-observation
        path. The withheld destination target must not reach that path
        ("Credit assignment" / "no write before prediction"); an input that is
        identical to ``terms.target`` is rejected rather than heuristically
        inferred.
        """
        self._assert_target_isolated(terms, predictive_inputs)
        self._validate_shapes(terms)
        index = self._progress_index(terms.source_window_index)

        target = terms.target
        lane_shape = target.shape[:-1]
        lanes = _lane_count(lane_shape)

        # No visited lane: exactly zero, and no label is consumed.
        if terms.visited is not None and not bool(terms.visited.any()):
            return torch.zeros((), dtype=target.dtype, device=target.device)

        components: list[Tensor] = []
        if "lx_p" in self._terms:
            components.append(_cross_entropy(terms.logits_p, target, lanes))
        if "lx_g" in self._terms:
            components.append(_cross_entropy(terms.logits_g, target, lanes))
        if "lx_gt" in self._terms:
            components.append(_cross_entropy(terms.logits_gt, target, lanes))
        if "lp" in self._terms:
            components.append(
                self._consistency_multiplier(index) * _half_squared(terms.p, terms.p_hat, lanes)
            )
        if "lg" in self._terms:
            components.append(
                self._consistency_multiplier(index) * _half_squared(terms.g, terms.g_pi, lanes)
            )
        if "lp_x" in self._terms:
            if terms.p_x is None:
                raise ValueError(
                    "lp_x is active but TemStepTerms.p_x was not supplied "
                    "(models.tem.learning 'Predictive learning')"
                )
            components.append(
                self._consistency_multiplier(index) * _half_squared(terms.p, terms.p_x, lanes)
            )
        if "lg_reg" in self._terms:
            coefficient = self.config.structural_l2_coefficient
            decay = self.config.structural_l2_decay
            if coefficient is None:
                raise ValueError("lg_reg is active but structural_l2_coefficient is unset")
            if decay is None:
                raise ValueError("lg_reg is active but structural_l2_decay is unset")
            scheduled = coefficient * (1.0 - min((index + 1) / decay, 1.0))
            components.append(scheduled * (terms.g.reshape(lanes, -1) ** 2).sum(dim=-1))
        if "lp_reg" in self._terms:
            coefficient = self.config.conjunctive_l1_coefficient
            decay = self.config.conjunctive_l1_decay
            if coefficient is None:
                raise ValueError("lp_reg is active but conjunctive_l1_coefficient is unset")
            if decay is None:
                raise ValueError("lp_reg is active but conjunctive_l1_decay is unset")
            scheduled = coefficient * (1.0 - min((index + 1) / decay, 1.0))
            components.append(scheduled * terms.p.reshape(lanes, -1).abs().sum(dim=-1))

        if not components:
            return torch.zeros((), dtype=target.dtype, device=target.device)

        lane_loss = torch.stack(components, dim=0).sum(dim=0)
        if terms.visited is None:
            return lane_loss.sum() / (lanes + VISITED_EPSILON)

        mask = terms.visited.reshape(-1).to(torch.bool)
        lane_loss = torch.where(mask, lane_loss, torch.zeros_like(lane_loss))
        denominator = mask.to(lane_loss.dtype).sum() + VISITED_EPSILON
        return lane_loss.sum() / denominator

    def window_loss(
        self,
        steps: Sequence[TemStepTerms],
        parameters: nn.Module | Iterable[Tensor],
    ) -> Tensor:
        """Return the window objective without performing a backward pass.

        Per ``models.tem.learning`` "Parameter-update coordination", the
        per-position losses are summed, the optional weight penalty is added
        once, and the result is divided by ``consolidation_window``. The weight
        penalty is ``0.001 * sum(0.5 * w**2)`` over non-bias weights; for a
        module, parameters named ``bias`` are excluded, and for a bare tensor
        iterable, tensors with fewer than two dimensions are treated as biases.
        """
        losses = [self.step_loss(step) for step in steps]
        total: Tensor | None = torch.stack(losses).sum() if losses else None

        if self.config.weight_regularization:
            penalty = self._weight_regularization(parameters)
            total = penalty if total is None else total + penalty

        if total is None:
            total = torch.zeros(())
        return total / self.config.consolidation_window

    def _weight_regularization(self, parameters: nn.Module | Iterable[Tensor]) -> Tensor:
        if isinstance(parameters, nn.Module):
            weights = [
                parameter
                for name, parameter in parameters.named_parameters()
                if not name.endswith("bias")
            ]
        else:
            weights = [parameter for parameter in parameters if parameter.ndim > 1]
        if not weights:
            return torch.zeros(())
        penalty = torch.stack([0.5 * (weight**2).sum() for weight in weights]).sum()
        return WEIGHT_REGULARIZATION_COEFFICIENT * penalty

    def _consistency_multiplier(self, index: int) -> float:
        ramp = self.config.objective_ramp_length
        if ramp is None:
            return 1.0
        return min((index + 1) / ramp, 1.0)

    @staticmethod
    def _progress_index(value: object) -> int:
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            raise ValueError("source_window_index must be a nonnegative integer")
        return value

    def _validate_shapes(self, terms: TemStepTerms) -> None:
        target = terms.target
        if target.ndim < 1:
            raise ValueError("target must carry a final observation dimension")
        for name in ("logits_p", "logits_g", "logits_gt"):
            logits = getattr(terms, name)
            if logits.shape != target.shape:
                raise ValueError(
                    f"{name} must match the target shape {tuple(target.shape)}, "
                    f"got {tuple(logits.shape)}"
                )
        lane_shape = target.shape[:-1]
        for left_name, right_name in (("p", "p_hat"), ("g", "g_pi")):
            left = getattr(terms, left_name)
            right = getattr(terms, right_name)
            if left.shape != right.shape or left.shape[:-1] != lane_shape:
                raise ValueError(f"{left_name} and {right_name} must be lane-compatible vectors")
        if terms.p_x is not None and terms.p_x.shape != terms.p.shape:
            raise ValueError("p_x must match the p shape")
        if terms.visited is not None and terms.visited.shape != lane_shape:
            raise ValueError(
                f"visited must have the lane shape {tuple(lane_shape)}, "
                f"got {tuple(terms.visited.shape)}"
            )

    @staticmethod
    def _assert_target_isolated(terms: TemStepTerms, predictive_inputs: Sequence[Tensor]) -> None:
        if terms.logits_gt is terms.target:
            raise ValueError(
                "the predictive path received the withheld target tensor; "
                "logits_gt must be formed from g_PI before the target is exposed "
                "(models.tem.learning 'Credit assignment')"
            )
        for tensor in predictive_inputs:
            if tensor is terms.target:
                raise ValueError(
                    "the withheld target reaches the predictive path; "
                    "models.tem.learning requires a causal pre-observation prediction"
                )

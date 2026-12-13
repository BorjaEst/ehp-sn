"""Bounded halt/continue control (MC-11)."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

import torch
from numpy.random import Generator


@dataclass(frozen=True, slots=True)
class HaltDecision:
    halt: bool
    reason: Literal["learned", "below-minimum", "maximum", "continue"]
    segment: int


def _validate(max_segments: int, segment: int, minimum: int) -> None:
    if not isinstance(max_segments, int) or isinstance(max_segments, bool) or max_segments < 1:
        raise ValueError("maximum segment count must be a positive integer")
    if not isinstance(segment, int) or isinstance(segment, bool) or segment < 1:
        raise ValueError("current segment count must be a positive integer")
    if not isinstance(minimum, int) or isinstance(minimum, bool) or minimum < 1:
        raise ValueError("exploratory minimum must be a positive integer")
    if minimum > max_segments:
        raise ValueError("exploratory minimum exceeds the maximum segment budget")


def bounded_halt_decision(
    halt_logit: torch.Tensor | float,
    continue_logit: torch.Tensor | float,
    *,
    segment: int,
    max_segments: int,
    minimum_segments: int = 1,
) -> HaltDecision:
    """Decide whether another reasoning segment executes.

    Halt iff ``segment >= max_segments`` or (``segment >= minimum_segments`` and
    ``halt_logit > continue_logit``). The comparison is strict: ties continue.
    """
    _validate(max_segments, segment, minimum_segments)
    halt_value = torch.as_tensor(halt_logit, dtype=torch.float64)
    continue_value = torch.as_tensor(continue_logit, dtype=torch.float64)
    if halt_value.ndim != 0 or continue_value.ndim != 0:
        raise ValueError("halt/continue logits must be scalars")
    if not torch.isfinite(halt_value) or not torch.isfinite(continue_value):
        raise ValueError("halt/continue logits must be finite")
    if segment >= max_segments:
        return HaltDecision(True, "maximum", segment)
    if segment < minimum_segments:
        return HaltDecision(False, "below-minimum", segment)
    if bool(halt_value > continue_value):
        return HaltDecision(True, "learned", segment)
    return HaltDecision(False, "continue", segment)


def exploratory_minimum(max_segments: int, epsilon: float, rng: Generator) -> int:
    """Draw the exploratory minimum used during training-time exploration.

    For ``max_segments >= 2``, with probability ``epsilon`` draw uniformly from
    ``{2, ..., max_segments}``; otherwise return ``1``. For ``max_segments == 1``
    no exploration is sampled.
    """
    if not isinstance(max_segments, int) or isinstance(max_segments, bool) or max_segments < 1:
        raise ValueError("maximum segment count must be a positive integer")
    if not isinstance(epsilon, (int, float)) or not 0.0 <= float(epsilon) <= 1.0:
        raise ValueError("exploration probability must be finite and in [0, 1]")
    if max_segments == 1:
        return 1
    if rng.random() < float(epsilon):
        return int(rng.integers(2, max_segments + 1))
    return 1


def reference_evaluation_budget(max_segments: int) -> range:
    """Reference evaluation runs every problem to the maximum segment budget."""
    if not isinstance(max_segments, int) or isinstance(max_segments, bool) or max_segments < 1:
        raise ValueError("maximum segment count must be a positive integer")
    return range(1, max_segments + 1)

"""Associative mechanisms: scheduled attractor retrieval (MC-03) and oriented update (MC-04)."""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence

import torch
from torch import Tensor

Activation = "clipped leaky-ReLU [-1,1], slope 0.01"


def _activation(values: Tensor) -> Tensor:
    return torch.nn.functional.leaky_relu(torch.clamp(values, -1.0, 1.0), negative_slope=0.01)


def attractor_retrieval(
    cues: Sequence[Tensor],
    memory: Mapping[tuple[int, int], Tensor],
    connectivity: Sequence[frozenset[int]] | Sequence[set[int]],
    *,
    retention: float,
    schedule: Sequence[int],
) -> list[Tensor]:
    """Simultaneous iterative associative retrieval per stream.

    Inactive streams preserve their values while remaining available as sources.
    The source memory is never modified.
    """
    streams = len(cues)
    if streams == 0:
        raise ValueError("attractor retrieval requires at least one stream")
    if len(connectivity) != streams or len(schedule) != streams:
        raise ValueError("stream count must agree across cues, connectivity and schedule")
    if not math.isfinite(retention) or not 0 <= retention <= 1:
        raise ValueError("retention coefficient must be finite and in [0, 1]")
    for count in schedule:
        if not isinstance(count, int) or isinstance(count, bool) or count < 1:
            raise ValueError("retrieval schedule entries must be finite positive integers")
    states = [_activation(cue) for cue in cues]
    for stream, cue in enumerate(cues):
        if cue.ndim != 1 or cue.shape[0] == 0:
            raise ValueError(f"cue stream {stream} must be a nonempty vector")
    for (destination, source), block in memory.items():
        if block.ndim != 2:
            raise ValueError("associative memory blocks must be matrices")
        if block.shape[1] != cues[source].shape[0] or block.shape[0] != cues[destination].shape[0]:
            raise ValueError("associative block dimensions do not match the stream declarations")
    maximum = max(schedule)
    for iteration in range(maximum):
        previous = states
        updated: list[Tensor] = []
        for stream in range(streams):
            if iteration < schedule[stream]:
                accumulation = retention * previous[stream]
                for source in sorted(connectivity[stream]):
                    block = memory.get((stream, source))
                    if block is None:
                        raise ValueError(
                            f"missing associative block for connected pair ({stream}, {source})"
                        )
                    accumulation = accumulation + block @ previous[source]
                updated.append(_activation(accumulation))
            else:
                updated.append(previous[stream])
        states = updated
    return states


def oriented_update(
    inferred: Tensor,
    retrieved: Tensor,
    previous_memory: Tensor,
    *,
    retention: float,
    remembering: float,
    connectivity_mask: Tensor,
    clip_bounds: tuple[float, float] | None = None,
) -> Tensor:
    """Column-valued oriented associative write ``M_t = lambda M_{t-1} + eta (p - p_hat)(p + p_hat)^T``."""
    if inferred.ndim != 1 or retrieved.shape != inferred.shape:
        raise ValueError("inferred and retrieved codes must be compatible vectors")
    width = inferred.shape[0]
    if previous_memory.shape != (width, width):
        raise ValueError("previous memory shape does not match the conjunctive code dimension")
    if connectivity_mask.shape != (width, width):
        raise ValueError("connectivity mask shape does not match the memory")
    if not math.isfinite(retention) or not 0 <= retention <= 1:
        raise ValueError("retention coefficient must be finite and in [0, 1]")
    if not math.isfinite(remembering) or remembering < 0:
        raise ValueError("remembering coefficient must be finite and nonnegative")
    if not torch.isfinite(inferred).all() or not torch.isfinite(retrieved).all():
        raise ValueError("conjunctive codes must be finite")
    contribution = remembering * torch.outer(inferred - retrieved, inferred + retrieved)
    memory = retention * previous_memory + contribution
    memory = torch.where(connectivity_mask.to(torch.bool), memory, torch.zeros_like(memory))
    if clip_bounds is not None:
        lower, upper = clip_bounds
        if not (
            math.isfinite(lower) and math.isfinite(upper) and lower < upper and lower <= 0 <= upper
        ):
            raise ValueError("clipping bounds must be finite with L < U and L <= 0 <= U")
        memory = torch.clamp(memory, lower, upper)
    return memory


def preservation_check(
    retention: float,
    remembering: float,
    *,
    clip_bounds: tuple[float, float] | None = None,
    mask_changes_content: bool = False,
) -> bool:
    """A preservation phase prohibits acquisition, forgetting and content changes.

    Per docs/specs/mechanisms/memory/foundations.md "Memory preservation", unit
    retention and zero remembering are insufficient: a content-changing boundary
    clipping or a restrictive connectivity mask is not authorized during
    preservation.
    """
    return (
        retention == 1.0 and remembering == 0.0 and clip_bounds is None and not mask_changes_content
    )

"""Paired experiential bank (MC-07), admission, positional-key read (MC-08) and
joint-cue landmark correction (MC-09)."""

from __future__ import annotations

import math
from collections.abc import Callable

import torch
from torch import Tensor


def _layer_norm_zero(values: Tensor, epsilon: float) -> Tensor:
    if not math.isfinite(epsilon) or epsilon <= 0:
        raise ValueError("retrieval normalization epsilon must be positive and finite")
    mean = values.mean(dim=-1, keepdim=True)
    variance = values.var(dim=-1, unbiased=False, keepdim=True)
    return (values - mean) / torch.sqrt(variance + epsilon)


class PairedBank:
    """Ordered set of admitted ``(position, sensory)`` pairs with shared entry order."""

    def __init__(self, positional_dim: int, vocabulary_size: int) -> None:
        if positional_dim < 1 or vocabulary_size < 1:
            raise ValueError("bank dimensions must be positive integers")
        self.positional_dim = positional_dim
        self.vocabulary_size = vocabulary_size
        self._positions: list[Tensor] = []
        self._sensory: list[Tensor] = []
        self._categories: list[str] = []

    def __len__(self) -> int:
        return len(self._positions)

    @property
    def categories(self) -> tuple[str, ...]:
        return tuple(self._categories)

    def positions(self) -> Tensor:
        if not self._positions:
            return torch.zeros(0, self.positional_dim)
        return torch.stack(self._positions)

    def sensory(self) -> Tensor:
        if not self._sensory:
            return torch.zeros(0, self.vocabulary_size)
        return torch.stack(self._sensory)

    def append(self, position: Tensor, sensory: Tensor, category: str) -> None:
        if position.shape != (self.positional_dim,):
            raise ValueError("positional entry does not match the bank dimension")
        if sensory.shape != (self.vocabulary_size,):
            raise ValueError("sensory entry does not match the vocabulary size")
        self._positions.append(position.clone())
        self._sensory.append(sensory.clone())
        self._categories.append(category)

    def clear(self) -> None:
        self._positions.clear()
        self._sensory.clear()
        self._categories.clear()


def is_duplicate(
    bank: PairedBank,
    position: Tensor,
    category: str,
    *,
    threshold: float,
    cosine_epsilon: float,
) -> bool:
    """Duplicate predicate: positional similarity at or above threshold and category identity."""
    if not math.isfinite(threshold) or not 0 < threshold <= 1:
        raise ValueError("admission threshold must be finite and in (0, 1]")
    if not math.isfinite(cosine_epsilon) or cosine_epsilon <= 0:
        raise ValueError("cosine denominator epsilon must be positive and finite")
    if len(bank) == 0:
        return False
    # The admission decision is a fixed gate for the backward pass
    # (``models.tem-t.formulation`` "Operational formulation"), so similarity is
    # evaluated on detached values: it yields no gradient and no autograd
    # "convert requires_grad tensor to scalar" warning.
    query = position.detach()
    for stored, stored_category in zip(bank.positions(), bank.categories, strict=True):
        if stored_category != category:
            continue
        stored = stored.detach()
        denominator = max(float(stored.norm() * query.norm()), cosine_epsilon)
        similarity = float(stored @ query) / denominator
        if similarity >= threshold:
            return True
    return False


def admit(
    bank: PairedBank,
    position: Tensor,
    sensory: Tensor,
    category: str,
    *,
    threshold: float,
    cosine_epsilon: float,
) -> bool:
    """Append an actual corrected pair unless it is a duplicate; preserve existing entries."""
    if is_duplicate(bank, position, category, threshold=threshold, cosine_epsilon=cosine_epsilon):
        return False
    bank.append(position, sensory, category)
    return True


def positional_keys(positions: Tensor, projection: Tensor, epsilon: float) -> Tensor:
    return _layer_norm_zero(positions, epsilon) @ projection


def position_key_read(
    query: Tensor,
    bank: PairedBank,
    projection: Tensor,
    *,
    normalization_epsilon: float,
) -> Tensor:
    """Attention over positional keys returning an already admitted sensory value."""
    count = len(bank)
    if count == 0:
        return torch.zeros(bank.vocabulary_size)
    keys = positional_keys(bank.positions(), projection, normalization_epsilon)
    key_dim = projection.shape[1]
    query_key = _layer_norm_zero(query, normalization_epsilon) @ projection
    scale = (1.0 / math.sqrt(key_dim)) * math.log(count)
    scores = torch.softmax(scale * (query_key @ keys.T), dim=0)
    return scores @ bank.sensory()


def joint_cue_correction(
    predicted_position: Tensor,
    category_one_hot: Tensor,
    bank: PairedBank,
    projection: Tensor,
    gate_network: Callable[[Tensor], Tensor],
    *,
    normalization_epsilon: float,
) -> tuple[Tensor, Tensor | None]:
    """Joint positional and sensory retrieval with a learned gated correction."""
    count = len(bank)
    if count == 0:
        return predicted_position, None
    positions = bank.positions()
    keys = positional_keys(positions, projection, normalization_epsilon)
    query_key = _layer_norm_zero(predicted_position, normalization_epsilon) @ projection
    sensory_similarity = category_one_hot @ bank.sensory().T
    positional_similarity = keys @ query_key
    joint = sensory_similarity * positional_similarity
    key_dim = projection.shape[1]
    scale = (1.0 / math.sqrt(key_dim)) * math.log(count)
    weights = torch.softmax(scale * joint, dim=0)
    landmark = weights @ positions
    gate = torch.sigmoid(gate_network(torch.cat((landmark, predicted_position))))
    corrected = predicted_position + gate * (landmark - predicted_position)
    return corrected, landmark

"""TEM sensory filtering and structural-sensory conjunction (MC-02)."""

from __future__ import annotations

import math
from collections.abc import Sequence

import torch
from torch import Tensor, nn


def two_hot_codebook(num_categories: int, code_dim: int) -> Tensor:
    """Distinct fixed injective two-hot codes for a finite category domain."""
    if (
        not isinstance(num_categories, int)
        or isinstance(num_categories, bool)
        or num_categories < 1
    ):
        raise ValueError("category count must be a positive integer")
    if not isinstance(code_dim, int) or isinstance(code_dim, bool) or code_dim < 2:
        raise ValueError("two-hot code dimension must be an integer >= 2")
    capacity = code_dim * (code_dim - 1) // 2
    if num_categories > capacity:
        raise ValueError(
            f"insufficient two-hot capacity: {num_categories} categories require more than {capacity} codes"
        )
    codes = []
    for first in range(code_dim):
        for second in range(first + 1, code_dim):
            code = torch.zeros(code_dim)
            code[first] = 1.0
            code[second] = 1.0
            codes.append(code)
    return torch.stack(codes[:num_categories])


def _normalize_sensory(values: Tensor) -> Tensor:
    centered = torch.relu(values - values.mean(dim=-1, keepdim=True))
    norm = centered.norm(dim=-1, keepdim=True)
    return torch.where(
        norm > 0,
        centered / torch.where(norm > 0, norm, torch.ones_like(norm)),
        torch.zeros_like(centered),
    )


class TEMSensoryFiltering(nn.Module):
    """Sensory encoding, multiscale temporal filtering and conjunctive output.

    ``rho`` is the retained-history coefficient; ``alpha = 1 - rho`` controls how
    strongly the current observation updates the filter. Confusing the
    complement reverses the time scale. Each stream applies a learned scalar
    sensory scale ``w_p^f = sigmoid(beta_f)`` to the normalized sensory vector;
    no trainable ``code_dim x code_dim`` projection is part of MC-02.
    """

    def __init__(
        self,
        *,
        num_categories: int,
        code_dim: int,
        rho: Sequence[float],
        phase_dims: Sequence[int],
        structural_dims: Sequence[int],
        encoder: str = "two-hot",
        hidden_dim: int | None = None,
        update_policy: str = "every-observation",
        sensory_scale_logit: Sequence[float] | None = None,
        epsilon: float = 1e-5,
    ) -> None:
        super().__init__()
        if encoder not in {"two-hot", "learned"}:
            raise ValueError("encoder must be 'two-hot' or 'learned'")
        if update_policy not in {"every-observation", "movement-only"}:
            raise ValueError("update policy must be 'every-observation' or 'movement-only'")
        if not math.isfinite(epsilon) or epsilon <= 0:
            raise ValueError("normalization epsilon must be positive and finite")
        if len(rho) != len(phase_dims) or len(rho) != len(structural_dims):
            raise ValueError(
                "stream counts must agree across rho, phase dimensions and structural dimensions"
            )
        for coefficient in rho:
            if not 0 < coefficient < 1:
                raise ValueError("retained-history coefficients must lie strictly in (0, 1)")
        for phase, structural in zip(phase_dims, structural_dims, strict=True):
            if not isinstance(phase, int) or not 1 <= phase <= structural:
                raise ValueError(
                    "phase dimension must be a positive integer not exceeding the stream dimension"
                )
        if sensory_scale_logit is not None:
            logits = tuple(float(value) for value in sensory_scale_logit)
            if len(logits) != len(rho):
                raise ValueError("sensory-scale logit count must agree with the stream count")
            if not all(math.isfinite(value) for value in logits):
                raise ValueError("sensory-scale logits must be finite")
        else:
            logits = (1.0,) * len(rho)
        self.num_categories = num_categories
        self.code_dim = code_dim
        self.streams = len(rho)
        self.phase_dims = tuple(phase_dims)
        self.structural_dims = tuple(structural_dims)
        self.update_policy = update_policy
        self.epsilon = epsilon
        if encoder == "two-hot":
            self.register_buffer(
                "codebook", two_hot_codebook(num_categories, code_dim), persistent=True
            )
            self.encoder = None
        else:
            if hidden_dim is None or hidden_dim < 1:
                raise ValueError("learned encoder requires a positive hidden width")
            self.codebook = None
            self.encoder = nn.Sequential(
                nn.Linear(num_categories, hidden_dim),
                nn.ELU(),
                nn.Linear(hidden_dim, code_dim),
            )
        self.gamma_logit = nn.Parameter(torch.logit(torch.tensor(list(rho), dtype=torch.float32)))
        self.beta_logit = nn.Parameter(torch.tensor(logits, dtype=torch.float32))
        self.register_buffer("history", torch.zeros(self.streams, code_dim), persistent=False)

    def reset(self) -> None:
        self.history = torch.zeros_like(self.history)

    def encode(self, category_index: Tensor) -> Tensor:
        if self.codebook is not None:
            return self.codebook[category_index]
        encoder = self.encoder
        if encoder is None:  # pragma: no cover - construction invariant
            raise RuntimeError("learned encoder is not initialized")
        one_hot = torch.nn.functional.one_hot(category_index, self.num_categories).to(
            next(encoder.parameters()).dtype
        )
        return encoder(one_hot)

    def forward(
        self,
        category_index: Tensor,
        structural: Tensor,
        *,
        movement_occurred: bool | None = None,
    ) -> tuple[list[Tensor], list[Tensor]]:
        """Return per-stream filtered sensory vectors and conjunctive representations."""
        if structural.ndim != 1 or structural.shape[0] != sum(self.structural_dims):
            raise ValueError("structural vector does not match the declared stream dimensions")
        if self.update_policy == "movement-only" and movement_occurred is None:
            raise ValueError(
                "movement-only filtering requires an explicit movement-occurrence input"
            )
        if self.update_policy == "every-observation" and movement_occurred is not None:
            raise ValueError("movement-occurrence is inactive under every-observation filtering")
        encoded = self.encode(category_index)
        advance = self.update_policy == "every-observation" or bool(movement_occurred)
        if advance:
            retained = torch.sigmoid(self.gamma_logit).unsqueeze(-1)
            alpha = 1 - retained
            self.history = retained * self.history + alpha * encoded
        filtered: list[Tensor] = []
        conjunctions: list[Tensor] = []
        offset = 0
        for stream in range(self.streams):
            dimension = self.structural_dims[stream]
            block = self.history[stream]
            weight = torch.sigmoid(self.beta_logit[stream])
            sensory = weight * _normalize_sensory(block)
            filtered.append(sensory)
            phase = self.phase_dims[stream]
            selected = structural[offset : offset + phase]
            repeated = selected.repeat_interleave(self.code_dim)
            tiled = sensory.repeat(phase)
            conjunction = torch.nn.functional.leaky_relu(
                torch.clamp(repeated * tiled, -1.0, 1.0), negative_slope=0.01
            )
            conjunctions.append(conjunction)
            offset += dimension
        return filtered, conjunctions

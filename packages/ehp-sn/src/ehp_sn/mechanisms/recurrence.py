"""Recurrent mechanisms: selected GRU (MC-12), action-conditioned recurrence (MC-06),
TEM structural propagation (MC-01) and coupled hierarchical recurrence (MC-10)."""

from __future__ import annotations

import math
from collections.abc import Mapping

import torch
from torch import Tensor, nn


def _check_positive_int(value: int, name: str) -> None:
    if not isinstance(value, int) or isinstance(value, bool) or value < 1:
        raise ValueError(f"{name} must be a positive integer")


class SelectedGRUCell(nn.Module):
    """Gated recurrent cell with the selected reset-before-recurrent convention.

    The reset gate multiplies the working carry *before* the recurrent matrix
    multiplication. Native PyTorch places reset after the affine transform, so a
    native ``nn.GRUCell`` is not a mathematical substitute without correspondence.
    """

    def __init__(self, input_dim: int, working_dim: int) -> None:
        super().__init__()
        _check_positive_int(input_dim, "input dimension")
        _check_positive_int(working_dim, "working-state dimension")
        self.input_dim = input_dim
        self.working_dim = working_dim
        self.W_z = nn.Parameter(torch.empty(working_dim, input_dim))
        self.U_z = nn.Parameter(torch.empty(working_dim, working_dim))
        self.b_z = nn.Parameter(torch.zeros(working_dim))
        self.W_d = nn.Parameter(torch.empty(working_dim, input_dim))
        self.U_d = nn.Parameter(torch.empty(working_dim, working_dim))
        self.b_d = nn.Parameter(torch.zeros(working_dim))
        self.W_v = nn.Parameter(torch.empty(working_dim, input_dim))
        self.U_v = nn.Parameter(torch.empty(working_dim, working_dim))
        self.b_v = nn.Parameter(torch.zeros(working_dim))
        bound = 1.0 / math.sqrt(working_dim)
        for parameter in (self.W_z, self.U_z, self.W_d, self.U_d, self.W_v, self.U_v):
            nn.init.uniform_(parameter, -bound, bound)

    def forward(self, values: Tensor, carry: Tensor) -> Tensor:
        if values.shape[-1] != self.input_dim or carry.shape[-1] != self.working_dim:
            raise ValueError("incompatible GRU input or working-state dimensions")
        z = torch.sigmoid(values @ self.W_z.T + carry @ self.U_z.T + self.b_z)
        d = torch.sigmoid(values @ self.W_d.T + carry @ self.U_d.T + self.b_d)
        candidate = torch.tanh(values @ self.W_v.T + (d * carry) @ self.U_v.T + self.b_v)
        return (1 - z) * carry + z * candidate


def action_conditioned_recurrence(
    positional_state: Tensor,
    movement: object,
    transition_matrices: Mapping[object, Tensor],
) -> Tensor:
    """``e' = tanh(e W_a)`` over an interpreted finite movement domain."""
    if positional_state.ndim < 1 or positional_state.shape[-1] == 0:
        raise ValueError("positional state must have a positive final dimension")
    if movement not in transition_matrices:
        raise ValueError(f"movement is not in the declared action domain: {movement!r}")
    matrix = transition_matrices[movement]
    width = positional_state.shape[-1]
    if matrix.shape != (width, width):
        raise ValueError("movement matrix shape does not match the positional dimension")
    return torch.tanh(positional_state @ matrix)


def direct_action_projection(
    action_projection: Tensor,
    action_index: int,
    action_count: int,
    connectivity_mask: Tensor,
) -> Tensor:
    """Direct profile: ``W_a = C_g * reshape(U q(a))``."""
    if not isinstance(action_index, int) or not 0 <= action_index < action_count:
        raise ValueError("action index outside the interpreted action domain")
    total = connectivity_mask.shape[0]
    if connectivity_mask.shape != (total, total):
        raise ValueError("connectivity mask must be square")
    if action_projection.shape != (total * total, action_count):
        raise ValueError("action projection shape does not match derived dimensions")
    encoded = torch.nn.functional.one_hot(
        torch.tensor(action_index, device=action_projection.device), action_count
    ).to(action_projection.dtype)
    return connectivity_mask * (action_projection @ encoded).reshape(total, total)


def mixed_action_projection(
    action_projection: Tensor,
    bias_projection: Tensor,
    hidden_bias: Tensor,
    action_index: int,
    action_count: int,
    connectivity_mask: Tensor,
) -> Tensor:
    """Mixed profile: ``h_a = tanh(B q(a) + b)``; ``W_a = C_g * reshape(U h_a)``."""
    if not isinstance(action_index, int) or not 0 <= action_index < action_count:
        raise ValueError("action index outside the interpreted action domain")
    total = connectivity_mask.shape[0]
    encoded = torch.nn.functional.one_hot(
        torch.tensor(action_index, device=action_projection.device), action_count
    ).to(action_projection.dtype)
    hidden = torch.tanh(bias_projection @ encoded + hidden_bias)
    if action_projection.shape != (total * total, hidden.shape[0]):
        raise ValueError("mixed action projection shape does not match derived dimensions")
    return connectivity_mask * (action_projection @ hidden).reshape(total, total)


def tem_structural_propagation(previous_state: Tensor, transition_matrix: Tensor) -> Tensor:
    """Residual action-conditioned structural propagation with componentwise clipping."""
    if previous_state.ndim != 1 or transition_matrix.shape != (
        previous_state.shape[0],
        previous_state.shape[0],
    ):
        raise ValueError("incompatible structural state or transition matrix")
    if not torch.isfinite(previous_state).all() or not torch.isfinite(transition_matrix).all():
        raise ValueError("structural propagation inputs must be finite")
    return torch.clamp(previous_state + transition_matrix @ previous_state, -1.0, 1.0)


def state_dependent_uncertainty(
    previous_state: Tensor,
    weight: Tensor,
    bias: Tensor,
    output_weight: Tensor,
    output_bias: Tensor,
    scale: float,
    offset: float,
) -> Tensor:
    """State-dependent positive diagonal standard deviation with a detached input."""
    if not math.isfinite(scale) or scale <= 0 or not math.isfinite(offset):
        raise ValueError("log-scale multiplier must be positive finite and offset finite")
    detached = previous_state.detach()
    hidden = torch.nn.functional.elu(weight @ detached + bias)
    log_scale = scale * torch.tanh(output_weight @ hidden + output_bias) + offset
    return torch.exp(log_scale)


def fixed_diagonal_uncertainty(value: Tensor | float, size: int) -> Tensor:
    """Validate and broadcast a required positive finite diagonal uncertainty."""
    _check_positive_int(size, "structural dimension")
    tensor = torch.as_tensor(value, dtype=torch.float64)
    if not torch.isfinite(tensor).all() or not (tensor > 0).all():
        raise ValueError("fixed uncertainty must be positive and finite")
    if tensor.ndim == 0:
        return tensor.expand(size)
    if tensor.shape != (size,):
        raise ValueError("fixed diagonal uncertainty does not match the structural dimension")
    return tensor


def rms_normalize(values: Tensor, epsilon: float) -> Tensor:
    if not math.isfinite(epsilon) or epsilon <= 0:
        raise ValueError("RMS epsilon must be positive and finite")
    return values / torch.sqrt(values.pow(2).mean(dim=-1, keepdim=True) + epsilon)


def _rotate_half_pairs(values: Tensor, angle: Tensor) -> Tensor:
    half = values.shape[-1] // 2
    first, second = values[..., :half], values[..., half:]
    cos, sin = torch.cos(angle), torch.sin(angle)
    rotated_first = first * cos - second * sin
    rotated_second = first * sin + second * cos
    return torch.cat((rotated_first, rotated_second), dim=-1)


def rotary_positions(sequence_length: int, head_dim: int, theta: float) -> Tensor:
    """RoPE angles for one-dimensional nonnegative sequence indices."""
    _check_positive_int(sequence_length, "sequence length")
    _check_positive_int(head_dim, "head dimension")
    if head_dim % 2 != 0:
        raise ValueError("rotary positional encoding requires an even head dimension")
    if not math.isfinite(theta) or theta <= 0:
        raise ValueError("RoPE frequency base must be positive and finite")
    index = torch.arange(head_dim // 2, dtype=torch.float64)
    frequencies = theta ** (-2 * index / head_dim)
    positions = torch.arange(sequence_length, dtype=torch.float64).unsqueeze(1)
    return positions * frequencies.unsqueeze(0)


class MultiheadSelfAttention(nn.Module):
    """Full-sequence bidirectional attention, no biases and no dropout."""

    def __init__(self, width: int, heads: int, *, rotary: bool, theta: float) -> None:
        super().__init__()
        _check_positive_int(width, "hidden dimension")
        _check_positive_int(heads, "attention heads")
        if width % heads != 0:
            raise ValueError("attention heads must divide the hidden dimension")
        self.width = width
        self.heads = heads
        self.head_dim = width // heads
        self.rotary = rotary
        self.theta = theta
        if rotary and self.head_dim % 2 != 0:
            raise ValueError("rotary attention requires an even head dimension")
        self.query = nn.Linear(width, width, bias=False)
        self.key = nn.Linear(width, width, bias=False)
        self.value = nn.Linear(width, width, bias=False)
        self.output = nn.Linear(width, width, bias=False)

    def forward(self, values: Tensor) -> Tensor:
        if values.ndim != 3 or values.shape[-1] != self.width:
            raise ValueError("attention expects (batch, sequence, hidden) input")
        batch, length, _ = values.shape
        query = self.query(values).reshape(batch, length, self.heads, self.head_dim).transpose(1, 2)
        key = self.key(values).reshape(batch, length, self.heads, self.head_dim).transpose(1, 2)
        value = self.value(values).reshape(batch, length, self.heads, self.head_dim).transpose(1, 2)
        if self.rotary:
            angles = rotary_positions(length, self.head_dim, self.theta).to(values.dtype)
            angles = angles.view(1, 1, length, self.head_dim // 2)
            query = _rotate_half_pairs(query, angles)
            key = _rotate_half_pairs(key, angles)
        scores = torch.softmax(query @ key.transpose(-2, -1) / math.sqrt(self.head_dim), dim=-1)
        context = (scores @ value).transpose(1, 2).reshape(batch, length, self.width)
        return self.output(context)


class SwiGLU(nn.Module):
    """``W_d[SiLU(W_g x) * W_u x]`` with derived 256-aligned intermediate width."""

    def __init__(self, width: int, expansion: float) -> None:
        super().__init__()
        _check_positive_int(width, "hidden dimension")
        if not math.isfinite(expansion) or expansion <= 0:
            raise ValueError("feedforward expansion must be positive and finite")
        unaligned = round(2 * expansion * width / 3)
        intermediate = 256 * math.ceil(unaligned / 256)
        if intermediate <= 0:
            raise ValueError("derived intermediate width must be positive")
        self.intermediate = intermediate
        self.gate = nn.Linear(width, intermediate, bias=False)
        self.up = nn.Linear(width, intermediate, bias=False)
        self.down = nn.Linear(intermediate, width, bias=False)

    def forward(self, values: Tensor) -> Tensor:
        return self.down(torch.nn.functional.silu(self.gate(values)) * self.up(values))


class RecurrentBlock(nn.Module):
    """Attention then SwiGLU, each with a residual addition and non-affine RMS norm."""

    def __init__(
        self,
        width: int,
        heads: int,
        expansion: float,
        epsilon: float,
        *,
        rotary: bool,
        theta: float,
    ) -> None:
        super().__init__()
        self.epsilon = epsilon
        self.attention = MultiheadSelfAttention(width, heads, rotary=rotary, theta=theta)
        self.feedforward = SwiGLU(width, expansion)

    def forward(self, values: Tensor) -> Tensor:
        values = rms_normalize(values + self.attention(values), self.epsilon)
        return rms_normalize(values + self.feedforward(values), self.epsilon)


class HierarchicalRecurrence(nn.Module):
    """Coupled high/low recurrence: ``T`` low updates then one high update per cycle."""

    def __init__(
        self,
        *,
        width: int,
        high_cycles: int,
        low_cycles: int,
        high_blocks: int,
        low_blocks: int,
        heads: int,
        expansion: float,
        epsilon: float,
        positional: str,
        theta: float = 10000.0,
    ) -> None:
        super().__init__()
        _check_positive_int(width, "hidden dimension")
        _check_positive_int(high_cycles, "high-level cycles")
        _check_positive_int(low_cycles, "low-level cycles")
        _check_positive_int(high_blocks, "high-level blocks")
        _check_positive_int(low_blocks, "low-level blocks")
        _check_positive_int(heads, "attention heads")
        if positional not in {"rotary", "learned-absolute"}:
            raise ValueError("positional encoding must be 'rotary' or 'learned-absolute'")
        if positional == "learned-absolute" and theta != 10000.0:
            # A supplied RoPE base is an inactive setting for learned absolute encoding.
            raise ValueError(
                "RoPE frequency base is inactive for learned absolute positional encoding"
            )
        rotary = positional == "rotary"
        self.width = width
        self.high_cycles = high_cycles
        self.low_cycles = low_cycles
        self.epsilon = epsilon
        self.high = nn.ModuleList(
            RecurrentBlock(width, heads, expansion, epsilon, rotary=rotary, theta=theta)
            for _ in range(high_blocks)
        )
        self.low = nn.ModuleList(
            RecurrentBlock(width, heads, expansion, epsilon, rotary=rotary, theta=theta)
            for _ in range(low_blocks)
        )

    @staticmethod
    def _apply(blocks: nn.ModuleList, values: Tensor) -> Tensor:
        for block in blocks:
            values = block(values)
        return values

    def forward(
        self, embedded: Tensor, high_carry: Tensor, low_carry: Tensor
    ) -> tuple[Tensor, Tensor]:
        if embedded.shape != high_carry.shape or embedded.shape != low_carry.shape:
            raise ValueError(
                "embedded input and high/low carries must share shape and interpretation"
            )
        high, low = high_carry, low_carry
        for _ in range(self.high_cycles):
            for _ in range(self.low_cycles):
                low = self._apply(self.low, low + high + embedded)
            high = self._apply(self.high, high + low)
        return high, low

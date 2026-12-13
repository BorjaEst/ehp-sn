"""HRM-ACT model composition (``models.hrm-act``).

:class:`HrmActModel` composes the authoritative mechanisms rather than
re-deriving them:

* MC-10 ``HierarchicalRecurrence`` for the coupled high/low segment schedule;
* MC-11 ``bounded_halt_decision``, ``exploratory_minimum`` and
  ``reference_evaluation_budget`` for bounded halt/continue control.

The model owns token and prefix embeddings, the positional profile, the
persistent initialization buffers, the categorical and control heads, segment
coordination and the Stablemax supervision objective. It never interprets the
annotated mask as a route and never computes task metrics: MazeHard owns mask
interpretation (``tasks.mazehard``).

Selected scientific points realized here:

* Current-cycle low-state precedence,
  ``H_c = F_H(H_{c-1} + L_{c,T})``, matching MC-10 and the selected
  operational recurrence of ``models.hrm-act.formulation``.
* Only the final low and final high updates of a segment are differentiable;
  earlier updates execute under ``torch.no_grad`` and carried states are
  detached between segments (``models.hrm-act.learning`` "Credit assignment").
* High and low initialization vectors are persistent, randomly drawn buffers,
  not parameters, and are restored on reset rather than redrawn
  (``models.hrm-act.state-lifecycle`` "State initialization").

EHP implementation completions disclosed here (none attributed to the
published authors):

* The control head is the specified affine two-output map; ``segment``
  returns its scalar halt logit as ``u_halt - u_continue``. The mechanism's
  strict comparison ``u_halt > u_continue`` is preserved with a fixed zero
  continue baseline; no configurable threshold or shift is introduced.
* The learned absolute positional table is initialized to zeros (the task
  supplies no alternative initialization correspondence).
* The Stablemax negative-branch epsilon is a configuration setting because
  the source only states that a tiny epsilon is added.
* The continue-target lookahead value ``G_k^c`` is produced by the learning
  procedure (``models.hrm-act.learning`` "Adaptive computation objective");
  the objective accepts per-segment halt targets and applies the fixed
  half-weighted BCE coefficient.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

import torch
from numpy.random import Generator
from torch import Tensor, nn
from torch.nn import functional as F

from ehp_sn.mechanisms.control import (
    HaltDecision,
    bounded_halt_decision,
    exploratory_minimum,
    reference_evaluation_budget,
)
from ehp_sn.mechanisms.recurrence import HierarchicalRecurrence

from .configuration import HrmActConfig, HrmActConfigurationError

__all__ = [
    "HrmActCarry",
    "HrmActModel",
    "HrmActSolveResult",
    "stablemax_cross_entropy",
]

HaltTerm = Tensor | tuple[Tensor, Tensor]

_RECURRENCE = "mechanisms.recurrence.hierarchical-recurrence"
_CONTROL = "mechanisms.control.bounded-halting"
_LEARNING = "models.hrm-act.learning"
_LIFECYCLE = "models.hrm-act.state-lifecycle"
_SOLUTION = "models.hrm-act.architecture 'Solution prediction'"


@dataclass(frozen=True, slots=True)
class HrmActCarry:
    """Retained work state for one problem or batch of problems.

    ``high`` and ``low`` are full-sequence recurrent carries. ``segments`` is
    the number of committed segments and is not an environmental action clock.
    """

    high: Tensor
    low: Tensor
    segments: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.high, Tensor) or self.high.ndim != 3:
            raise ValueError(f"high carry must be a rank-3 tensor ({_LIFECYCLE})")
        if not isinstance(self.low, Tensor) or self.low.ndim != 3:
            raise ValueError(f"low carry must be a rank-3 tensor ({_LIFECYCLE})")
        if self.high.shape != self.low.shape:
            raise ValueError(f"high and low carries must share shape ({_RECURRENCE})")
        if (
            isinstance(self.segments, bool)
            or not isinstance(self.segments, int)
            or self.segments < 0
        ):
            raise ValueError(f"segments must be a nonnegative integer ({_LIFECYCLE})")


@dataclass(frozen=True, slots=True)
class HrmActSolveResult:
    """Per-segment outputs of one adaptive-computation solve.

    ``per_segment_logits`` holds one ``(batch, problem_length, vocabulary)``
    tensor per committed segment. Slots that halted retain their last
    committed logits in later segment tensors. ``halt_decisions`` is aligned
    with the slots that were still active at each segment.
    """

    per_segment_logits: tuple[Tensor, ...]
    halt_logits: tuple[Tensor, ...]
    halt_decisions: tuple[tuple[HaltDecision, ...], ...]
    segments_executed: int
    final_logits: Tensor
    carry: HrmActCarry


def stablemax_cross_entropy(
    logits: Tensor,
    targets: Tensor,
    *,
    epsilon: float | None,
    ignore_index: int = -100,
    reduction: str = "sum",
) -> Tensor:
    """Sequence loss under the Stablemax transformation.

    ``s(z) = z + 1`` for ``z >= 0`` and ``s(z) = 1 / (1 - z + epsilon)``
    otherwise; ``P_j(c) = s(z_jc) / sum_a s(z_ja)``. Each sample is normalized
    by its number of nonignored positions and samples are then reduced as
    declared (``models.hrm-act.learning`` "Solution prediction objective").
    """
    if epsilon is None:
        raise HrmActConfigurationError(
            f"Stablemax epsilon is a required objective coefficient ({_LEARNING})"
        )
    if not math.isfinite(float(epsilon)) or float(epsilon) <= 0:
        raise HrmActConfigurationError(
            f"Stablemax epsilon must be positive and finite ({_LEARNING})"
        )
    if reduction not in {"sum", "mean"}:
        raise HrmActConfigurationError(f"objective reduction must be 'sum' or 'mean' ({_LEARNING})")
    if not isinstance(logits, Tensor) or logits.ndim != 3:
        raise ValueError("logits must have shape (batch, problem_length, vocabulary)")
    if not torch.isfinite(logits).all():
        raise ValueError("logits must be finite")
    if not isinstance(targets, Tensor) or targets.shape != logits.shape[:2]:
        raise ValueError("targets must match the decoded problem positions")
    if targets.is_floating_point() or targets.dtype == torch.bool:
        raise ValueError("targets must be integer label indices")
    valid = targets != ignore_index
    if bool(((targets < 0) & valid).any()) or bool((targets >= logits.shape[-1]).any()):
        raise ValueError("target label indices lie outside the vocabulary")

    stable = torch.where(logits >= 0, logits + 1.0, 1.0 / (1.0 - logits + float(epsilon)))
    probabilities = stable / stable.sum(dim=-1, keepdim=True)
    tiny = torch.finfo(probabilities.dtype).tiny
    log_probabilities = torch.log(probabilities.clamp_min(tiny))
    safe_targets = torch.where(valid, targets, torch.zeros_like(targets))
    selected = log_probabilities.gather(-1, safe_targets.unsqueeze(-1)).squeeze(-1)
    counts = valid.sum(dim=1).clamp_min(1)
    per_sample = -(selected * valid).sum(dim=1) / counts
    if reduction == "mean":
        return per_sample.mean()
    return per_sample.sum()


def _apply_blocks(blocks: nn.ModuleList, values: Tensor) -> Tensor:
    for block in blocks:
        values = block(values)
    return values


def _binary_halt_loss(logit: Tensor, target: Tensor, reduction: str) -> Tensor:
    if not isinstance(logit, Tensor) or not isinstance(target, Tensor):
        raise ValueError("halt logits and targets must be tensors")
    if logit.shape != target.shape:
        raise ValueError("halt logits and targets must share shape")
    if not torch.isfinite(logit).all() or not torch.isfinite(target).all():
        raise ValueError("halt logits and targets must be finite")
    if bool(((target < 0) | (target > 1)).any()):
        raise ValueError("halt targets must be binary rewards in [0, 1]")
    return F.binary_cross_entropy_with_logits(logit, target.to(logit.dtype), reduction=reduction)


class HrmActModel(nn.Module):
    """HRM-ACT reference-baseline model for one :class:`HrmActConfig`."""

    def __init__(self, config: HrmActConfig) -> None:
        super().__init__()
        if not isinstance(config, HrmActConfig):
            raise TypeError("HrmActModel requires a validated HrmActConfig")
        self.config = config
        width = config.width

        self.token_embedding = nn.Embedding(config.vocabulary_size, width)
        self.prefix_embedding: nn.Parameter | None = None
        if config.prefix_length > 0:
            # Shared blank puzzle prefix, zero-initialized but trainable.
            self.prefix_embedding = nn.Parameter(torch.zeros(config.prefix_length, width))
        self.position_embedding: nn.Parameter | None = None
        if config.positional == "learned-absolute":
            self.position_embedding = nn.Parameter(
                torch.zeros(config.internal_sequence_length, width)
            )

        # Persistent non-learned initialization, target variance 1. Registered
        # as buffers so they are retained in checkpoints but absent from
        # model.parameters().
        self.high_initial: Tensor
        self.low_initial: Tensor
        self.register_buffer("high_initial", torch.randn(width))
        self.register_buffer("low_initial", torch.randn(width))

        recurrence_theta = config.theta if config.theta is not None else 10000.0
        self.recurrence = HierarchicalRecurrence(
            width=width,
            high_cycles=config.high_cycles,
            low_cycles=config.low_cycles,
            high_blocks=config.high_blocks,
            low_blocks=config.low_blocks,
            heads=config.heads,
            expansion=config.expansion,
            epsilon=config.rms_epsilon,
            positional=config.positional,
            theta=recurrence_theta,
        )

        self.categorical_head = nn.Linear(width, config.vocabulary_size, bias=False)
        self.halt_head = nn.Linear(width, 2)
        nn.init.zeros_(self.halt_head.weight)
        nn.init.constant_(self.halt_head.bias, -5.0)

    # lifecycle

    def reset_carry(self, batch_size: int) -> HrmActCarry:
        """Initialize carries from the persistent buffers for new problems.

        Buffers are broadcast across every internal position, including the
        shared prefix, and are restored rather than redrawn. Continuing
        problems keep their carried state and do not call this method
        (``models.hrm-act.state-lifecycle`` "State retention and reset").
        """
        if isinstance(batch_size, bool) or not isinstance(batch_size, int) or batch_size < 1:
            raise ValueError("batch_size must be a positive integer")
        extent = self.config.internal_sequence_length
        width = self.config.width
        high = self.high_initial.view(1, 1, width).expand(batch_size, extent, width).clone()
        low = self.low_initial.view(1, 1, width).expand(batch_size, extent, width).clone()
        return HrmActCarry(high=high, low=low, segments=0)

    # input representation

    def _embed(self, input_ids: Tensor) -> Tensor:
        tokens = self.token_embedding(input_ids)
        if self.prefix_embedding is not None:
            prefix = self.prefix_embedding.unsqueeze(0).expand(input_ids.shape[0], -1, -1)
            embedded = torch.cat((prefix, tokens), dim=1)
        else:
            embedded = tokens
        width = self.config.width
        if self.config.positional == "rotary":
            return embedded * math.sqrt(width)
        if self.position_embedding is None:
            raise RuntimeError("learned absolute positions require a positional table")
        return embedded * math.sqrt(width / 2) + self.position_embedding.unsqueeze(0)

    # recurrent segment

    def _run_segment(self, embedded: Tensor, high: Tensor, low: Tensor) -> tuple[Tensor, Tensor]:
        """Run one segment, recording gradients only through the final pair."""
        recurrence = self.recurrence
        high_cycles, low_cycles = self.config.high_cycles, self.config.low_cycles
        with torch.no_grad():
            for cycle in range(high_cycles):
                for step in range(low_cycles):
                    if cycle == high_cycles - 1 and step == low_cycles - 1:
                        break
                    low = _apply_blocks(recurrence.low, low + high + embedded)
                if cycle < high_cycles - 1:
                    high = _apply_blocks(recurrence.high, high + low)
        low = _apply_blocks(recurrence.low, low + high + embedded)
        high = _apply_blocks(recurrence.high, high + low)
        return high, low

    def segment(
        self,
        input_ids: Tensor,
        carry: HrmActCarry,
        *,
        training: bool,
        rng: Generator | None = None,
    ) -> tuple[Tensor, Tensor, HrmActCarry]:
        """Run one complete ``N``-cycle reasoning segment.

        Returns the decoded problem-token logits, the scalar halt logit and the
        advanced carry. The segment keeps current-cycle low-state precedence
        ``H_c = F_H(H_{c-1} + L_{c,T})``. Targets are never accepted as input.
        """
        self._require_training_rng(training, rng)
        self._validate_input_ids(input_ids)
        self._validate_carry(carry, input_ids.shape[0])
        embedded = self._embed(input_ids)
        high, low = self._run_segment(embedded, carry.high, carry.low)
        logits = self.categorical_head(high[:, self.config.prefix_length :, :])
        halt_pair = self.halt_head(high[:, 0, :])
        halt_logit = halt_pair[:, 0] - halt_pair[:, 1]
        return logits, halt_logit, HrmActCarry(high=high, low=low, segments=carry.segments + 1)

    # adaptive computation

    def solve(
        self,
        input_ids: Tensor,
        *,
        training: bool,
        rng: Generator | None = None,
        max_segments: int | None = None,
    ) -> HrmActSolveResult:
        """Coordinate reasoning segments under bounded halt/continue control.

        Training uses the exploratory minimum and the strict MC-11 comparison.
        Reference evaluation bypasses learned early halting and exploration and
        executes exactly the configured maximum-budget range. The segment
        budget bounds reasoning segments independently of the cycle count.
        """
        self._require_training_rng(training, rng)
        self._validate_input_ids(input_ids)
        if max_segments is None:
            budget = self.config.max_segments
        elif (
            isinstance(max_segments, bool) or not isinstance(max_segments, int) or max_segments < 1
        ):
            raise ValueError("max_segments must be a positive integer")
        else:
            budget = max_segments
        if budget > self.config.max_segments:
            raise ValueError(
                "max_segments exceeds the configured maximum segment budget "
                f"({_CONTROL} 'Computation bounds')"
            )

        batch = input_ids.shape[0]
        carry = self.reset_carry(batch)
        active = [True] * batch
        minima = [1] * batch
        if training and self.config.exploration > 0 and budget >= 2:
            assert rng is not None
            minima = [
                exploratory_minimum(budget, self.config.exploration, rng) for _ in range(batch)
            ]

        continue_baseline = 0.0
        final_logits = torch.zeros(
            batch,
            self.config.sequence_length,
            self.config.vocabulary_size,
            device=input_ids.device,
        )
        per_segment_logits: list[Tensor] = []
        per_segment_halt: list[Tensor] = []
        decision_records: list[tuple[HaltDecision, ...]] = []
        executed = 0
        segments = range(1, budget + 1) if training else reference_evaluation_budget(budget)

        for segment in segments:
            if training and not any(active):
                break
            index = [slot for slot in range(batch) if active[slot]]
            index_tensor = torch.tensor(index, dtype=torch.long, device=input_ids.device)
            sub_carry = HrmActCarry(
                high=carry.high[index_tensor],
                low=carry.low[index_tensor],
                segments=carry.segments,
            )
            logits, halt_logit, new_sub_carry = self.segment(
                input_ids[index_tensor], sub_carry, training=training, rng=rng
            )
            executed = segment

            high = carry.high.index_copy(0, index_tensor, new_sub_carry.high)
            low = carry.low.index_copy(0, index_tensor, new_sub_carry.low)
            if training:
                high, low = high.detach(), low.detach()
            carry = HrmActCarry(high=high, low=low, segments=segment)

            segment_logits = final_logits.detach().index_copy(0, index_tensor, logits)
            final_logits = segment_logits
            per_segment_logits.append(segment_logits)

            segment_halt = torch.zeros(
                batch, dtype=halt_logit.dtype, device=halt_logit.device
            ).index_copy(0, index_tensor, halt_logit)
            per_segment_halt.append(segment_halt)

            decisions: list[HaltDecision] = []
            for position, slot in enumerate(index):
                if training:
                    decision = bounded_halt_decision(
                        halt_logit[position],
                        continue_baseline,
                        segment=segment,
                        max_segments=budget,
                        minimum_segments=minima[slot],
                    )
                    if decision.halt:
                        active[slot] = False
                elif segment >= budget:
                    decision = HaltDecision(True, "maximum", segment)
                else:
                    decision = HaltDecision(False, "continue", segment)
                decisions.append(decision)
            decision_records.append(tuple(decisions))

        return HrmActSolveResult(
            per_segment_logits=tuple(per_segment_logits),
            halt_logits=tuple(per_segment_halt),
            halt_decisions=tuple(decision_records),
            segments_executed=executed,
            final_logits=final_logits,
            carry=carry,
        )

    # learning objective

    def objective(
        self,
        per_segment_logits: Sequence[Tensor],
        targets: Tensor,
        halt_logits: Sequence[HaltTerm],
        halt_targets: Sequence[HaltTerm],
    ) -> Tensor:
        """Stablemax deep supervision plus the half-weighted halt/continue loss.

        Each committed segment contributes its own sequence loss and its own
        control loss. A halt term may be a scalar halt logit or a
        ``(halt, continue)`` pair; the pair form realizes both
        ``BCEWithLogits(u_k^h, C_k^ref)`` and ``BCEWithLogits(u_k^c, G_k^c)``
        with the fixed half weighting (``models.hrm-act.learning``).
        """
        if not per_segment_logits:
            raise ValueError("deep supervision requires at least one committed segment")
        if len(halt_logits) != len(per_segment_logits):
            raise ValueError("one halt logit entry is required per committed segment")
        if len(halt_targets) != len(per_segment_logits):
            raise ValueError("one halt target entry is required per committed segment")
        shape = per_segment_logits[0].shape
        reference = per_segment_logits[0]
        sequence_loss = torch.zeros((), dtype=reference.dtype, device=reference.device)
        for logits in per_segment_logits:
            if logits.shape != shape:
                raise ValueError("per-segment logits must share shape")
            sequence_loss = sequence_loss + stablemax_cross_entropy(
                logits,
                targets,
                epsilon=self.config.stablemax_epsilon,
                ignore_index=self.config.ignore_index,
                reduction=self.config.objective_reduction,
            )

        halt_loss = torch.zeros((), dtype=reference.dtype, device=reference.device)
        for logits, target in zip(halt_logits, halt_targets, strict=True):
            if isinstance(logits, tuple):
                if not isinstance(target, tuple) or len(logits) != len(target):
                    raise ValueError("halt logit and target pairs must align")
                for halt_logit, halt_target in zip(logits, target, strict=True):
                    halt_loss = halt_loss + _binary_halt_loss(
                        halt_logit, halt_target, self.config.objective_reduction
                    )
            else:
                if isinstance(target, tuple):
                    raise ValueError("halt logit and target pairs must align")
                halt_loss = halt_loss + _binary_halt_loss(
                    logits, target, self.config.objective_reduction
                )
        return sequence_loss + self.config.halt_loss_weight * halt_loss

    # validation

    def _require_training_rng(self, training: bool, rng: Generator | None) -> None:
        if training and self.config.exploration > 0 and rng is None:
            raise ValueError(
                "training=True with exploration > 0 requires an explicit rng; "
                f"clock-based seeding is not permitted ({_CONTROL} 'Training-time exploration')"
            )
        if rng is not None and not isinstance(rng, Generator):
            raise TypeError(
                "rng must be a numpy.random.Generator: the bounded-halting "
                "mechanism owns exploration sampling and is numpy-based "
                f"({_CONTROL} 'Training-time exploration')"
            )

    def _validate_input_ids(self, input_ids: Tensor) -> None:
        if not isinstance(input_ids, Tensor) or input_ids.ndim != 2:
            raise ValueError("input_ids must have shape (batch, sequence_length)")
        if torch.is_floating_point(input_ids) or input_ids.dtype == torch.bool:
            raise ValueError("input_ids must be integer token indices")
        if input_ids.shape[0] < 1 or input_ids.shape[1] != self.config.sequence_length:
            raise ValueError(
                f"input_ids must cover exactly the configured problem length ({_SOLUTION})"
            )
        if bool((input_ids < 0).any()) or bool((input_ids >= self.config.vocabulary_size).any()):
            raise ValueError("input token indices lie outside the configured vocabulary")

    def _validate_carry(self, carry: HrmActCarry, batch_size: int) -> None:
        if not isinstance(carry, HrmActCarry):
            raise TypeError("carry must be an HrmActCarry")
        expected = (batch_size, self.config.internal_sequence_length, self.config.width)
        if carry.high.shape != expected or carry.low.shape != expected:
            raise ValueError(
                f"carry must have shape {expected} including the shared prefix ({_RECURRENCE})"
            )

"""TEM state and lifecycle (``models.tem.state-lifecycle``).

:class:`TemState` holds the state categories declared by the state-lifecycle
contract: environmental memories, filtered sensory history, structural and
conjunctive carry, the source-window index and the optimizer-update counter.
Learned parameters are *not* held here; only the learned structural prior used
by environment initialisation and reset is retained as construction context.

Structural and conjunctive carry use a per-stream tuple representation: entry
``f`` has the declared width of stream ``f`` (``d_g^f`` and ``d_phase^f * d_c``
respectively), so no padding is introduced.

Three boundaries that must not be conflated:

* truncation preserves forward values, ends the preceding gradient history and
  applies the declared window-boundary memory clipping once;
* environment reset clears environmental state and re-establishes the learned
  prior while retaining parameters;
* parameter reset reinitializes learned parameters only.

``source_window_index`` advances for every processed window (including
non-training windows); ``optimizer_update`` advances only on a committed
authorized optimizer application (:mod:`models.tem.learning` "Parameter-update
coordination").
"""

from __future__ import annotations

import math
from collections.abc import Callable, Iterable, Sequence
from dataclasses import dataclass, field

import torch
from torch import Tensor, nn

from ehp_sn.mechanisms.memory.associative import preservation_check

from .configuration import TemConfig

__all__ = [
    "TemState",
    "assert_preserving",
    "effective_memory_coefficients",
]


def _checked_index(name: str, value: object) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise ValueError(f"{name} must be a nonnegative integer")
    return value


def _prior_tensors(config: TemConfig, prior: Tensor | Sequence[Tensor]) -> tuple[Tensor, ...]:
    """Split a learned structural prior into per-stream tensors."""
    if isinstance(prior, Tensor):
        if prior.ndim != 1 or prior.shape[0] != config.total_structural:
            raise ValueError(
                "prior_structural must be a vector of length "
                f"total_structural ({config.total_structural})"
            )
        return tuple(torch.split(prior, [stream.d_g for stream in config.streams]))
    tensors = tuple(prior)
    if len(tensors) != len(config.streams):
        raise ValueError(
            f"prior_structural must supply {len(config.streams)} per-stream tensors, "
            f"got {len(tensors)}"
        )
    for index, (tensor, stream) in enumerate(zip(tensors, config.streams, strict=True)):
        if not isinstance(tensor, Tensor) or tensor.shape != (stream.d_g,):
            raise ValueError(f"prior_structural[{index}] must have shape ({stream.d_g},)")
    return tensors


def _zero_memory(config: TemConfig, reference: Tensor) -> Tensor:
    total = config.total_conjunctive
    return torch.zeros(total, total, dtype=reference.dtype, device=reference.device)


@dataclass(slots=True)
class TemState:
    """Declared TEM state categories for one environment.

    ``structural`` and ``conjunctive`` are per-stream tuples: ``structural[f]``
    has width ``d_g^f`` and ``conjunctive[f]`` has width ``d_phase^f * d_c``.
    ``config`` and ``prior_structural`` are construction context, not state
    categories: they let :meth:`reset_environment` re-establish the learned
    prior without the state class encoding observations.
    """

    generative_memory: Tensor
    inference_memory: Tensor | None
    filtered_history: Tensor
    structural: tuple[Tensor, ...]
    conjunctive: tuple[Tensor, ...]
    source_window_index: int = 0
    optimizer_update: int = 0
    config: TemConfig | None = field(default=None, repr=False, compare=False)
    prior_structural: tuple[Tensor, ...] | None = field(default=None, repr=False, compare=False)

    def __post_init__(self) -> None:
        self.source_window_index = _checked_index("source_window_index", self.source_window_index)
        self.optimizer_update = _checked_index("optimizer_update", self.optimizer_update)
        self._validate_shapes()

    def _validate_shapes(self) -> None:
        config = self.config
        if config is None:
            return
        total = config.total_conjunctive
        if self.generative_memory.shape != (total, total):
            raise ValueError(
                f"generative_memory must have shape ({total}, {total}), "
                f"got {tuple(self.generative_memory.shape)}"
            )
        if config.correction_enabled:
            if self.inference_memory is None or self.inference_memory.shape != (total, total):
                raise ValueError(
                    "inference_memory is required with correction enabled and must have "
                    f"shape ({total}, {total})"
                )
        elif self.inference_memory is not None:
            raise ValueError("inference_memory must be None when correction is disabled")
        stream_count = len(config.streams)
        if self.filtered_history.shape != (stream_count, config.d_c):
            raise ValueError(
                f"filtered_history must have shape ({stream_count}, {config.d_c}), "
                f"got {tuple(self.filtered_history.shape)}"
            )
        if len(self.structural) != stream_count:
            raise ValueError(f"structural must supply {stream_count} per-stream tensors")
        for index, (tensor, stream) in enumerate(zip(self.structural, config.streams, strict=True)):
            if tensor.shape != (stream.d_g,):
                raise ValueError(
                    f"structural[{index}] must have shape ({stream.d_g},), "
                    f"got {tuple(tensor.shape)}"
                )
        if len(self.conjunctive) != stream_count:
            raise ValueError(f"conjunctive must supply {stream_count} per-stream tensors")
        for index, (tensor, width) in enumerate(
            zip(self.conjunctive, config.conjunctive_widths, strict=True)
        ):
            if tensor.shape != (width,):
                raise ValueError(
                    f"conjunctive[{index}] must have shape ({width},), got {tuple(tensor.shape)}"
                )

    @classmethod
    def initialise_environment(
        cls,
        config: TemConfig,
        prior_structural: Tensor | Sequence[Tensor],
        assimilate: Callable[[TemState], object] | None = None,
    ) -> TemState:
        """Initialise a new environment without inventing movement.

        Per ``models.tem.state-lifecycle`` "State initialization", the learned
        prior supplies the initial structural state, both environmental
        memories and the filtered sensory history are cleared, and the initial
        observation is then assimilated. Assimilation is caller-supplied so the
        model, not this class, owns encoding. The callback must return ``None``:
        initialisation never scores a next-observation prediction, and a
        returned prediction (or loss) is rejected.
        """
        prior = _prior_tensors(config, prior_structural)
        reference = prior[0]
        state = cls(
            generative_memory=_zero_memory(config, reference),
            inference_memory=_zero_memory(config, reference) if config.correction_enabled else None,
            filtered_history=torch.zeros(
                len(config.streams), config.d_c, dtype=reference.dtype, device=reference.device
            ),
            structural=tuple(tensor.clone() for tensor in prior),
            conjunctive=tuple(
                torch.zeros(width, dtype=reference.dtype, device=reference.device)
                for width in config.conjunctive_widths
            ),
            config=config,
            prior_structural=prior,
        )
        if assimilate is not None:
            outcome = assimilate(state)
            if outcome is not None:
                raise ValueError(
                    "initialisation must not score a next-observation prediction; "
                    "the assimilation callback must return None"
                )
            state._validate_shapes()
        return state

    def truncate(self) -> None:
        """Detach carry at the truncated-BPTT boundary and consolidate memory.

        Per ``models.tem.state-lifecycle`` "Gradient history" and "State
        retention and reset", truncation preserves forward values and ends the
        preceding gradient history; it is not an environment reset. Per
        ``models.tem.learning`` "Memory consolidation", the accumulated
        within-window memory is consolidated here: the configured bound is
        applied once to the carried matrices, not at every environmental step.
        The source-window index advances by one for the processed window.
        """
        self.generative_memory = self.generative_memory.detach()
        if self.inference_memory is not None:
            self.inference_memory = self.inference_memory.detach()
        self._apply_boundary_clip()
        self.filtered_history = self.filtered_history.detach()
        self.structural = tuple(tensor.detach() for tensor in self.structural)
        self.conjunctive = tuple(tensor.detach() for tensor in self.conjunctive)
        self.source_window_index += 1

    def _apply_boundary_clip(self) -> None:
        """Clip carried memories once at the window boundary.

        The reference profile selects window-boundary clipping; stepwise
        clipping is a different (nonlinear) formulation and is not applied.
        """
        config = self.config
        if config is None or config.memory_clip_bounds is None:
            return
        lower, upper = config.memory_clip_bounds
        self.generative_memory = torch.clamp(self.generative_memory, lower, upper)
        if self.inference_memory is not None:
            self.inference_memory = torch.clamp(self.inference_memory, lower, upper)

    def reset_environment(self) -> None:
        """Clear environmental state and re-establish the learned prior.

        Per ``models.tem.state-lifecycle`` "State retention and reset", an
        environment reset clears memories and filtered history, reuses the
        learned prior and retains parameters. Training-progression counters are
        not environmental state and are left unchanged.
        """
        config = self.config
        prior = self.prior_structural
        if config is None or prior is None:
            raise ValueError(
                "environment reset requires the lifecycle context supplied by "
                "initialise_environment"
            )
        reference = prior[0]
        self.generative_memory = _zero_memory(config, reference)
        self.inference_memory = (
            _zero_memory(config, reference) if config.correction_enabled else None
        )
        self.filtered_history = torch.zeros(
            len(config.streams), config.d_c, dtype=reference.dtype, device=reference.device
        )
        # Re-establish the current learned prior; an environment boundary does
        # not carry gradient history from the preceding environment.
        self.structural = tuple(tensor.detach().clone() for tensor in prior)
        self.conjunctive = tuple(
            torch.zeros(width, dtype=reference.dtype, device=reference.device)
            for width in config.conjunctive_widths
        )

    def reset_parameters(self, params: nn.Module | Iterable[Tensor]) -> None:
        """Reinitialize learned parameters through a distinct, explicit call.

        Per ``models.tem.state-lifecycle`` "State retention and reset", an
        environment reset is not a parameter reset. Parameters supply no state
        in this object; this operation touches only the supplied parameters.
        Modules are reset through their declared ``reset_parameters``
        initializers. Bare parameter iterables carry no declared initializer
        and are zeroed; pass the owning module when declared initialization
        matters.
        """
        if isinstance(params, nn.Module):
            base_reset = getattr(nn.Module, "reset_parameters", None)
            for module in params.modules():
                reset = getattr(module, "reset_parameters", None)
                if reset is None or getattr(type(module), "reset_parameters", None) is base_reset:
                    continue
                reset()
            return
        for parameter in params:
            if not isinstance(parameter, Tensor):
                raise TypeError("reset_parameters expects an nn.Module or a tensor iterable")
            with torch.no_grad():
                parameter.zero_()

    def advance_optimizer(self) -> None:
        """Advance ``optimizer_update`` on a committed authorized update.

        Per ``models.tem.state-lifecycle`` "Temporal computation protocol", the
        optimizer index advances only on a committed optimizer application; the
        learning procedure calls this after the update commits.
        """
        self.optimizer_update += 1

    def preserve(self, factors_pending: Tensor | None = None) -> Tensor:
        """Return preserved generative memory or raise for a content change.

        Per ``models.tem.learning`` "Memory consolidation" and
        ``docs/specs/mechanisms/memory/foundations.md`` "Memory preservation",
        acquisition, forgetting, pending-factor consolidation and
        content-changing boundary clipping are all prohibited. Zero
        remembering alone is insufficient because retention-times-memory is
        still a write.

        The preservation phase covers both environmental memories: the
        generative memory is returned and the sensory-inference memory, when
        enabled, is left unchanged. Neither may be written under this phase.
        """
        assert_preserving(1.0, 0.0, None, factors_pending)
        return self.generative_memory


_UNSET = object()


def assert_preserving(
    effective_retention: float,
    effective_remembering: float,
    clip_bounds: tuple[float, float] | None | object = _UNSET,
    factors_pending: Tensor | None | object = _UNSET,
) -> None:
    """Reject any operation that would change retained memory content.

    Per ``models.tem.learning`` "Memory consolidation", a preservation phase
    prohibits acquisition, forgetting and consolidation that would modify
    retained content, including pending factors or boundary clipping. Zero
    remembering alone is insufficient: the caller must also declare explicitly
    that boundary clipping is disabled and that no factors are pending.
    """
    if not math.isfinite(effective_retention) or not 0.0 <= effective_retention <= 1.0:
        raise ValueError("effective retention must be finite and in [0, 1]")
    if not math.isfinite(effective_remembering) or effective_remembering < 0.0:
        raise ValueError("effective remembering must be finite and nonnegative")
    if effective_retention != 1.0:
        raise ValueError(
            "zero remembering alone is insufficient because retention-times-memory "
            "remains a write (models.tem.state-lifecycle)"
        )
    if effective_remembering != 0.0:
        raise ValueError(
            "preservation prohibits acquisition (nonzero remembering); "
            "see models.tem.learning 'Memory consolidation'"
        )
    if clip_bounds is _UNSET or factors_pending is _UNSET:
        raise ValueError(
            "zero remembering alone is insufficient: preservation must explicitly "
            "declare that boundary clipping is disabled and that no factors are pending "
            "(models.tem.learning 'Memory consolidation')"
        )
    if factors_pending is not None:
        raise ValueError(
            "preservation prohibits consolidating pending associative factors "
            "(models.tem.learning 'Memory consolidation')"
        )
    if clip_bounds is not None:
        raise ValueError(
            "preservation prohibits content-changing boundary clipping, even with unit "
            "retention and zero remembering (models.tem.learning 'Memory consolidation')"
        )
    if not preservation_check(effective_retention, effective_remembering, clip_bounds=None):
        raise ValueError(
            "preservation requires unit retention, zero remembering and no clipping "
            "(mechanisms.memory.foundations 'Memory preservation')"
        )


def effective_memory_coefficients(
    config: TemConfig,
    u: int,
    retention_ramp_length: int | None = None,
    remembering_ramp_length: int | None = None,
) -> tuple[float, float]:
    """Return effective ``(lambda_t, eta_t)`` under the declared coefficient policy.

    Implements ``models.tem.learning`` "Model-owned coefficient selection":
    ``c(u) = c_base * min((u + 1) / R_c, 1)`` for each of retention and
    remembering. ``u`` is the declared training-progress index: TF1 uses source
    windows and TF2 uses optimizer updates; it is not the environmental
    movement counter. A ``None`` ramp length selects the constant policy and
    returns the base targets. Ramps are owned by the learning procedure; this
    helper applies the declared schedule only.
    """
    if isinstance(u, bool) or not isinstance(u, int) or u < 0:
        raise ValueError("u must be a nonnegative integer training-progress index")

    def _effective(base: float, ramp_length: int | None, name: str) -> float:
        if ramp_length is None:
            return base
        if isinstance(ramp_length, bool) or not isinstance(ramp_length, int) or ramp_length < 1:
            raise ValueError(f"{name} must be a positive integer ramp length")
        return base * min((u + 1) / ramp_length, 1.0)

    return (
        _effective(config.memory_retention_target, retention_ramp_length, "retention_ramp_length"),
        _effective(
            config.memory_remembering_target,
            remembering_ramp_length,
            "remembering_ramp_length",
        ),
    )

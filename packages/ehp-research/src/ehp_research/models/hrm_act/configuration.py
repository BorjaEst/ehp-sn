"""HRM-ACT configuration contract (``models.hrm-act.configuration``).

Every setting is required except the RoPE base, which is active only for the
rotary profile and rejected when supplied for learned absolute positions.
Missing, unknown, nonfinite, out-of-range or inactive values raise
:class:`HrmActConfigurationError` rather than being defaulted or clamped.

The effective precision is fixed to the EHP selected execution baseline FP32.
BF16 is rejected because reference-precision execution requires the
procedure-specific qualification (``models.hrm-act.configuration``
"Configuration compatibility").
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, fields
from typing import Any, Final

__all__ = [
    "HrmActConfig",
    "HrmActConfigurationError",
    "hrm_act_reference",
]

_CONFIGURATION: Final = "models.hrm-act.configuration"
_POSITIONAL_PROFILES: Final = frozenset({"rotary", "learned-absolute"})
_SUPERVISION_SCHEMES: Final = frozenset({"stablemax"})
_REDUCTIONS: Final = frozenset({"sum", "mean"})
_HALT_LOSS_WEIGHT: Final = 0.5


class HrmActConfigurationError(ValueError):
    """An HRM-ACT setting is missing, inactive, inadmissible or incompatible."""


def _checked_int(name: str, value: object, *, minimum: int = 1) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise HrmActConfigurationError(f"{name} must be an integer >= {minimum} ({_CONFIGURATION})")
    if value < minimum:
        raise HrmActConfigurationError(f"{name} must be an integer >= {minimum} ({_CONFIGURATION})")
    return value


def _checked_float(
    name: str,
    value: object,
    *,
    minimum: float | None = None,
    strictly_above: bool = False,
    at_most: float | None = None,
    strictly_below: float | None = None,
) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise HrmActConfigurationError(f"{name} must be a finite real number ({_CONFIGURATION})")
    result = float(value)
    if not math.isfinite(result):
        raise HrmActConfigurationError(f"{name} must be finite ({_CONFIGURATION})")
    if minimum is not None:
        if strictly_above and result <= minimum:
            raise HrmActConfigurationError(
                f"{name} must be greater than {minimum} ({_CONFIGURATION})"
            )
        if not strictly_above and result < minimum:
            raise HrmActConfigurationError(f"{name} must be >= {minimum} ({_CONFIGURATION})")
    if at_most is not None and result > at_most:
        raise HrmActConfigurationError(f"{name} must be <= {at_most} ({_CONFIGURATION})")
    if strictly_below is not None and result >= strictly_below:
        raise HrmActConfigurationError(
            f"{name} must be less than {strictly_below} ({_CONFIGURATION})"
        )
    return result


@dataclass(frozen=True, slots=True)
class HrmActConfig:
    """Complete effective configuration for one composed HRM-ACT invocation.

    The dataclass declares no defaults for structural settings so a caller
    cannot silently rely on an implicit numerical value. ``theta`` defaults to
    ``None`` because it is an inactive setting for learned absolute positions.
    """

    vocabulary_size: int
    sequence_length: int
    prefix_length: int
    width: int
    high_cycles: int
    low_cycles: int
    high_blocks: int
    low_blocks: int
    heads: int
    expansion: float
    rms_epsilon: float
    positional: str
    max_segments: int
    exploration: float
    supervision: str
    stablemax_epsilon: float
    halt_loss_weight: float
    precision: str
    ignore_index: int
    objective_reduction: str
    theta: float | None = None

    def __post_init__(self) -> None:
        self.validate()

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, object]) -> HrmActConfig:
        """Construct from a mapping, rejecting missing and unknown keys."""
        if not isinstance(mapping, Mapping):
            raise HrmActConfigurationError(
                f"HRM-ACT configuration requires a mapping ({_CONFIGURATION})"
            )
        known = {field.name for field in fields(cls)}
        supplied = set(mapping)
        unknown = sorted(supplied - known)
        if unknown:
            raise HrmActConfigurationError(
                "unknown HRM-ACT configuration keys: " + ", ".join(unknown) + f" ({_CONFIGURATION})"
            )
        missing = sorted(known - supplied - {"theta"})
        if missing:
            raise HrmActConfigurationError(
                "missing required HRM-ACT configuration settings: "
                + ", ".join(missing)
                + f" ({_CONFIGURATION})"
            )
        values: dict[str, Any] = dict(mapping)
        return cls(**values)

    def validate(self) -> None:
        """Validate the complete configuration; raise on the first violation."""
        _checked_int("vocabulary_size", self.vocabulary_size)
        _checked_int("sequence_length", self.sequence_length)
        _checked_int("prefix_length", self.prefix_length, minimum=0)
        _checked_int("width", self.width)
        _checked_int("high_cycles", self.high_cycles)
        _checked_int("low_cycles", self.low_cycles)
        _checked_int("high_blocks", self.high_blocks)
        _checked_int("low_blocks", self.low_blocks)
        _checked_int("heads", self.heads)
        _checked_int("max_segments", self.max_segments)
        expansion = _checked_float("expansion", self.expansion, minimum=0.0, strictly_above=True)
        _checked_float("rms_epsilon", self.rms_epsilon, minimum=0.0, strictly_above=True)
        _checked_float(
            "stablemax_epsilon", self.stablemax_epsilon, minimum=0.0, strictly_above=True
        )
        self._validate_positional()
        if self.heads > self.width or self.width % self.heads != 0:
            raise HrmActConfigurationError(
                f"heads must divide width ({_CONFIGURATION} 'Hierarchical architecture parameters')"
            )
        if round(2 * expansion * self.width / 3) <= 0:
            raise HrmActConfigurationError(
                f"expansion derives a nonpositive feedforward width ({_CONFIGURATION})"
            )
        _checked_float("exploration", self.exploration, minimum=0.0, at_most=1.0)
        self._validate_supervision()
        self._validate_precision()
        self._validate_objective()

    def _validate_positional(self) -> None:
        if self.positional not in _POSITIONAL_PROFILES:
            raise HrmActConfigurationError(
                f"positional must be one of {sorted(_POSITIONAL_PROFILES)} ({_CONFIGURATION})"
            )
        head_width = self.width // self.heads if self.heads > 0 else self.width
        if self.positional == "rotary":
            if self.theta is None:
                raise HrmActConfigurationError(
                    "theta is required for rotary positional encoding "
                    f"({_CONFIGURATION} 'Input representation parameters')"
                )
            _checked_float("theta", self.theta, minimum=0.0, strictly_above=True)
            if head_width % 2 != 0:
                raise HrmActConfigurationError(
                    "rotary positional encoding requires an even attention head width "
                    f"({_CONFIGURATION} 'Hierarchical architecture parameters')"
                )
        elif self.theta is not None:
            raise HrmActConfigurationError(
                "theta is inactive for learned absolute positional encoding "
                f"({_CONFIGURATION} 'Configuration compatibility')"
            )

    def _validate_supervision(self) -> None:
        if self.supervision not in _SUPERVISION_SCHEMES:
            raise HrmActConfigurationError(
                "supervision must be the released stablemax scheme; alternatives require "
                f"separate qualification ({_CONFIGURATION} 'Learning parameters')"
            )

    def _validate_precision(self) -> None:
        if self.precision == "fp32":
            return
        if self.precision == "bf16":
            raise HrmActConfigurationError(
                "bf16 is rejected: reference-precision execution requires separate "
                f"qualification and the selected execution baseline is fp32 ({_CONFIGURATION} "
                "'Configuration compatibility')"
            )
        raise HrmActConfigurationError(
            f"precision must be 'fp32' ({_CONFIGURATION} 'Configuration compatibility')"
        )

    def _validate_objective(self) -> None:
        if (
            isinstance(self.halt_loss_weight, bool)
            or not isinstance(self.halt_loss_weight, (int, float))
            or not math.isfinite(float(self.halt_loss_weight))
            or float(self.halt_loss_weight) != _HALT_LOSS_WEIGHT
        ):
            raise HrmActConfigurationError(
                "halt_loss_weight is the fixed half-weighted halt/continue coefficient "
                f"({_CONFIGURATION} 'Learning parameters')"
            )
        if self.objective_reduction not in _REDUCTIONS:
            raise HrmActConfigurationError(
                f"objective_reduction must be one of {sorted(_REDUCTIONS)} ({_CONFIGURATION})"
            )
        if (
            isinstance(self.ignore_index, bool)
            or not isinstance(self.ignore_index, int)
            or self.ignore_index >= 0
        ):
            raise HrmActConfigurationError(
                f"ignore_index must be a negative integer ({_CONFIGURATION})"
            )

    @property
    def internal_sequence_length(self) -> int:
        """Complete internal extent including the shared prefix (``s = l + l_prefix``)."""
        return self.sequence_length + self.prefix_length

    @property
    def attention_head_width(self) -> int:
        """Derived ``d_h = d / h``."""
        return self.width // self.heads

    @property
    def feedforward_intermediate_width(self) -> int:
        """Derived 256-aligned SwiGLU width (``m`` in MC-10)."""
        unaligned = round(2 * self.expansion * self.width / 3)
        return 256 * math.ceil(unaligned / 256)

    def as_effective_settings(self) -> dict[str, object]:
        """Return effective settings, derived quantities and their origins."""
        settings: dict[str, object] = {
            "vocabulary_size": self.vocabulary_size,
            "sequence_length": self.sequence_length,
            "prefix_length": self.prefix_length,
            "width": self.width,
            "high_cycles": self.high_cycles,
            "low_cycles": self.low_cycles,
            "high_blocks": self.high_blocks,
            "low_blocks": self.low_blocks,
            "heads": self.heads,
            "expansion": self.expansion,
            "rms_epsilon": self.rms_epsilon,
            "positional": self.positional,
            "theta": self.theta,
            "max_segments": self.max_segments,
            "exploration": self.exploration,
            "supervision": self.supervision,
            "stablemax_epsilon": self.stablemax_epsilon,
            "halt_loss_weight": self.halt_loss_weight,
            "precision": self.precision,
            "ignore_index": self.ignore_index,
            "objective_reduction": self.objective_reduction,
        }
        derived: dict[str, object] = {
            "internal_sequence_length": self.internal_sequence_length,
            "attention_head_width": self.attention_head_width,
            "feedforward_intermediate_width": self.feedforward_intermediate_width,
            "categorical_head_parameters": self.vocabulary_size * self.width,
            "control_head_parameters": 2 * self.width + 2,
        }
        origins: dict[str, str] = {name: "explicit" for name in settings}
        if self.theta is None:
            origins["theta"] = "inactive"
        origins.update({name: "derived" for name in derived})
        return {
            "definition": _CONFIGURATION,
            "settings": settings,
            "derived": derived,
            "origins": origins,
        }


def hrm_act_reference() -> HrmActConfig:
    """Return the MazeHard reference profile for HRM-ACT.

    These values identify a reference profile, not structural defaults
    (``models.hrm-act.formulation`` "Reference fidelity boundary"). They are
    the MazeHard composition values: ``d=512``, ``N=T=2``, ``B_H=B_L=4``,
    ``h=8``, expansion 4, rotary base 10,000, RMS epsilon 1e-5,
    ``M_max=16``, exploration 0.1, Stablemax supervision and FP32 execution.
    ``prefix_length=1`` represents a single shared 512-dimensional blank
    puzzle prefix. The tiny Stablemax epsilon is an EHP implementation
    completion, not a published author value.
    """
    return HrmActConfig(
        vocabulary_size=6,
        sequence_length=900,
        prefix_length=1,
        width=512,
        high_cycles=2,
        low_cycles=2,
        high_blocks=4,
        low_blocks=4,
        heads=8,
        expansion=4.0,
        rms_epsilon=1e-5,
        positional="rotary",
        theta=10000.0,
        max_segments=16,
        exploration=0.1,
        supervision="stablemax",
        stablemax_epsilon=1e-6,
        halt_loss_weight=0.5,
        precision="fp32",
        ignore_index=-100,
        objective_reduction="sum",
    )

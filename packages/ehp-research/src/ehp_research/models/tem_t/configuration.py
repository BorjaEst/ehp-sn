"""TEM-t configuration contract (``models.tem-t.configuration``).

Realizes the selected EHP operational member's effective settings. Every
setting is required: missing, unknown, nonfinite, out-of-range or inactive
values raise :class:`TemtConfigurationError` rather than being defaulted or
clamped (``models.tem-t.configuration`` "Operational formulation parameters",
"MCFG-02f").

The attention scales are derived, not independently configurable:
``beta_0 = beta_c0 = 1 / sqrt(d_k)`` and ``beta(n) = log(n) / sqrt(d_k)`` for
``n >= 1``. The admission cosine stabilization and the retrieval normalization
stabilization are independent quantities even when an investigation assigns
them equal numbers.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass, fields
from typing import Any, Final

__all__ = ["TemtConfig", "TemtConfigurationError", "temt_reference"]

_CONFIGURATION: Final = "models.tem-t.configuration"


class TemtConfigurationError(ValueError):
    """A TEM-t setting is missing, inactive, inadmissible or incompatible."""


def _checked_int(name: str, value: object, *, minimum: int = 1) -> int:
    if isinstance(value, bool) or not isinstance(value, int):
        raise TemtConfigurationError(f"{name} must be an integer >= {minimum} ({_CONFIGURATION})")
    if value < minimum:
        raise TemtConfigurationError(f"{name} must be an integer >= {minimum} ({_CONFIGURATION})")
    return value


def _checked_float(
    name: str,
    value: object,
    *,
    minimum: float | None = None,
    strictly_above: bool = False,
    at_most: float | None = None,
) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TemtConfigurationError(f"{name} must be a finite real number ({_CONFIGURATION})")
    result = float(value)
    if not math.isfinite(result):
        raise TemtConfigurationError(f"{name} must be finite ({_CONFIGURATION})")
    if minimum is not None:
        if strictly_above and result <= minimum:
            raise TemtConfigurationError(
                f"{name} must be greater than {minimum} ({_CONFIGURATION})"
            )
        if not strictly_above and result < minimum:
            raise TemtConfigurationError(f"{name} must be >= {minimum} ({_CONFIGURATION})")
    if at_most is not None and result > at_most:
        raise TemtConfigurationError(f"{name} must be <= {at_most} ({_CONFIGURATION})")
    return result


@dataclass(frozen=True, slots=True)
class TemtConfig:
    """Complete effective configuration for one composed TEM-t invocation.

    All settings are required; the dataclass declares no defaults so a caller
    cannot silently rely on an implicit numerical value. ``from_mapping`` is
    the validated construction path for untyped configuration sources.
    """

    positional_dim: int
    vocabulary_size: int
    actions: tuple[str, ...]
    key_dim: int
    admission_threshold: float
    cosine_epsilon: float
    normalization_epsilon: float
    lambda_position: float
    lambda_state: float
    lambda_weight: float
    prior_init_scale: float

    def __post_init__(self) -> None:
        self.validate()

    @classmethod
    def from_mapping(cls, mapping: Mapping[str, object]) -> TemtConfig:
        """Construct from a mapping, rejecting missing and unknown keys."""
        if not isinstance(mapping, Mapping):
            raise TemtConfigurationError(
                f"TEM-t configuration requires a mapping ({_CONFIGURATION} 'MCFG-02f')"
            )
        known = {field.name for field in fields(cls)}
        supplied = set(mapping)
        unknown = sorted(supplied - known)
        if unknown:
            raise TemtConfigurationError(
                "unknown TEM-t configuration keys: "
                + ", ".join(unknown)
                + f" ({_CONFIGURATION} 'MCFG-02f')"
            )
        missing = sorted(known - supplied)
        if missing:
            raise TemtConfigurationError(
                "missing required TEM-t configuration settings: "
                + ", ".join(missing)
                + f" ({_CONFIGURATION} 'Operational formulation parameters')"
            )
        values: dict[str, Any] = dict(mapping)
        actions = values.get("actions")
        if isinstance(actions, list):
            values["actions"] = tuple(actions)
        return cls(**values)

    def validate(self) -> None:
        """Validate the complete configuration; raise on the first violation."""
        _checked_int("positional_dim", self.positional_dim, minimum=2)
        _checked_int("vocabulary_size", self.vocabulary_size)
        _checked_int("key_dim", self.key_dim)
        self._validate_actions()
        _checked_float(
            "admission_threshold",
            self.admission_threshold,
            minimum=0.0,
            strictly_above=True,
            at_most=1.0,
        )
        _checked_float("cosine_epsilon", self.cosine_epsilon, minimum=0.0, strictly_above=True)
        _checked_float(
            "normalization_epsilon",
            self.normalization_epsilon,
            minimum=0.0,
            strictly_above=True,
        )
        _checked_float("lambda_position", self.lambda_position, minimum=0.0)
        _checked_float("lambda_state", self.lambda_state, minimum=0.0)
        _checked_float("lambda_weight", self.lambda_weight, minimum=0.0)
        _checked_float("prior_init_scale", self.prior_init_scale, minimum=0.0, strictly_above=True)

    def _validate_actions(self) -> None:
        actions = self.actions
        if not isinstance(actions, tuple) or not actions:
            raise TemtConfigurationError(
                f"actions must be a nonempty tuple of movement identities ({_CONFIGURATION})"
            )
        for index, action in enumerate(actions):
            if not isinstance(action, str) or not action:
                raise TemtConfigurationError(
                    f"actions[{index}] must be a nonempty string ({_CONFIGURATION})"
                )
        if len(set(actions)) != len(actions):
            raise TemtConfigurationError(f"actions must be unique ({_CONFIGURATION})")

    def as_effective_settings(self) -> dict[str, object]:
        """Return effective settings, derived quantities and their origins."""
        settings: dict[str, object] = {
            "positional_dim": self.positional_dim,
            "vocabulary_size": self.vocabulary_size,
            "actions": list(self.actions),
            "key_dim": self.key_dim,
            "admission_threshold": self.admission_threshold,
            "cosine_epsilon": self.cosine_epsilon,
            "normalization_epsilon": self.normalization_epsilon,
            "lambda_position": self.lambda_position,
            "lambda_state": self.lambda_state,
            "lambda_weight": self.lambda_weight,
            "prior_init_scale": self.prior_init_scale,
        }
        derived: dict[str, object] = {
            "attention_scale_0": 1.0 / math.sqrt(self.key_dim),
            "movement_matrix_count": len(self.actions),
            "sensory_value_dim": self.vocabulary_size,
        }
        origins: dict[str, str] = {name: "explicit" for name in settings}
        origins.update({name: "derived" for name in derived})
        return {
            "definition": _CONFIGURATION,
            "settings": settings,
            "derived": derived,
            "origins": origins,
        }


def temt_reference() -> TemtConfig:
    """Return a documented EHP operational TEM-t profile.

    These are modest EHP-chosen values for the selected operational member.
    They are not recovered original-author settings and carry no claim of
    publication reproduction (``models.tem-t.formulation`` "Reference fidelity
    boundary"). The admission threshold is an investigation-selected
    hyperparameter, not a framework-wide default.
    """
    return TemtConfig(
        positional_dim=16,
        vocabulary_size=16,
        actions=("north", "east", "south", "west"),
        key_dim=8,
        admission_threshold=0.9,
        cosine_epsilon=1e-8,
        normalization_epsilon=1e-5,
        lambda_position=1.0,
        lambda_state=0.01,
        lambda_weight=1e-4,
        prior_init_scale=0.1,
    )

"""TEM model contracts (``models.tem``)."""

from __future__ import annotations

from .configuration import (
    TemConfig,
    TemConfigurationError,
    TemStreamSpec,
    reference_profile,
    two_hot_codes,
    two_hot_pairs,
)
from .model import Assimilation, Prediction, TemModel
from .objective import TemObjective, TemStepTerms
from .state import TemState, assert_preserving, effective_memory_coefficients

__all__ = [
    "Assimilation",
    "Prediction",
    "TemConfig",
    "TemConfigurationError",
    "TemModel",
    "TemObjective",
    "TemState",
    "TemStepTerms",
    "TemStreamSpec",
    "assert_preserving",
    "effective_memory_coefficients",
    "reference_profile",
    "two_hot_codes",
    "two_hot_pairs",
]

"""Concrete scientific models (``models``).

Per ``foundations.software-arch``, concrete model selection, configuration and
composition, information flow, execution order, temporal correspondence,
state-lifecycle coordination and model-specific scientific learning behaviour
belong to ``ehp-research``; justified generic mechanisms belong to ``ehp-sn``.
Model formulations, state and objectives remain separate contracts.
"""

from __future__ import annotations

from .hrm_act import (
    HrmActCarry,
    HrmActConfig,
    HrmActConfigurationError,
    HrmActModel,
    HrmActSolveResult,
    hrm_act_reference,
    stablemax_cross_entropy,
)
from .tem import (
    Assimilation,
    Prediction,
    TemConfig,
    TemConfigurationError,
    TemModel,
    TemObjective,
    TemState,
    TemStepTerms,
    TemStreamSpec,
    assert_preserving,
    effective_memory_coefficients,
    reference_profile,
    two_hot_codes,
    two_hot_pairs,
)
from .tem_t import (
    TemtAssimilation,
    TemtConfig,
    TemtConfigurationError,
    TemtModel,
    TemtPrediction,
    TemtState,
    temt_reference,
)

__all__ = [
    "Assimilation",
    "HrmActCarry",
    "HrmActConfig",
    "HrmActConfigurationError",
    "HrmActModel",
    "HrmActSolveResult",
    "Prediction",
    "TemConfig",
    "TemConfigurationError",
    "TemModel",
    "TemObjective",
    "TemState",
    "TemStepTerms",
    "TemStreamSpec",
    "TemtAssimilation",
    "TemtConfig",
    "TemtConfigurationError",
    "TemtModel",
    "TemtPrediction",
    "TemtState",
    "assert_preserving",
    "effective_memory_coefficients",
    "hrm_act_reference",
    "reference_profile",
    "stablemax_cross_entropy",
    "temt_reference",
    "two_hot_codes",
    "two_hot_pairs",
]

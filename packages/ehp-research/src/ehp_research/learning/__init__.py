"""Reusable TEM learning procedures.

LP-01 realizes the selected TEM predictive-learning procedure over the
model-owned objective and the reusable EHP learning laws
(``docs/specs/models/tem/learning.md`` "Parameter-update coordination").
"""

from __future__ import annotations

from .tem_lp01 import (
    TemLP01,
    TemLP01Config,
    TemLP01Error,
    TemLP01NumericalFailure,
    TemLP01OptimizerState,
    TemLP01State,
    builtin_tem_lp01,
    clip_per_variable_l2,
    required_gradient_paths,
    tem_lp01_rate,
)

__all__ = [
    "TemLP01",
    "TemLP01Config",
    "TemLP01Error",
    "TemLP01NumericalFailure",
    "TemLP01OptimizerState",
    "TemLP01State",
    "builtin_tem_lp01",
    "clip_per_variable_l2",
    "required_gradient_paths",
    "tem_lp01_rate",
]

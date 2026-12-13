"""Configuration tests for HRM-ACT (``models.hrm-act.configuration``)."""

from __future__ import annotations

import math

import pytest

from ehp_research.models import HrmActConfig as ExportedHrmActConfig
from ehp_research.models.hrm_act import (
    HrmActConfig,
    HrmActConfigurationError,
    hrm_act_reference,
)


def _mapping(**overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "vocabulary_size": 5,
        "sequence_length": 3,
        "prefix_length": 1,
        "width": 8,
        "high_cycles": 2,
        "low_cycles": 2,
        "high_blocks": 1,
        "low_blocks": 1,
        "heads": 2,
        "expansion": 2.0,
        "rms_epsilon": 1e-5,
        "positional": "rotary",
        "theta": 10000.0,
        "max_segments": 3,
        "exploration": 0.1,
        "supervision": "stablemax",
        "stablemax_epsilon": 1e-6,
        "halt_loss_weight": 0.5,
        "precision": "fp32",
        "ignore_index": -100,
        "objective_reduction": "sum",
    }
    values.update(overrides)
    return values


def _rejected(**overrides: object) -> HrmActConfigurationError:
    with pytest.raises(HrmActConfigurationError) as excinfo:
        HrmActConfig.from_mapping(_mapping(**overrides))
    return excinfo.value


def test_from_mapping_is_exported() -> None:
    assert ExportedHrmActConfig is HrmActConfig
    config = HrmActConfig.from_mapping(_mapping())
    assert config.width == 8
    assert config.theta == pytest.approx(10000.0)


def test_learned_absolute_rejects_supplied_theta() -> None:
    error = _rejected(positional="learned-absolute", theta=10000.0)
    assert "inactive" in str(error)


def test_learned_absolute_accepts_absent_theta() -> None:
    mapping = _mapping(positional="learned-absolute")
    mapping.pop("theta")
    config = HrmActConfig.from_mapping(mapping)
    assert config.theta is None


def test_rotary_requires_theta() -> None:
    mapping = _mapping()
    mapping.pop("theta")
    with pytest.raises(HrmActConfigurationError, match="theta"):
        HrmActConfig.from_mapping(mapping)


@pytest.mark.parametrize("value", [0.0, -1.0, math.inf, math.nan])
def test_rotary_theta_must_be_positive_finite(value: float) -> None:
    _rejected(theta=value)


@pytest.mark.parametrize("value", ["bf16", "fp16", "fp64"])
def test_only_fp32_precision_is_accepted(value: str) -> None:
    error = _rejected(precision=value)
    assert "fp32" in str(error)
    if value == "bf16":
        assert "qualification" in str(error)


def test_missing_required_settings_are_rejected() -> None:
    for name in ("halt_loss_weight", "stablemax_epsilon", "max_segments"):
        mapping = _mapping()
        mapping.pop(name)
        with pytest.raises(HrmActConfigurationError, match=name):
            HrmActConfig.from_mapping(mapping)


def test_unknown_keys_are_rejected() -> None:
    error = _rejected(temperature=0.5)
    assert "temperature" in str(error)


@pytest.mark.parametrize(
    "name",
    [
        "vocabulary_size",
        "sequence_length",
        "width",
        "high_cycles",
        "low_cycles",
        "high_blocks",
        "low_blocks",
        "heads",
        "max_segments",
    ],
)
@pytest.mark.parametrize("value", [0, -1, True, 1.5])
def test_positive_integer_settings_are_validated(name: str, value: object) -> None:
    _rejected(**{name: value})


@pytest.mark.parametrize("value", [-1, -2, True, 1.5])
def test_prefix_length_must_be_a_nonnegative_integer(value: object) -> None:
    _rejected(prefix_length=value)


@pytest.mark.parametrize("name", ["expansion", "rms_epsilon", "stablemax_epsilon"])
@pytest.mark.parametrize("value", [0.0, -1.0, math.inf, math.nan])
def test_positive_finite_settings_are_validated(name: str, value: float) -> None:
    _rejected(**{name: value})


@pytest.mark.parametrize("value", [-0.1, 1.1, math.inf, math.nan])
def test_exploration_must_lie_in_the_unit_interval(value: float) -> None:
    _rejected(exploration=value)


def test_retired_halt_threshold_is_rejected() -> None:
    error = _rejected(halt_threshold=0.5)
    assert "halt_threshold" in str(error)


def test_heads_must_divide_the_hidden_dimension() -> None:
    error = _rejected(width=8, heads=3)
    assert "divide" in str(error)


def test_rotary_requires_an_even_head_width() -> None:
    _rejected(width=6, heads=2)
    mapping = _mapping(positional="learned-absolute", width=6, heads=2)
    mapping.pop("theta")
    config = HrmActConfig.from_mapping(mapping)
    assert config.width == 6


def test_only_stablemax_supervision_is_supported() -> None:
    error = _rejected(supervision="softmax")
    assert "stablemax" in str(error)


def test_halt_loss_weight_is_the_fixed_half_weight() -> None:
    _rejected(halt_loss_weight=0.25)


@pytest.mark.parametrize("value", ["median", "none"])
def test_objective_reduction_is_validated(value: str) -> None:
    _rejected(objective_reduction=value)


def test_reference_profile_exposes_the_documented_values() -> None:
    config = hrm_act_reference()
    config.validate()
    assert config.vocabulary_size == 6
    assert config.sequence_length == 900
    assert config.prefix_length == 1
    assert config.width == 512
    assert config.high_cycles == 2
    assert config.low_cycles == 2
    assert config.high_blocks == 4
    assert config.low_blocks == 4
    assert config.heads == 8
    assert config.expansion == pytest.approx(4.0)
    assert config.rms_epsilon == pytest.approx(1e-5)
    assert config.positional == "rotary"
    assert config.theta == pytest.approx(10000.0)
    assert config.max_segments == 16
    assert config.exploration == pytest.approx(0.1)
    assert config.supervision == "stablemax"
    assert config.precision == "fp32"


def test_as_effective_settings_reports_explicit_and_derived_origins() -> None:
    report = hrm_act_reference().as_effective_settings()
    assert report["definition"] == "models.hrm-act.configuration"
    settings = report["settings"]
    derived = report["derived"]
    origins = report["origins"]
    assert isinstance(settings, dict) and settings["width"] == 512
    assert isinstance(derived, dict)
    assert derived["internal_sequence_length"] == 901
    assert derived["attention_head_width"] == 64
    assert derived["feedforward_intermediate_width"] == 1536
    assert derived["categorical_head_parameters"] == 3072
    assert derived["control_head_parameters"] == 1026
    assert isinstance(origins, dict)
    assert origins["width"] == "explicit"
    assert origins["internal_sequence_length"] == "derived"

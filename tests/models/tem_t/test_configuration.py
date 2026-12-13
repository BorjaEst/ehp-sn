"""Configuration tests for the TEM-t model (``models.tem-t.configuration``)."""

from __future__ import annotations

import math

import pytest

from ehp_research.models import TemtConfig as ExportedTemtConfig
from ehp_research.models.tem_t import TemtConfig, TemtConfigurationError, temt_reference


def _mapping(**overrides: object) -> dict[str, object]:
    values: dict[str, object] = {
        "positional_dim": 4,
        "vocabulary_size": 4,
        "actions": ("north", "east", "south", "west"),
        "key_dim": 3,
        "admission_threshold": 0.9,
        "cosine_epsilon": 1e-8,
        "normalization_epsilon": 1e-5,
        "lambda_position": 1.0,
        "lambda_state": 0.0,
        "lambda_weight": 0.0,
        "prior_init_scale": 0.1,
    }
    values.update(overrides)
    return values


def _rejected(**overrides: object) -> TemtConfigurationError:
    with pytest.raises(TemtConfigurationError) as excinfo:
        TemtConfig.from_mapping(_mapping(**overrides))
    return excinfo.value


def test_from_mapping_is_exported_and_normalises_actions() -> None:
    assert ExportedTemtConfig is TemtConfig
    config = TemtConfig.from_mapping(_mapping(actions=["north", "east"]))
    assert config.actions == ("north", "east")


def test_missing_required_settings_are_rejected() -> None:
    for name in ("admission_threshold", "cosine_epsilon", "normalization_epsilon"):
        mapping = _mapping()
        mapping.pop(name)
        with pytest.raises(TemtConfigurationError, match=name):
            TemtConfig.from_mapping(mapping)


def test_unknown_keys_are_rejected() -> None:
    error = _rejected(temperature=0.5)
    assert "temperature" in str(error)


@pytest.mark.parametrize("value", [0.0, -0.1, 1.5, math.inf, math.nan])
def test_admission_threshold_must_lie_in_open_closed_unit_interval(value: float) -> None:
    _rejected(admission_threshold=value)


@pytest.mark.parametrize("name", ["cosine_epsilon", "normalization_epsilon"])
@pytest.mark.parametrize("value", [0.0, -1e-6, math.inf, math.nan])
def test_stabilization_epsilons_must_be_positive_finite(name: str, value: float) -> None:
    _rejected(**{name: value})


@pytest.mark.parametrize("name", ["lambda_position", "lambda_state", "lambda_weight"])
@pytest.mark.parametrize("value", [math.inf, -math.inf, math.nan, -1.0])
def test_objective_coefficients_must_be_finite_nonnegative(name: str, value: float) -> None:
    _rejected(**{name: value})


@pytest.mark.parametrize("actions", [(), ("a", "a"), ("a", ""), (1, 2)])
def test_actions_must_be_nonempty_unique_strings(actions: object) -> None:
    _rejected(actions=actions)


@pytest.mark.parametrize("name", ["vocabulary_size", "key_dim"])
@pytest.mark.parametrize("value", [0, -1, True])
def test_dimensions_must_be_positive_integers(name: str, value: object) -> None:
    _rejected(**{name: value})


@pytest.mark.parametrize("value", [0, 1, -1, True])
def test_positional_dim_must_be_at_least_two(value: object) -> None:
    error = _rejected(positional_dim=value)
    assert "positional_dim" in str(error)


@pytest.mark.parametrize("name", ["gate_hidden", "decoder_hidden"])
def test_retired_hidden_width_settings_are_rejected(name: str) -> None:
    error = _rejected(**{name: 4})
    assert name in str(error)


@pytest.mark.parametrize("value", [0.0, -0.5, math.inf, math.nan])
def test_prior_init_scale_must_be_positive_finite(value: float) -> None:
    _rejected(prior_init_scale=value)


def test_as_effective_settings_reports_explicit_and_derived_origins() -> None:
    config = TemtConfig.from_mapping(_mapping())
    report = config.as_effective_settings()
    assert report["definition"] == "models.tem-t.configuration"
    settings = report["settings"]
    derived = report["derived"]
    origins = report["origins"]
    assert isinstance(settings, dict) and settings["key_dim"] == 3
    assert isinstance(derived, dict)
    assert derived["attention_scale_0"] == pytest.approx(1.0 / math.sqrt(3))
    assert origins["key_dim"] == "explicit"
    assert origins["attention_scale_0"] == "derived"


def test_reference_profile_is_a_valid_documented_ehp_profile() -> None:
    config = temt_reference()
    config.validate()
    assert config.admission_threshold == pytest.approx(0.9)
    report = config.as_effective_settings()
    assert report["origins"]["admission_threshold"] == "explicit"

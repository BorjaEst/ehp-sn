"""Configuration contract tests for the TEM model (``models.tem.configuration``)."""

from __future__ import annotations

import dataclasses
import json
from typing import Any, cast

import pytest

from ehp_research.models import TemConfig as ExportedTemConfig
from ehp_research.models.tem import (
    TemConfig,
    TemConfigurationError,
    TemStreamSpec,
    reference_profile,
)
from ehp_research.models.tem.configuration import two_hot_codes, two_hot_pairs

CORRECTION_SETTINGS = (
    "correction_midpoint",
    "correction_scale",
    "correction_uncertainty_inflation",
    "correction_uncertainty_scale",
    "correction_uncertainty_offset",
    "correction_hidden_multiplier",
    "correction_weight_init_scale",
)

REFERENCE_OBJECTIVE_TERMS = frozenset(
    {"lx_p", "lx_g", "lx_gt", "lp", "lg", "lg_reg", "lp_reg", "lp_x"}
)
TERMS_WITHOUT_CORRECTION = REFERENCE_OBJECTIVE_TERMS - {"lp_x"}


def _base() -> TemConfig:
    return TemConfig.reference("grid4")


def _without_correction(**overrides: object) -> TemConfig:
    values: dict[str, object] = {
        "correction_enabled": False,
        "objective_terms": TERMS_WITHOUT_CORRECTION,
    }
    values.update(dict.fromkeys(CORRECTION_SETTINGS))
    values.update(overrides)
    return dataclasses.replace(_base(), **values)


def _rejected(**overrides: object) -> TemConfigurationError:
    with pytest.raises(TemConfigurationError) as excinfo:
        dataclasses.replace(_base(), **overrides)
    return excinfo.value


def _matrix(size: int, *, fill: bool) -> tuple[tuple[bool, ...], ...]:
    return tuple(tuple(fill for _ in range(size)) for _ in range(size))


def _non_boolean_matrix() -> tuple[tuple[object, ...], ...]:
    rows = [list(row) for row in _matrix(5, fill=True)]
    rows[0][0] = 1
    return tuple(tuple(row) for row in rows)


def _ragged_matrix() -> tuple[tuple[bool, ...], ...]:
    return ((True, True, True, True),) * 5


@pytest.mark.parametrize("family", ["grid4", "grid6"])
def test_reference_profile_validates_and_exposes_derived_values(family: str) -> None:
    config = TemConfig.reference(family)
    config.validate()

    assert config.total_structural == 120
    assert config.conjunctive_widths == (100, 100, 80, 60, 60)
    assert config.total_conjunctive == 400
    assert config.d_x == 45
    assert config.vocabulary_size == 45
    assert config.decoding_stream == -1
    assert config.resolved_decoding_stream == 4

    assert [stream.d_g for stream in config.streams] == [30, 30, 24, 18, 18]
    assert [stream.d_phase for stream in config.streams] == [10, 10, 8, 6, 6]
    assert [stream.retained_history for stream in config.streams] == [
        0.01,
        0.70,
        0.91,
        0.97,
        0.99,
    ]
    assert all(stream.sensory_scale_logit == 1.0 for stream in config.streams)

    assert config.d_c == 10
    assert config.transition == "mixed"
    assert config.action_mixing_hidden_bias is True
    assert config.connectivity == (
        (True, True, True, True, True),
        (False, True, True, True, True),
        (False, False, True, True, True),
        (False, False, False, True, True),
        (False, False, False, False, True),
    )
    assert config.prior_init_scale == 0.5

    assert config.generative_iterations == (5, 4, 3, 2, 1)
    assert config.inference_iterations == (5, 5, 5, 5, 5)
    assert config.attractor_retention == 0.8
    assert config.generative_connectivity == (
        (True, True, True, True, True),
        (False, True, True, True, True),
        (False, False, True, True, True),
        (False, False, False, True, True),
        (False, False, False, False, True),
    )
    assert config.inference_connectivity == _matrix(5, fill=True)

    assert config.correction_enabled is True
    assert config.correction_midpoint == 400
    assert config.correction_scale == 200
    assert config.correction_uncertainty_inflation == 10000
    assert config.correction_uncertainty_scale == 6
    assert config.correction_uncertainty_offset == -2
    assert config.correction_hidden_multiplier == 2
    assert config.correction_weight_init_scale == 0.1

    assert config.generative_uncertainty == "network"
    assert config.uncertainty_hidden_multiplier == 2
    assert config.uncertainty_log_scale_multiplier == 6.0
    assert config.uncertainty_log_scale_offset == -2.0

    assert config.decoder_hidden == 200
    assert config.decoder_scalar_init == 1.0

    assert config.consolidation_window == 25
    assert config.memory_coefficient_policy == "linear-ramp"
    assert config.memory_retention_target == 0.9999
    assert config.memory_remembering_target == 0.5
    assert config.memory_retention_ramp_length == 200
    assert config.memory_remembering_ramp_length == 16_000
    assert config.memory_ramp_lengths == (200, 16_000)
    assert config.memory_clip_bounds == (-1.0, 1.0)

    assert config.objective_terms == REFERENCE_OBJECTIVE_TERMS
    assert config.objective_ramp_length == 2000
    assert config.structural_l2_coefficient == 0.01
    assert config.structural_l2_decay == 40_000_000
    assert config.conjunctive_l1_coefficient == 0.02
    assert config.conjunctive_l1_decay == 4_000
    assert config.weight_regularization is False


def test_grid_profiles_differ_only_in_action_mixing_and_action_domain() -> None:
    grid4 = TemConfig.reference("grid4")
    grid6 = TemConfig.reference("grid6")

    assert grid4.action_mixing_dim == 15
    assert grid6.action_mixing_dim == 20
    assert grid4.actions == ("north", "east", "south", "west")
    assert grid6.actions == (
        "north",
        "east",
        "south",
        "west",
        "north-east",
        "south-west",
    )

    shared = [
        field.name
        for field in dataclasses.fields(TemConfig)
        if field.name not in {"actions", "action_mixing_dim"}
    ]
    for name in shared:
        assert getattr(grid4, name) == getattr(grid6, name), name


def test_reference_profile_wrapper_matches_classmethod() -> None:
    assert reference_profile("grid4") == TemConfig.reference("grid4")
    assert reference_profile("grid6") == TemConfig.reference("grid6")


@pytest.mark.parametrize("family", ["grid8", "", "GRID4", "tf2"])
def test_unsupported_reference_family_is_rejected(family: str) -> None:
    with pytest.raises(TemConfigurationError):
        TemConfig.reference(family)
    with pytest.raises(TemConfigurationError):
        reference_profile(family)


def test_two_hot_codebook_enumerates_pairs_lexicographically() -> None:
    config = dataclasses.replace(_base(), d_c=4, vocabulary_size=6)
    assert two_hot_pairs(config) == ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3))
    assert two_hot_codes(config) == (
        (1, 1, 0, 0),
        (1, 0, 1, 0),
        (1, 0, 0, 1),
        (0, 1, 1, 0),
        (0, 1, 0, 1),
        (0, 0, 1, 1),
    )


@pytest.mark.parametrize(
    ("vocabulary_size", "minimum_d_c"),
    [(16, 7), (32, 9), (45, 10), (64, 12), (128, 17), (256, 24)],
)
def test_two_hot_capacity_is_minimal_and_codes_are_injective(
    vocabulary_size: int, minimum_d_c: int
) -> None:
    config = dataclasses.replace(_base(), d_c=minimum_d_c, vocabulary_size=vocabulary_size)
    pairs = two_hot_pairs(config)
    codes = two_hot_codes(config)

    assert len(pairs) == vocabulary_size
    assert len(codes) == vocabulary_size
    assert len(set(pairs)) == vocabulary_size
    assert len(set(codes)) == vocabulary_size
    for pair, code in zip(pairs, codes, strict=True):
        assert len(code) == minimum_d_c
        assert sum(code) == 2
        assert set(code) <= {0, 1}
        assert code[pair[0]] == 1
        assert code[pair[1]] == 1

    with pytest.raises(TemConfigurationError, match="insufficient two-hot code capacity"):
        dataclasses.replace(config, d_c=minimum_d_c - 1)


@pytest.mark.parametrize(
    ("d_g", "d_phase", "retained_history", "sensory_scale_logit"),
    [
        pytest.param(0, 1, 0.5, 1.0, id="d_g-zero"),
        pytest.param(4, 0, 0.5, 1.0, id="d_phase-zero"),
        pytest.param(4, 5, 0.5, 1.0, id="d_phase-above-d_g"),
        pytest.param(4, 2, 0.0, 1.0, id="retained-history-zero"),
        pytest.param(4, 2, 1.0, 1.0, id="retained-history-one"),
        pytest.param(4, 2, float("nan"), 1.0, id="retained-history-nan"),
        pytest.param(4, 2, float("inf"), 1.0, id="retained-history-inf"),
        pytest.param(4, 2, 0.5, float("nan"), id="sensory-scale-nan"),
        pytest.param(4, 2, 0.5, float("inf"), id="sensory-scale-inf"),
    ],
)
def test_stream_spec_rejects_invalid_dimensions_and_initializers(
    d_g: int, d_phase: int, retained_history: float, sensory_scale_logit: float
) -> None:
    with pytest.raises(TemConfigurationError):
        TemStreamSpec(
            d_g=d_g,
            d_phase=d_phase,
            retained_history=retained_history,
            sensory_scale_logit=sensory_scale_logit,
        )


@pytest.mark.parametrize(
    "overrides",
    [
        pytest.param({"streams": ()}, id="empty-streams"),
        pytest.param({"d_c": 1}, id="d_c-below-two"),
        pytest.param({"vocabulary_size": 0}, id="vocabulary-empty"),
        pytest.param({"d_c": 4, "vocabulary_size": 7}, id="capacity-exceeded"),
        pytest.param({"actions": ()}, id="actions-empty"),
        pytest.param({"actions": ("north", "north")}, id="actions-duplicate"),
        pytest.param({"actions": ("north", "")}, id="actions-empty-string"),
        pytest.param({"actions": ("north", 3)}, id="actions-non-string"),
        pytest.param({"transition": "recurrent"}, id="transition-unknown"),
        pytest.param({"transition": "direct"}, id="direct-with-inactive-settings"),
        pytest.param(
            {"transition": "direct", "action_mixing_dim": None},
            id="direct-with-inactive-bias",
        ),
        pytest.param({"transition": "mixed", "action_mixing_dim": None}, id="mixed-without-width"),
        pytest.param(
            {"transition": "mixed", "action_mixing_hidden_bias": None},
            id="mixed-without-bias-convention",
        ),
        pytest.param({"action_mixing_dim": 0}, id="mixing-width-zero"),
        pytest.param({"action_mixing_hidden_bias": 1}, id="mixing-bias-not-boolean"),
        pytest.param({"connectivity": ()}, id="connectivity-empty"),
        pytest.param({"connectivity": _matrix(4, fill=True)}, id="connectivity-row-count"),
        pytest.param({"connectivity": _ragged_matrix()}, id="connectivity-column-count"),
        pytest.param({"connectivity": _non_boolean_matrix()}, id="connectivity-non-boolean"),
        pytest.param({"generative_connectivity": ()}, id="generative-connectivity-empty"),
        pytest.param(
            {"generative_connectivity": _matrix(4, fill=True)},
            id="generative-connectivity-shape",
        ),
        pytest.param(
            {"generative_connectivity": _non_boolean_matrix()},
            id="generative-connectivity-non-boolean",
        ),
        pytest.param({"inference_connectivity": ()}, id="inference-connectivity-empty"),
        pytest.param(
            {"inference_connectivity": _matrix(4, fill=True)},
            id="inference-connectivity-shape",
        ),
        pytest.param(
            {"inference_connectivity": _non_boolean_matrix()},
            id="inference-connectivity-non-boolean",
        ),
        pytest.param({"decoding_stream": 5}, id="decoding-stream-out-of-range"),
        pytest.param({"decoding_stream": -2}, id="decoding-stream-negative"),
        pytest.param({"generative_iterations": (5, 4, 3, 2)}, id="generative-length"),
        pytest.param({"generative_iterations": (5, 4, 3, 2, 0)}, id="generative-zero"),
        pytest.param({"inference_iterations": (5, 5, 5, 5)}, id="inference-length"),
        pytest.param({"inference_iterations": (5, 5, 5, -1, 5)}, id="inference-negative"),
        pytest.param({"attractor_retention": -0.1}, id="retention-negative"),
        pytest.param({"attractor_retention": 1.1}, id="retention-above-one"),
        pytest.param({"attractor_retention": float("nan")}, id="retention-nan"),
        pytest.param({"prior_init_scale": 0.0}, id="prior-scale-zero"),
        pytest.param({"prior_init_scale": float("inf")}, id="prior-scale-inf"),
        pytest.param({"correction_midpoint": None}, id="correction-midpoint-missing"),
        pytest.param({"correction_midpoint": -1.0}, id="correction-midpoint-negative"),
        pytest.param({"correction_scale": 0.0}, id="correction-scale-zero"),
        pytest.param(
            {"correction_uncertainty_inflation": -1.0},
            id="correction-inflation-negative",
        ),
        pytest.param({"correction_uncertainty_scale": 0.0}, id="correction-uncertainty-scale-zero"),
        pytest.param(
            {"correction_uncertainty_offset": float("inf")},
            id="correction-offset-inf",
        ),
        pytest.param({"correction_hidden_multiplier": 0}, id="correction-hidden-zero"),
        pytest.param({"correction_weight_init_scale": 0.0}, id="correction-init-scale-zero"),
        pytest.param({"correction_enabled": "yes"}, id="correction-enabled-not-bool"),
        pytest.param({"generative_uncertainty": "fixed"}, id="uncertainty-profile"),
        pytest.param(
            {"generative_uncertainty": "unit"}, id="unit-profile-rejects-network-settings"
        ),
        pytest.param(
            {"generative_uncertainty": "unit", "uncertainty_hidden_multiplier": 2},
            id="unit-profile-rejects-supplied-hidden-multiplier",
        ),
        pytest.param(
            {"uncertainty_hidden_multiplier": None}, id="network-profile-requires-hidden-multiplier"
        ),
        pytest.param({"uncertainty_hidden_multiplier": 0}, id="uncertainty-hidden-zero"),
        pytest.param({"uncertainty_log_scale_multiplier": 0.0}, id="uncertainty-multiplier-zero"),
        pytest.param({"uncertainty_log_scale_offset": float("nan")}, id="uncertainty-offset-nan"),
        pytest.param({"decoder_hidden": 0}, id="decoder-hidden-zero"),
        pytest.param({"decoder_scalar_init": float("nan")}, id="decoder-scalar-nan"),
        pytest.param({"consolidation_window": 0}, id="consolidation-window-zero"),
        pytest.param({"memory_retention_target": -0.1}, id="memory-retention-negative"),
        pytest.param({"memory_retention_target": 1.1}, id="memory-retention-above-one"),
        pytest.param({"memory_remembering_target": -1.0}, id="memory-remembering-negative"),
        pytest.param({"memory_remembering_target": float("inf")}, id="memory-remembering-inf"),
        pytest.param({"memory_coefficient_policy": "quadratic"}, id="memory-policy-unknown"),
        pytest.param(
            {"memory_coefficient_policy": "constant", "memory_retention_ramp_length": 10},
            id="constant-policy-with-retention-ramp",
        ),
        pytest.param(
            {"memory_coefficient_policy": "linear-ramp", "memory_retention_ramp_length": 0},
            id="ramp-policy-zero-retention-length",
        ),
        pytest.param(
            {"memory_coefficient_policy": "linear-ramp", "memory_remembering_ramp_length": -1},
            id="ramp-policy-negative-remembering-length",
        ),
        pytest.param({"memory_clip_bounds": (1.0, 0.0)}, id="clip-bounds-inverted"),
        pytest.param({"memory_clip_bounds": (-2.0, -0.5)}, id="clip-bounds-below-zero"),
        pytest.param({"memory_clip_bounds": (0.5, 2.0)}, id="clip-bounds-above-zero"),
        pytest.param({"memory_clip_bounds": (float("nan"), 1.0)}, id="clip-bounds-nan"),
        pytest.param({"memory_clip_bounds": (-1.0,)}, id="clip-bounds-arity"),
        pytest.param({"objective_terms": frozenset({"lx_p", "unknown"})}, id="objective-unknown"),
        pytest.param({"objective_terms": {"lx_p"}}, id="objective-not-frozenset"),
        pytest.param({"objective_ramp_length": 0}, id="objective-ramp-zero"),
        pytest.param({"structural_l2_coefficient": None}, id="structural-l2-missing"),
        pytest.param({"structural_l2_decay": None}, id="structural-l2-decay-missing"),
        pytest.param({"structural_l2_coefficient": -0.01}, id="structural-l2-negative"),
        pytest.param({"structural_l2_decay": 0}, id="structural-l2-decay-zero"),
        pytest.param({"conjunctive_l1_coefficient": None}, id="conjunctive-l1-missing"),
        pytest.param({"conjunctive_l1_decay": None}, id="conjunctive-l1-decay-missing"),
        pytest.param({"conjunctive_l1_coefficient": -0.02}, id="conjunctive-l1-negative"),
        pytest.param({"conjunctive_l1_decay": 0}, id="conjunctive-l1-decay-zero"),
        pytest.param(
            {"objective_terms": frozenset({"lx_p", "lx_g", "lx_gt", "lp", "lg", "lp_reg"})},
            id="structural-l2-supplied-but-inactive",
        ),
        pytest.param(
            {"objective_terms": frozenset({"lx_p", "lx_g", "lx_gt", "lp", "lg", "lg_reg"})},
            id="conjunctive-l1-supplied-but-inactive",
        ),
        pytest.param({"weight_regularization": 1}, id="weight-regularization-not-bool"),
    ],
)
def test_configuration_rejections(overrides: dict[str, object]) -> None:
    _rejected(**overrides)


def test_correction_disabled_rejects_inactive_settings() -> None:
    disabled = _without_correction()
    disabled.validate()
    assert disabled.correction_enabled is False
    assert disabled.objective_terms == TERMS_WITHOUT_CORRECTION

    for name in CORRECTION_SETTINGS:
        with pytest.raises(TemConfigurationError, match="inactive correction settings"):
            dataclasses.replace(disabled, **{name: 1.0})


def test_lp_x_requires_enabled_correction() -> None:
    with pytest.raises(TemConfigurationError, match="lp_x"):
        _without_correction(objective_terms=REFERENCE_OBJECTIVE_TERMS)


def test_weight_regularization_is_independent_of_penalty_terms() -> None:
    enabled = dataclasses.replace(_base(), weight_regularization=True)
    enabled.validate()
    assert enabled.weight_regularization is True
    assert enabled.objective_terms == REFERENCE_OBJECTIVE_TERMS


def test_constant_coefficient_policy_uses_targets_and_rejects_ramp_lengths() -> None:
    config = dataclasses.replace(
        _base(),
        memory_coefficient_policy="constant",
        memory_retention_ramp_length=None,
        memory_remembering_ramp_length=None,
    )
    config.validate()
    assert config.memory_ramp_lengths == (None, None)
    for name in ("memory_retention_ramp_length", "memory_remembering_ramp_length"):
        with pytest.raises(TemConfigurationError, match="inactive"):
            dataclasses.replace(config, **{name: 10})


def test_linear_ramp_policy_requires_both_ramp_lengths() -> None:
    for name in ("memory_retention_ramp_length", "memory_remembering_ramp_length"):
        with pytest.raises(TemConfigurationError):
            dataclasses.replace(_base(), **{name: None})


def test_unit_uncertainty_profile_has_no_network_settings() -> None:
    config = dataclasses.replace(
        _base(),
        generative_uncertainty="unit",
        uncertainty_hidden_multiplier=None,
        uncertainty_log_scale_multiplier=None,
        uncertainty_log_scale_offset=None,
    )
    config.validate()
    assert config.generative_uncertainty == "unit"
    supplied = {
        "uncertainty_hidden_multiplier": 2,
        "uncertainty_log_scale_multiplier": 6.0,
        "uncertainty_log_scale_offset": -2.0,
    }
    for name, value in supplied.items():
        with pytest.raises(TemConfigurationError, match="inactive uncertainty"):
            dataclasses.replace(config, **{name: value})


def test_as_effective_settings_is_json_serialisable_with_origins() -> None:
    config = TemConfig.reference("grid6")
    settings = config.as_effective_settings()
    assert json.loads(json.dumps(settings)) == settings
    assert settings["definition"] == "models.tem.configuration"

    body = cast(dict[str, Any], settings["settings"])
    assert body["d_c"] == 10
    assert body["vocabulary_size"] == 45
    assert body["actions"] == [
        "north",
        "east",
        "south",
        "west",
        "north-east",
        "south-west",
    ]
    assert body["transition"] == "mixed"
    assert body["action_mixing_dim"] == 20
    assert body["action_mixing_hidden_bias"] is True
    assert body["decoding_stream"] == 4
    assert body["connectivity"][0] == [True, True, True, True, True]
    assert body["generative_iterations"] == [5, 4, 3, 2, 1]
    assert body["objective_terms"] == sorted(config.objective_terms)
    assert body["memory_clip_bounds"] == [-1.0, 1.0]
    assert body["streams"][0] == {
        "d_g": 30,
        "d_phase": 10,
        "retained_history": 0.01,
        "sensory_scale_logit": 1.0,
    }

    derived = cast(dict[str, Any], settings["derived"])
    assert derived["total_structural"] == 120
    assert derived["conjunctive_widths"] == [100, 100, 80, 60, 60]
    assert derived["total_conjunctive"] == 400
    assert derived["d_x"] == 45

    origins = cast(dict[str, Any], settings["origins"])
    assert set(origins) == set(body) | set(derived)
    assert origins["transition"] == "explicit"
    assert origins["total_structural"] == "derived"
    assert origins["d_x"] == "derived"


def test_public_api_exports() -> None:
    assert ExportedTemConfig is TemConfig
    assert issubclass(TemConfigurationError, ValueError)
    assert isinstance(_base(), TemConfig)

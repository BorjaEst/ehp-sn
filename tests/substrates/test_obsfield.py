from __future__ import annotations

import numpy as np
import pytest

from ehp_research.substrates.flatworld import FlatWorldConfig, build_flatworld
from ehp_research.substrates.obsfield import (
    ObsFieldConfig,
    ObsFieldConfigurationError,
    build_observation_field,
)


def _domain():
    return build_flatworld(FlatWorldConfig(family="grid4", width=2, height=2)).domain


def test_total_single_valued_assignment_over_declared_domain() -> None:
    domain = _domain()
    result = build_observation_field(
        domain, ObsFieldConfig(vocabulary_source="generated", size=3), np.random.default_rng(0)
    )
    assert len(result.vocabulary.categories) == 3
    for position in domain.positions:
        assert len(result.field.categories_at(position)) == 1
        assert result.field.categories_at(position)[0] in result.vocabulary.categories
    assert result.assessment.ok
    assert dict(result.effective_settings) == {"vocabulary_source": "generated", "size": 3}
    assert result.field.validate(domain, result.vocabulary).ok


def test_one_category_and_more_categories_than_positions_are_valid() -> None:
    domain = _domain()
    one = build_observation_field(
        domain, ObsFieldConfig(vocabulary_source="generated", size=1), np.random.default_rng(1)
    )
    assert {category for category in one.field.assignments.values()} == {("category-000",)}
    many = build_observation_field(
        domain, ObsFieldConfig(vocabulary_source="generated", size=10), np.random.default_rng(2)
    )
    assert len(many.vocabulary.categories) == 10


def test_empty_domain_admits_empty_total_assignment() -> None:
    empty = build_flatworld(FlatWorldConfig(family="grid6", axial_domain=frozenset({(0, 0)})))
    # Remove all positions while preserving the common contract's admitted empty domain.
    from ehp_sn.contracts.identity import IdKind, ScientificId
    from ehp_sn.contracts.resources import PositionDomain

    domain = PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN),
        reference_space="empty",
        positions=frozenset(),
    )
    result = build_observation_field(
        domain, ObsFieldConfig(vocabulary_source="generated", size=2), np.random.default_rng(0)
    )
    assert result.field.validate(domain, result.vocabulary).ok
    assert dict(result.field.assignments) == {}
    assert empty.domain.positions


def test_supplied_vocabulary_without_interpretation_is_rejected() -> None:
    from ehp_sn.contracts.identity import IdKind, ScientificId
    from ehp_sn.contracts.resources import ObservationVocabulary

    vocabulary = ObservationVocabulary(
        id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY), categories=("a",)
    )
    config = ObsFieldConfig(vocabulary_source="supplied", vocabulary=vocabulary)
    with pytest.raises(ObsFieldConfigurationError, match="interpretation"):
        build_observation_field(_domain(), config, np.random.default_rng(0))


def test_invalid_sources_are_rejected() -> None:
    domain = _domain()
    with pytest.raises(ObsFieldConfigurationError):
        ObsFieldConfig(vocabulary_source="generated", size=0).validate()
    with pytest.raises(ObsFieldConfigurationError):
        ObsFieldConfig(vocabulary_source="supplied").validate()
    with pytest.raises(ObsFieldConfigurationError):
        ObsFieldConfig.from_mapping(
            {"vocabulary_source": "generated", "size": 3, "regime": "weighted"}
        )
    with pytest.raises(ObsFieldConfigurationError):
        build_observation_field(
            domain, ObsFieldConfig(vocabulary_source="unknown"), np.random.default_rng(0)
        )

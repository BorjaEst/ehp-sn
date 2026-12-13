from __future__ import annotations

import pytest

from ehp_research.substrates.flatworld import (
    FlatWorldConfig,
    FlatWorldConfigurationError,
    build_flatworld,
)


def test_grid4_position_count_neighbors_and_no_diagonals() -> None:
    result = build_flatworld(FlatWorldConfig(family="grid4", width=10, height=10))
    assert len(result.domain.positions) == 100
    assert len(result.topology.movements((0, 0))) == 2
    assert len(result.topology.movements((5, 5))) == 4
    assert not result.topology.permits((0, 0), (1, 1))
    assert not result.topology.permits((0, 0), (9, 9))
    assert result.assessment.ok
    assert dict(result.effective_settings) == {"family": "grid4", "width": 10, "height": 10}
    assert result.topology.validate(result.domain).ok


def test_grid4_singleton_and_linear_topologies_are_valid() -> None:
    singleton = build_flatworld(FlatWorldConfig(family="grid4", width=1, height=1))
    assert singleton.domain.positions == frozenset({(0, 0)})
    assert singleton.topology.graph.number_of_edges() == 0
    line = build_flatworld(FlatWorldConfig(family="grid4", width=1, height=10))
    assert len(line.domain.positions) == 10
    assert len(line.topology.movements((0, 0))) == 1


def test_grid4_rejects_invalid_geometry() -> None:
    for width, height in ((0, 10), (-1, 5), (2.5, 5)):
        with pytest.raises(FlatWorldConfigurationError):
            FlatWorldConfig(family="grid4", width=width, height=height).validate()
    with pytest.raises(FlatWorldConfigurationError):
        FlatWorldConfig(family="grid4", width=10).validate()


def test_grid6_interior_hexagonal_neighbourhood_and_disconnected_domains() -> None:
    domain = frozenset({(0, 0), (1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1)})
    result = build_flatworld(FlatWorldConfig(family="grid6", axial_domain=domain))
    assert len(result.topology.movements((0, 0))) == 6
    assert result.assessment.ok
    declared = dict(result.effective_settings)
    assert declared["family"] == "grid6"
    assert set(declared["axial_domain"]) == set(domain)
    disconnected = build_flatworld(
        FlatWorldConfig(family="grid6", axial_domain=frozenset({(0, 0), (10, 10)}))
    )
    assert disconnected.topology.graph.number_of_edges() == 0


def test_grid6_rejects_empty_domain_and_inactive_dimensions() -> None:
    with pytest.raises(FlatWorldConfigurationError):
        FlatWorldConfig(family="grid6", axial_domain=frozenset()).validate()
    with pytest.raises(FlatWorldConfigurationError):
        FlatWorldConfig(family="grid6", width=3, axial_domain=frozenset({(0, 0)})).validate()


def test_unsupported_settings_and_family_are_rejected() -> None:
    with pytest.raises(FlatWorldConfigurationError):
        FlatWorldConfig.from_mapping(
            {"family": "grid4", "width": 3, "height": 3, "periodic": False}
        )
    with pytest.raises(FlatWorldConfigurationError):
        FlatWorldConfig.from_mapping({"family": "triangle", "width": 3, "height": 3})


def test_from_mapping_accepts_toml_style_axial_pairs() -> None:
    config = FlatWorldConfig.from_mapping({"family": "grid6", "axial_domain": [[0, 0], [1, 0]]})
    assert config.axial_domain == frozenset({(0, 0), (1, 0)})

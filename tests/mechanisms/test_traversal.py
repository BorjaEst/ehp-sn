from __future__ import annotations

import networkx as nx

from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.contracts.resources import (
    CategoricalObservationField,
    DirectedSemanticGraph,
    Directionality,
    ObservationVocabulary,
    PositionDomain,
    SpatialTopology,
)
from ehp_sn.mechanisms.traversal import (
    categorical_ordered_progression,
    joint_route_valid,
    normalized_quality,
    route_length,
    spatial_route_valid,
)


def _line_world():
    positions = frozenset({0, 1, 2, 3})
    domain = PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN), reference_space="line", positions=positions
    )
    graph = nx.Graph()
    graph.add_edges_from([(0, 1), (1, 2), (2, 3)])
    topology = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph,
        directionality=Directionality.UNDIRECTED,
        interpretation="unit movement",
    )
    vocabulary = ObservationVocabulary(
        id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
        categories=("A", "B", "C", "D"),
        interpretation={category: f"meaning of {category}" for category in ("A", "B", "C", "D")},
    )
    field = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments={0: ("A",), 1: ("B",), 2: ("C",), 3: ("D",)},
        coverage="total",
    )
    semantic = DirectedSemanticGraph(
        id=ScientificId.create(IdKind.SEMANTIC_GRAPH),
        states=frozenset({"A", "B", "C", "D"}),
        edges=frozenset({("A", "B"), ("B", "C"), ("C", "D")}),
        interpretation="ordered progression",
    )
    return domain, topology, field, semantic


def test_spatial_route_membership_and_connectivity() -> None:
    domain, topology, _, _ = _line_world()
    assert spatial_route_valid((0, 1, 2), topology, domain, start=0, goal=2)
    assert not spatial_route_valid((0, 2), topology, domain)
    assert not spatial_route_valid((0, 9), topology, domain)


def test_categorical_progression_requires_all_prerequisites() -> None:
    _, _, field, semantic = _line_world()
    assert categorical_ordered_progression((0, 1, 2, 3), field, semantic, goal_state="D")
    assert not categorical_ordered_progression((0, 1, 3), field, semantic, goal_state="D")
    assert not categorical_ordered_progression((0, 3), field, semantic, goal_state="D")


def test_already_satisfied_goal_accepts_one_position_route() -> None:
    _, _, field, semantic = _line_world()
    assert categorical_ordered_progression((0,), field, semantic, goal_state="A")


def test_joint_route_validity_requires_both_checks() -> None:
    domain, topology, field, semantic = _line_world()
    assert joint_route_valid(
        (0, 1, 2, 3), topology, domain, field, semantic, start=0, goal_state="D"
    )
    assert not joint_route_valid(
        (0, 1, 3), topology, domain, field, semantic, start=0, goal_state="D"
    )


def test_normalized_quality_domain() -> None:
    assert route_length((0, 1, 2)) == 2
    assert normalized_quality(10, True, 10) == 1.0
    assert normalized_quality(11, True, 10) == 10 / 11
    assert normalized_quality(10, False, 10) == 0.0
    assert normalized_quality(0, True, 0) == 1.0

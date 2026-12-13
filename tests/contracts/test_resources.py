from __future__ import annotations

import networkx as nx
import pytest

from ehp_sn.contracts.conformance import Outcome
from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.contracts.resources import (
    CategoricalObservationField,
    DirectedSemanticGraph,
    Directionality,
    ObservationVocabulary,
    PositionDomain,
    SpatialTopology,
)


def _domain(*positions: object) -> PositionDomain:
    return PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN),
        reference_space="test-grid",
        positions=frozenset(positions),
    )


def _vocabulary(*categories: str) -> ObservationVocabulary:
    return ObservationVocabulary(
        id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
        categories=tuple(categories),
        interpretation={category: f"meaning of {category}" for category in categories},
    )


def test_empty_domain_is_valid_but_position_reference_is_rejected() -> None:
    domain = _domain()
    assert domain.validate().ok
    assert not domain.contains((0, 0))


def test_vocabulary_rejects_duplicate_and_unknown_interpretation() -> None:
    vocabulary = _vocabulary("a", "b")
    assert vocabulary.validate().ok
    assert vocabulary.contains("a")
    partial = ObservationVocabulary(
        id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
        categories=("a", "b"),
        interpretation={"a": "meaning"},
    )
    assessment = partial.validate()
    assert assessment.outcome is Outcome.INVALID
    assert assessment.reasons == ("categories without declared interpretation: ['b']",)
    try:
        ObservationVocabulary(
            id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
            categories=("a", "a"),
            interpretation={"a": "meaning"},
        )
    except ValueError:
        pass
    else:  # pragma: no cover
        raise AssertionError("duplicate categories must be rejected")
    try:
        ObservationVocabulary(
            id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
            categories=("a",),
            interpretation={"missing": "meaning"},
        )
    except ValueError:
        pass
    else:  # pragma: no cover
        raise AssertionError("interpretation for unknown categories must be rejected")


def test_vocabulary_without_interpretation_is_invalid() -> None:
    vocabulary = ObservationVocabulary(
        id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY), categories=("a",)
    )
    assessment = vocabulary.validate()
    assert assessment.outcome is Outcome.INVALID
    assert "categories without declared interpretation" in assessment.reasons[0]


def test_topology_rejects_out_of_domain_endpoint_and_self_loops() -> None:
    domain = _domain((0, 0), (1, 0))
    graph = nx.Graph()
    graph.add_edge((0, 0), (9, 9))
    topology = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph,
        directionality=Directionality.UNDIRECTED,
        interpretation="orthogonal movement",
    )
    assessment = topology.validate(domain)
    assert assessment.outcome is Outcome.INVALID

    looping = nx.Graph()
    looping.add_edge((0, 0), (0, 0))
    topology_loop = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=looping,
        directionality=Directionality.UNDIRECTED,
        interpretation="orthogonal movement",
    )
    assert not topology_loop.validate(domain).ok


def test_directed_topology_respects_direction_and_permits_cycles() -> None:
    domain = _domain("a", "b", "c")
    graph = nx.DiGraph()
    graph.add_edge("a", "b")
    graph.add_edge("b", "c")
    graph.add_edge("c", "a")
    topology = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph,
        directionality=Directionality.DIRECTED,
        interpretation="admissible progression",
    )
    assert topology.validate(domain).ok
    assert topology.permits("a", "b")
    assert not topology.permits("b", "a")
    assert topology.movements("c") == frozenset({"a"})


def test_field_total_coverage_duplicates_and_out_of_vocabulary() -> None:
    domain = _domain("a", "b")
    vocabulary = _vocabulary("x", "y")
    good = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments={"a": ("x",), "b": ("y",)},
        coverage="total",
    )
    assert good.validate(domain, vocabulary).ok
    assert good.single_value("a") == "x"

    missing = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments={"a": ("x",)},
        coverage="total",
    )
    assert not missing.validate(domain, vocabulary).ok

    duplicate = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments={"a": ("x", "x"), "b": ("y",)},
        coverage="total",
    )
    assert not duplicate.validate(domain, vocabulary).ok

    foreign = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments={"a": ("z",), "b": ("y",)},
        coverage="total",
    )
    assert not foreign.validate(domain, vocabulary).ok


def test_field_declared_cardinality_is_enforced() -> None:
    domain = _domain("a", "b")
    vocabulary = _vocabulary("x", "y", "z")
    single_violation = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments={"a": ("x", "y")},
        coverage="partial",
    )
    assessment = single_violation.validate(domain, vocabulary)
    assert assessment.outcome is Outcome.INVALID
    assert any("single-valued cardinality" in reason for reason in assessment.reasons)

    multivalued_ok = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments={"a": ("x", "y")},
        coverage="partial",
        cardinality="multivalued",
        cardinality_count=2,
    )
    assert multivalued_ok.validate(domain, vocabulary).ok

    mismatch = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments={"a": ("x",)},
        coverage="partial",
        cardinality="multivalued",
        cardinality_count=2,
    )
    assessment = mismatch.validate(domain, vocabulary)
    assert assessment.outcome is Outcome.INVALID
    assert any("multivalued cardinality" in reason for reason in assessment.reasons)


@pytest.mark.parametrize(
    ("cardinality", "cardinality_count"),
    [
        ("unknown", None),
        ("single-valued", 0),
        ("single-valued", 2),
        ("multivalued", None),
        ("single-valued", True),
        ("multivalued", 1.5),
    ],
)
def test_field_rejects_invalid_cardinality_declarations(
    cardinality: str, cardinality_count: object
) -> None:
    with pytest.raises(ValueError):
        CategoricalObservationField(
            id=ScientificId.create(IdKind.OBSERVATION_FIELD),
            domain_id=ScientificId.create(IdKind.POSITION_DOMAIN),
            vocabulary_id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
            assignments={},
            cardinality=cardinality,
            cardinality_count=cardinality_count,
        )


def test_topology_rejects_invalid_restriction_declarations() -> None:
    domain = _domain((0, 0), (1, 0), (0, 1))
    graph = nx.Graph()
    graph.add_edge((0, 0), (1, 0))
    non_edge = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph,
        directionality=Directionality.UNDIRECTED,
        interpretation="orthogonal movement",
        restrictions={((0, 0), (0, 1)): "permanent obstacle"},
    )
    assessment = non_edge.validate(domain)
    assert assessment.outcome is Outcome.INVALID
    assert any("non-edge" in reason for reason in assessment.reasons)

    outside_graph = nx.Graph()
    outside_graph.add_edge((0, 0), (9, 9))
    out_of_domain = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=outside_graph,
        directionality=Directionality.UNDIRECTED,
        interpretation="orthogonal movement",
        restrictions={((0, 0), (9, 9)): "permanent obstacle"},
    )
    assessment = out_of_domain.validate(domain)
    assert assessment.outcome is Outcome.INVALID
    assert any(
        "restriction endpoint outside the declared domain" in reason
        for reason in assessment.reasons
    )

    valid = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph.copy(),
        directionality=Directionality.UNDIRECTED,
        interpretation="orthogonal movement",
        restrictions={((0, 0), (1, 0)): "permanent obstacle"},
    )
    assert valid.validate(domain).ok


def test_semantic_graph_rejects_undeclared_state_and_accepts_cycle() -> None:
    graph = DirectedSemanticGraph(
        id=ScientificId.create(IdKind.SEMANTIC_GRAPH),
        states=frozenset({"A", "B"}),
        edges=frozenset({("A", "B"), ("B", "A")}),
        interpretation="categorical progression",
    )
    assert graph.validate().ok
    assert graph.successors("A") == frozenset({"B"})

    broken = DirectedSemanticGraph(
        id=ScientificId.create(IdKind.SEMANTIC_GRAPH),
        states=frozenset({"A"}),
        edges=frozenset({("A", "missing")}),
        interpretation="categorical progression",
    )
    assert not broken.validate().ok

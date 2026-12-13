"""Property-based checks for resource interchange and declared cardinality."""

from __future__ import annotations

import networkx as nx
import pytest
from hypothesis import HealthCheck, given, settings
from hypothesis import strategies as st

from ehp_sn.contracts.conformance import Outcome
from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.contracts.interchange import (
    MissingDeclarationError,
    read_field_parquet,
    read_topology_graphml,
    write_field_parquet,
    write_topology_graphml,
)
from ehp_sn.contracts.resources import (
    CategoricalObservationField,
    Directionality,
    ObservationVocabulary,
    PositionDomain,
    SpatialTopology,
)

_TEXT = st.text(
    alphabet=st.characters(min_codepoint=32, max_codepoint=126), min_size=1, max_size=12
)


@st.composite
def _topologies(draw: st.DrawFn) -> SpatialTopology:
    size = draw(st.integers(min_value=0, max_value=4))
    nodes = list(range(size))
    directed = draw(st.booleans())
    if directed:
        candidates = [
            (source, destination)
            for source in nodes
            for destination in nodes
            if source != destination
        ]
    else:
        candidates = [
            (source, destination)
            for source in nodes
            for destination in nodes
            if source < destination
        ]
    chosen = draw(
        st.lists(st.sampled_from(candidates), unique=True, max_size=len(candidates))
        if candidates
        else st.just([])
    )
    graph = nx.DiGraph() if directed else nx.Graph()
    graph.add_nodes_from(nodes)
    graph.add_edges_from(chosen)
    pairs = list(graph.edges)
    costs = (
        draw(
            st.dictionaries(
                st.sampled_from(pairs),
                st.floats(min_value=0, max_value=100, allow_nan=False, allow_infinity=False),
                max_size=len(pairs),
            )
        )
        if pairs
        else {}
    )
    restrictions = (
        draw(st.dictionaries(st.sampled_from(pairs), _TEXT, max_size=len(pairs))) if pairs else {}
    )
    return SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=ScientificId.create(IdKind.POSITION_DOMAIN),
        graph=graph,
        directionality=Directionality.DIRECTED if directed else Directionality.UNDIRECTED,
        interpretation=draw(_TEXT),
        costs=costs,
        boundary=draw(st.one_of(st.none(), _TEXT)),
        restrictions=restrictions,
    )


@settings(
    max_examples=50,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
@given(topology=_topologies())
def test_topology_graphml_round_trip_preserves_declarations(topology, tmp_path) -> None:
    path = write_topology_graphml(topology, tmp_path / "topology.graphml")
    loaded = read_topology_graphml(path)
    assert set(loaded.graph.nodes) == set(topology.graph.nodes)
    assert set(loaded.graph.edges) == set(topology.graph.edges)
    assert loaded.directionality is topology.directionality
    assert dict(loaded.costs) == dict(topology.costs)
    assert dict(loaded.restrictions) == dict(topology.restrictions)
    assert (loaded.boundary or "") == (topology.boundary or "")
    assert loaded.interpretation == topology.interpretation


@st.composite
def _cardinality_cases(
    draw: st.DrawFn,
) -> tuple[CategoricalObservationField, PositionDomain, ObservationVocabulary, bool]:
    category_count = draw(st.integers(min_value=1, max_value=4))
    categories = tuple(f"c{index}" for index in range(category_count))
    cardinality = draw(st.sampled_from(("single-valued", "multivalued")))
    if cardinality == "multivalued":
        cardinality_count = draw(st.integers(min_value=1, max_value=category_count))
        required = cardinality_count
    else:
        cardinality_count = None
        required = 1
    positions = list(range(draw(st.integers(min_value=1, max_value=4))))
    assigned = draw(st.lists(st.sampled_from(positions), unique=True, max_size=len(positions)))
    maximum = min(category_count, required + 1)
    assignments: dict[int, tuple[str, ...]] = {}
    for position in assigned:
        width = draw(st.integers(min_value=1, max_value=maximum))
        assignments[position] = tuple(
            draw(st.lists(st.sampled_from(categories), unique=True, min_size=width, max_size=width))
        )
    domain = PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN),
        reference_space="generated",
        positions=frozenset(positions),
    )
    vocabulary = ObservationVocabulary(
        id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
        categories=categories,
        interpretation={category: f"meaning of {category}" for category in categories},
    )
    field = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments=assignments,
        coverage="partial",
        cardinality=cardinality,
        cardinality_count=cardinality_count,
    )
    deviates = any(len(entry) != required for entry in assignments.values())
    return field, domain, vocabulary, deviates


@settings(max_examples=50, deadline=None)
@given(case=_cardinality_cases())
def test_field_validate_matches_declared_cardinality(case) -> None:
    field, domain, vocabulary, deviates = case
    assessment = field.validate(domain, vocabulary)
    assert (assessment.outcome is Outcome.INVALID) is deviates


@settings(
    max_examples=20,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
@given(topology=_topologies())
def test_graphml_missing_directionality_declaration_is_rejected(topology, tmp_path) -> None:
    path = write_topology_graphml(topology, tmp_path / "topology.graphml")
    graph = nx.read_graphml(path)
    del graph.graph["ehp_directionality"]
    nx.write_graphml(graph, path)
    with pytest.raises(MissingDeclarationError, match="ehp_directionality"):
        read_topology_graphml(path)


@settings(
    max_examples=20,
    deadline=None,
    suppress_health_check=[HealthCheck.function_scoped_fixture],
)
@given(case=_cardinality_cases())
def test_parquet_missing_cardinality_declaration_is_rejected(case, tmp_path) -> None:
    import pyarrow.parquet as pq

    field, _, _, _ = case
    path = write_field_parquet(field, tmp_path / "observation-field.parquet")
    table = pq.read_table(path)
    metadata = {
        name: value
        for name, value in (table.schema.metadata or {}).items()
        if name != b"ehp_cardinality"
    }
    pq.write_table(table.replace_schema_metadata(metadata), path)
    with pytest.raises(MissingDeclarationError, match="ehp_cardinality"):
        read_field_parquet(path)

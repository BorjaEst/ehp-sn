from __future__ import annotations

import networkx as nx
import pytest

from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.contracts.interchange import (
    MissingDeclarationError,
    read_bundle,
    read_field_parquet,
    read_topology_graphml,
    write_bundle,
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


def _strip_parquet_metadata(path, key: bytes) -> None:
    import pyarrow.parquet as pq

    table = pq.read_table(path)
    metadata = {
        name: value
        for name, value in (table.schema.metadata or {}).items()
        if name.decode() != key.decode()
    }
    pq.write_table(table.replace_schema_metadata(metadata), path)


def _strip_graphml_declaration(path, key: str) -> None:
    graph = nx.read_graphml(path)
    del graph.graph[key]
    nx.write_graphml(graph, path)


def _resources() -> tuple[
    PositionDomain, ObservationVocabulary, SpatialTopology, CategoricalObservationField
]:
    positions = frozenset({(0, 0), (1, 0), (0, 1)})
    domain = PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN),
        reference_space="grid4:2x2-subset",
        positions=positions,
    )
    vocabulary = ObservationVocabulary(
        id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
        categories=("water", "food"),
        interpretation={"water": "blue", "food": "green"},
    )
    graph = nx.DiGraph()
    graph.add_edges_from({((0, 0), (1, 0)), ((1, 0), (0, 1)), ((0, 1), (0, 0))})
    topology = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph,
        directionality=Directionality.DIRECTED,
        interpretation="directed admissible movement",
        boundary="finite non-periodic",
    )
    field = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments={(0, 0): ("water",), (1, 0): ("food",), (0, 1): ("water",)},
        coverage="total",
    )
    return domain, vocabulary, topology, field


def test_bundle_round_trip_preserves_identities_and_semantics(tmp_path) -> None:
    domain, vocabulary, topology, field = _resources()
    assert topology.validate(domain).ok
    assert field.validate(domain, vocabulary).ok
    write_bundle(tmp_path, domain=domain, vocabulary=vocabulary, topology=topology, field=field)
    loaded_domain, loaded_vocabulary, loaded_topology, loaded_field = read_bundle(tmp_path)
    assert loaded_domain.id == domain.id
    assert loaded_vocabulary.id == vocabulary.id
    assert loaded_topology.id == topology.id
    assert loaded_topology.domain_id == domain.id
    assert loaded_field.id == field.id
    assert loaded_field.domain_id == domain.id
    assert loaded_field.vocabulary_id == vocabulary.id
    assert loaded_topology.directionality is Directionality.DIRECTED
    assert loaded_topology.permits((0, 0), (1, 0))
    assert not loaded_topology.permits((1, 0), (0, 0))
    assert loaded_field.cardinality == "single-valued"
    assert loaded_field.cardinality_count is None
    assert {position: loaded_field.categories_at(position) for position in domain.positions} == {
        position: field.categories_at(position) for position in domain.positions
    }
    assert loaded_field.validate(loaded_domain, loaded_vocabulary).ok


def test_graphml_round_trip_preserves_undirected_reciprocity(tmp_path) -> None:
    domain = PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN),
        reference_space="line",
        positions=frozenset({0, 1}),
    )
    graph = nx.Graph()
    graph.add_edge(0, 1)
    topology = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph,
        directionality=Directionality.UNDIRECTED,
        interpretation="unit movement",
    )
    path = write_topology_graphml(topology, tmp_path / "topology.graphml")
    loaded = read_topology_graphml(path)
    assert loaded.permits(0, 1) and loaded.permits(1, 0)
    assert loaded.interpretation == topology.interpretation


def test_round_trip_preserves_restrictions_and_field_cardinality(tmp_path) -> None:
    positions = frozenset({(0, 0), (1, 0), (0, 1)})
    domain = PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN),
        reference_space="grid4:2x2-subset",
        positions=positions,
    )
    vocabulary = ObservationVocabulary(
        id=ScientificId.create(IdKind.OBSERVATION_VOCABULARY),
        categories=("water", "food"),
        interpretation={"water": "blue", "food": "green"},
    )
    graph = nx.DiGraph()
    graph.add_edges_from({((0, 0), (1, 0)), ((1, 0), (0, 1))})
    restrictions = {((0, 0), (1, 0)): "requires a key"}
    topology = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph,
        directionality=Directionality.DIRECTED,
        interpretation="directed admissible movement",
        restrictions=restrictions,
    )
    field = CategoricalObservationField(
        id=ScientificId.create(IdKind.OBSERVATION_FIELD),
        domain_id=domain.id,
        vocabulary_id=vocabulary.id,
        assignments={
            (0, 0): ("water", "food"),
            (1, 0): ("food", "water"),
            (0, 1): ("water", "food"),
        },
        coverage="total",
        cardinality="multivalued",
        cardinality_count=2,
    )
    write_bundle(tmp_path, domain=domain, vocabulary=vocabulary, topology=topology, field=field)
    loaded_domain, loaded_vocabulary, loaded_topology, loaded_field = read_bundle(tmp_path)
    assert dict(loaded_topology.restrictions) == restrictions
    assert loaded_field.cardinality == "multivalued"
    assert loaded_field.cardinality_count == 2
    assert loaded_field.validate(loaded_domain, loaded_vocabulary).ok


@pytest.mark.parametrize("key", [b"ehp_cardinality", b"ehp_coverage"])
def test_field_reader_requires_declared_metadata(tmp_path, key: bytes) -> None:
    _, _, _, field = _resources()
    path = write_field_parquet(field, tmp_path / "observation-field.parquet")
    _strip_parquet_metadata(path, key)
    with pytest.raises(MissingDeclarationError, match=key.decode()):
        read_field_parquet(path)


@pytest.mark.parametrize("key", ["ehp_directionality", "ehp_boundary"])
def test_graphml_reader_requires_declared_metadata(tmp_path, key: str) -> None:
    _, _, topology, _ = _resources()
    path = write_topology_graphml(topology, tmp_path / "topology.graphml")
    _strip_graphml_declaration(path, key)
    with pytest.raises(MissingDeclarationError, match=key):
        read_topology_graphml(path)

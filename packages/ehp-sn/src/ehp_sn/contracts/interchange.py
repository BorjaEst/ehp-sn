"""Portable artifact interchange for scientific resources.

Uses the selected foundations: JSON for declarations, GraphML for portable
directed/undirected graph profiles and Parquet for categorical assignment
tables. Interchange preserves declaration identities, reference-space
interpretation, membership, directionality and categorical references. A
successful round trip is a supported-profile property, not a proof of universal
conformance.
"""

from __future__ import annotations

import json
from collections.abc import Hashable, Iterable, Mapping
from pathlib import Path
from typing import Any

import networkx as nx

from .identity import IdKind, ScientificId
from .resources import (
    CategoricalObservationField,
    Directionality,
    ObservationVocabulary,
    PositionDomain,
    SpatialTopology,
)

_BUNDLE_KIND = "ehp-declarations-v1"


class MissingDeclarationError(ValueError):
    """Raised when required interchange declarations are absent from an artifact."""


def _require_declarations(
    declarations: Mapping[str, object], keys: Iterable[str], *, artifact: str
) -> None:
    missing = [key for key in keys if key not in declarations]
    if missing:
        raise MissingDeclarationError(f"{artifact} is missing required declarations: {missing}")


def _encode_position(position: Hashable) -> Any:
    if isinstance(position, tuple):
        return {"__tuple__": [_encode_position(item) for item in position]}
    if isinstance(position, frozenset):
        return {"__frozenset__": sorted((_encode_position(item) for item in position), key=repr)}
    if isinstance(position, (int, float, str, bool)) or position is None:
        return position
    raise TypeError(f"unsupported position encoding: {type(position).__name__}")


def _decode_position(value: Any) -> Hashable:
    if isinstance(value, dict):
        if "__tuple__" in value:
            return tuple(_decode_position(item) for item in value["__tuple__"])
        if "__frozenset__" in value:
            return frozenset(_decode_position(item) for item in value["__frozenset__"])
        raise ValueError(f"unsupported encoded position: {value!r}")
    if isinstance(value, list):
        return tuple(_decode_position(item) for item in value)
    return value


def _encode_id(identifier: ScientificId) -> str:
    return str(identifier)


def _decode_id(value: str, expected: IdKind) -> ScientificId:
    identifier = ScientificId.parse(value)
    if identifier.kind is not expected:
        raise ValueError(f"expected {expected.value} identity, got {identifier.kind.value}")
    return identifier


def write_declarations_json(
    path: str | Path,
    *,
    domain: PositionDomain,
    vocabulary: ObservationVocabulary,
) -> Path:
    payload = {
        "kind": _BUNDLE_KIND,
        "domain": {
            "id": _encode_id(domain.id),
            "reference_space": domain.reference_space,
            "positions": [
                _encode_position(position) for position in sorted(domain.positions, key=repr)
            ],
            "dimensions": domain.dimensions,
            "units": domain.units,
        },
        "vocabulary": {
            "id": _encode_id(vocabulary.id),
            "categories": list(vocabulary.categories),
            "interpretation": dict(vocabulary.interpretation),
            "name": vocabulary.name,
        },
    }
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(json.dumps(payload, indent=2, sort_keys=True), encoding="utf-8")
    return destination


def read_declarations_json(path: str | Path) -> tuple[PositionDomain, ObservationVocabulary]:
    payload = json.loads(Path(path).read_text(encoding="utf-8"))
    if payload.get("kind") != _BUNDLE_KIND:
        raise ValueError(f"unexpected declarations bundle kind: {payload.get('kind')!r}")
    domain_payload = payload["domain"]
    domain = PositionDomain(
        id=_decode_id(domain_payload["id"], IdKind.POSITION_DOMAIN),
        reference_space=domain_payload["reference_space"],
        positions=frozenset(_decode_position(item) for item in domain_payload["positions"]),
        dimensions=domain_payload.get("dimensions"),
        units=domain_payload.get("units"),
    )
    vocabulary_payload = payload["vocabulary"]
    vocabulary = ObservationVocabulary(
        id=_decode_id(vocabulary_payload["id"], IdKind.OBSERVATION_VOCABULARY),
        categories=tuple(vocabulary_payload["categories"]),
        interpretation=vocabulary_payload.get("interpretation", {}),
        name=vocabulary_payload.get("name", ""),
    )
    return domain, vocabulary


def write_topology_graphml(topology: SpatialTopology, path: str | Path) -> Path:
    """Persist baseline connectivity with its declarations as GraphML."""
    graph = nx.DiGraph() if topology.graph.is_directed() else nx.Graph()
    index: dict[Hashable, str] = {}
    for position in topology.graph.nodes:
        node_id = f"n{len(index)}"
        index[position] = node_id
        graph.add_node(node_id, ehp_position=json.dumps(_encode_position(position), sort_keys=True))
    for source, destination in topology.graph.edges:
        attributes: dict[str, Any] = {}
        cost = topology.costs.get((source, destination))
        if cost is not None:
            attributes["ehp_cost"] = float(cost)
        graph.add_edge(index[source], index[destination], **attributes)
    graph.graph["ehp_topology_id"] = _encode_id(topology.id)
    graph.graph["ehp_domain_id"] = _encode_id(topology.domain_id)
    graph.graph["ehp_directionality"] = topology.directionality.value
    graph.graph["ehp_interpretation"] = topology.interpretation
    graph.graph["ehp_boundary"] = topology.boundary or ""
    graph.graph["ehp_restrictions"] = json.dumps(
        {
            json.dumps([_encode_position(source), _encode_position(destination)]): text
            for (source, destination), text in topology.restrictions.items()
        },
        sort_keys=True,
    )
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    nx.write_graphml(graph, destination)
    return destination


def read_topology_graphml(path: str | Path) -> SpatialTopology:
    graph = nx.read_graphml(Path(path))
    _require_declarations(
        graph.graph,
        (
            "ehp_topology_id",
            "ehp_domain_id",
            "ehp_directionality",
            "ehp_interpretation",
            "ehp_boundary",
        ),
        artifact="topology artifact",
    )
    directionality = Directionality(graph.graph["ehp_directionality"])
    positions: dict[str, Hashable] = {}
    rebuilt = nx.DiGraph() if directionality is Directionality.DIRECTED else nx.Graph()
    for node_id, attributes in graph.nodes(data=True):
        position = _decode_position(json.loads(attributes["ehp_position"]))
        positions[node_id] = position
        rebuilt.add_node(position)
    costs: dict[tuple[Hashable, Hashable], float] = {}
    for source, destination, attributes in graph.edges(data=True):
        source_position = positions[source]
        destination_position = positions[destination]
        rebuilt.add_edge(source_position, destination_position)
        if "ehp_cost" in attributes:
            costs[(source_position, destination_position)] = float(attributes["ehp_cost"])
    restrictions: dict[tuple[Hashable, Hashable], str] = {}
    raw_restrictions = graph.graph.get("ehp_restrictions")
    if raw_restrictions:
        for key, text in json.loads(raw_restrictions).items():
            source, destination = json.loads(key)
            restrictions[(_decode_position(source), _decode_position(destination))] = text
    return SpatialTopology(
        id=_decode_id(graph.graph["ehp_topology_id"], IdKind.TOPOLOGY),
        domain_id=_decode_id(graph.graph["ehp_domain_id"], IdKind.POSITION_DOMAIN),
        graph=rebuilt,
        directionality=directionality,
        interpretation=graph.graph["ehp_interpretation"],
        costs=costs,
        boundary=graph.graph["ehp_boundary"] or None,
        restrictions=restrictions,
    )


def write_field_parquet(field: CategoricalObservationField, path: str | Path) -> Path:
    import pyarrow as pa
    import pyarrow.parquet as pq

    rows: list[dict[str, Any]] = []
    for position, categories in sorted(field.assignments.items(), key=lambda item: repr(item[0])):
        rows.append(
            {
                "position": json.dumps(_encode_position(position), sort_keys=True),
                "categories": list(categories),
            }
        )
    metadata = {
        b"ehp_field_id": str(field.id).encode(),
        b"ehp_domain_id": str(field.domain_id).encode(),
        b"ehp_vocabulary_id": str(field.vocabulary_id).encode(),
        b"ehp_coverage": field.coverage.encode(),
        b"ehp_cardinality": field.cardinality.encode(),
    }
    if field.cardinality_count is not None:
        metadata[b"ehp_cardinality_count"] = str(field.cardinality_count).encode()
    schema = pa.schema(
        [
            pa.field("position", pa.string(), nullable=False),
            pa.field("categories", pa.list_(pa.string()), nullable=False),
        ],
        metadata=metadata,
    )
    table = pa.Table.from_pylist(rows, schema=schema)
    destination = Path(path)
    destination.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, destination)
    return destination


def read_field_parquet(path: str | Path) -> CategoricalObservationField:
    import pyarrow.parquet as pq

    table = pq.read_table(Path(path))
    metadata = {
        key.decode(): value.decode() for key, value in (table.schema.metadata or {}).items()
    }
    _require_declarations(
        metadata, ("ehp_coverage", "ehp_cardinality"), artifact="observation field artifact"
    )
    assignments: dict[Hashable, tuple[str, ...]] = {}
    positions = table.column("position").to_pylist()
    categories = table.column("categories").to_pylist()
    for raw_position, raw_categories in zip(positions, categories, strict=True):
        assignments[_decode_position(json.loads(raw_position))] = tuple(raw_categories)
    coverage = metadata["ehp_coverage"]
    cardinality = metadata["ehp_cardinality"]
    cardinality_count: int | None = None
    raw_count = metadata.get("ehp_cardinality_count")
    if raw_count is not None:
        try:
            parsed = int(raw_count)
        except ValueError:
            parsed = 0
        if parsed > 0:
            cardinality_count = parsed
    return CategoricalObservationField(
        id=_decode_id(metadata["ehp_field_id"], IdKind.OBSERVATION_FIELD),
        domain_id=_decode_id(metadata["ehp_domain_id"], IdKind.POSITION_DOMAIN),
        vocabulary_id=_decode_id(metadata["ehp_vocabulary_id"], IdKind.OBSERVATION_VOCABULARY),
        assignments=assignments,
        coverage=coverage,
        coverage_set=frozenset(assignments) if coverage == "explicit" else None,
        cardinality=cardinality,
        cardinality_count=cardinality_count,
    )


def write_bundle(
    directory: str | Path,
    *,
    domain: PositionDomain,
    vocabulary: ObservationVocabulary,
    topology: SpatialTopology,
    field: CategoricalObservationField,
) -> dict[str, Path]:
    """Write the interoperable resource collection used by independent consumers."""
    root = Path(directory)
    root.mkdir(parents=True, exist_ok=True)
    return {
        "declarations": write_declarations_json(
            root / "declarations.json", domain=domain, vocabulary=vocabulary
        ),
        "topology": write_topology_graphml(topology, root / "topology.graphml"),
        "field": write_field_parquet(field, root / "observation-field.parquet"),
    }


def read_bundle(
    directory: str | Path,
) -> tuple[PositionDomain, ObservationVocabulary, SpatialTopology, CategoricalObservationField]:
    root = Path(directory)
    domain, vocabulary = read_declarations_json(root / "declarations.json")
    topology = read_topology_graphml(root / "topology.graphml")
    field = read_field_parquet(root / "observation-field.parquet")
    return domain, vocabulary, topology, field


def encode_positions(positions: Iterable[Hashable]) -> list[Any]:
    return [_encode_position(position) for position in positions]

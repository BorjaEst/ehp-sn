"""FlatWorld substrate: finite, static, non-periodic grid4/grid6 topology.

Produces no observations, trajectories or learning targets; those belong to
ObsField and Arena. Unsupported departures from the fixed guarantees (periodic,
directed, dynamic, non-unit cost, independent edge removal, seeds) are rejected
rather than silently approximated.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

import networkx as nx

from ehp_sn.contracts.conformance import Assessment
from ehp_sn.contracts.identity import IdKind, ScientificId
from ehp_sn.contracts.resources import Directionality, PositionDomain, SpatialTopology

_GRID6_DISPLACEMENTS = ((1, 0), (0, 1), (-1, 1), (-1, 0), (0, -1), (1, -1))
_ALLOWED_KEYS = {"family", "width", "height", "axial_domain"}


class FlatWorldConfigurationError(ValueError):
    """Raised when a FlatWorld configuration is missing, inactive or invalid."""


@dataclass(frozen=True, slots=True)
class FlatWorldConfig:
    family: str
    width: int | None = None
    height: int | None = None
    axial_domain: frozenset[tuple[int, int]] | None = None

    @classmethod
    def from_mapping(cls, values: Mapping[str, object]) -> FlatWorldConfig:
        unknown = set(values) - _ALLOWED_KEYS
        if unknown:
            raise FlatWorldConfigurationError(f"unsupported FlatWorld settings: {sorted(unknown)}")
        family = values.get("family")
        if not isinstance(family, str):
            raise FlatWorldConfigurationError("FlatWorld requires an explicit topology family")
        axial = values.get("axial_domain")
        if axial is not None:
            if not isinstance(axial, (set, frozenset, list, tuple)):
                raise FlatWorldConfigurationError(
                    "axial domain must be a finite collection of pairs"
                )
            pairs = []
            for coordinate in axial:
                if not isinstance(coordinate, (tuple, list)) or len(coordinate) != 2:
                    raise FlatWorldConfigurationError("axial coordinates must be integer pairs")
                if any(
                    not isinstance(value, int) or isinstance(value, bool) for value in coordinate
                ):
                    raise FlatWorldConfigurationError("axial coordinates must be integers")
                pairs.append((coordinate[0], coordinate[1]))
            axial = frozenset(pairs)
        config = cls(
            family=family,
            width=values.get("width"),  # type: ignore[arg-type]
            height=values.get("height"),  # type: ignore[arg-type]
            axial_domain=axial,  # type: ignore[arg-type]
        )
        config.validate()
        return config

    def validate(self) -> None:
        if self.family not in {"grid4", "grid6"}:
            raise FlatWorldConfigurationError(f"unsupported topology family: {self.family!r}")
        if self.family == "grid4":
            if self.axial_domain is not None:
                raise FlatWorldConfigurationError("grid4 rejects the inactive axial-domain setting")
            for name, value in (("width", self.width), ("height", self.height)):
                if not isinstance(value, int) or isinstance(value, bool) or value < 1:
                    raise FlatWorldConfigurationError(f"grid4 requires a positive integer {name}")
        else:
            if self.width is not None or self.height is not None:
                raise FlatWorldConfigurationError("grid6 rejects inactive width or height settings")
            if not self.axial_domain:
                raise FlatWorldConfigurationError("grid6 requires a nonempty finite axial domain")
            if not isinstance(self.axial_domain, frozenset):
                raise FlatWorldConfigurationError("axial domain must be a finite set")

    def as_effective_settings(self) -> dict[str, object]:
        """Return the declared settings actually used by construction."""
        if self.family == "grid4":
            return {"family": self.family, "width": self.width, "height": self.height}
        return {
            "family": self.family,
            "axial_domain": tuple(sorted(self.axial_domain or frozenset())),
        }


@dataclass(frozen=True, slots=True)
class FlatWorldResult:
    domain: PositionDomain
    topology: SpatialTopology
    assessment: Assessment
    effective_settings: Mapping[str, object]


def _grid4_positions(width: int, height: int) -> frozenset[tuple[int, int]]:
    return frozenset((x, y) for x in range(width) for y in range(height))


def _grid4_edges(
    positions: frozenset[tuple[int, int]],
) -> set[tuple[tuple[int, int], tuple[int, int]]]:
    edges: set[tuple[tuple[int, int], tuple[int, int]]] = set()
    for x, y in positions:
        for dx, dy in ((1, 0), (0, 1)):
            neighbour = (x + dx, y + dy)
            if neighbour in positions:
                edges.add(((x, y), neighbour))
    return edges


def _grid6_edges(
    positions: frozenset[tuple[int, int]],
) -> set[tuple[tuple[int, int], tuple[int, int]]]:
    edges: set[tuple[tuple[int, int], tuple[int, int]]] = set()
    for x, y in positions:
        for dx, dy in _GRID6_DISPLACEMENTS:
            neighbour = (x + dx, y + dy)
            if (
                neighbour in positions
                and ((x, y), neighbour) not in edges
                and (neighbour, (x, y)) not in edges
            ):
                edges.add(((x, y), neighbour))
    return edges


def build_flatworld(config: FlatWorldConfig) -> FlatWorldResult:
    """Construct a declared FlatWorld domain and topology deterministically."""
    config.validate()
    if config.family == "grid4":
        positions = _grid4_positions(config.width, config.height)  # type: ignore[arg-type]
        edges = _grid4_edges(positions)
        reference_space = f"grid4:{config.width}x{config.height}"
    else:
        positions = frozenset(config.axial_domain or frozenset())
        edges = _grid6_edges(positions)
        reference_space = "grid6:finite-axial-domain"
    graph = nx.Graph()
    graph.add_nodes_from(positions)
    graph.add_edges_from(edges)
    domain = PositionDomain(
        id=ScientificId.create(IdKind.POSITION_DOMAIN),
        reference_space=reference_space,
        positions=positions,
        dimensions=2,
    )
    topology = SpatialTopology(
        id=ScientificId.create(IdKind.TOPOLOGY),
        domain_id=domain.id,
        graph=graph,
        directionality=Directionality.UNDIRECTED,
        interpretation="deterministic undirected unit-cost orthogonal/axial neighbour movement",
        costs={(source, destination): 1.0 for source, destination in graph.edges},
        boundary="finite non-periodic",
    )
    assessment = topology.validate(domain)
    if not assessment.ok:
        raise FlatWorldConfigurationError(
            f"constructed topology is nonconforming: {assessment.reasons}"
        )
    return FlatWorldResult(
        domain=domain,
        topology=topology,
        assessment=assessment,
        effective_settings=MappingProxyType(config.as_effective_settings()),
    )
